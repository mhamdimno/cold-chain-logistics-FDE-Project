import os
import hashlib
import json
import uuid
from pathlib import Path
from dotenv import load_dotenv
import pandas as pd
import pypdf

from qdrant_client import QdrantClient, models
from qdrant_client.models import Distance, VectorParams
from langchain_qdrant import QdrantVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_core.documents import Document

# Suppress the Windows symlink warning noise completely
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "true"

# ==========================================
# 1. PATH RESOLUTION & SETUP
# ==========================================
script_dir = Path(__file__).resolve().parent
project_root = script_dir.parent
load_dotenv(project_root / ".env")

# Qdrant Cloud -> set QDRANT_URL to your cluster endpoint + QDRANT_API_KEY.
# Local Docker Qdrant (docker run -p 6333:6333 qdrant/qdrant) -> leave the
# default URL and leave QDRANT_API_KEY empty.
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333").strip()
QDRANT_API_KEY = (os.getenv("QDRANT_API_KEY") or "").strip() or None

if "YOUR_QDRANT" in QDRANT_URL or (QDRANT_API_KEY and "YOUR_QDRANT" in QDRANT_API_KEY):
    raise ValueError("Please set real QDRANT_URL / QDRANT_API_KEY values in .env")


# Set up clean production data cache path
cache_dir = project_root / "data" / "cache"
cache_dir.mkdir(parents=True, exist_ok=True)
HASH_CACHE_FILE = cache_dir / "ingestion_hash_cache.json"

hash_cache = {}
if HASH_CACHE_FILE.exists():
    try:
        with open(HASH_CACHE_FILE, "r") as f:
            hash_cache = json.load(f)
    except Exception:
        hash_cache = {}


# ==========================================
# 2. DYNAMIC ENVIRONMENT ROUTING
# ==========================================
EMBEDDINGS_MODEL_SETTING = os.getenv("Embeddings_model", "LOCAL").strip().upper()

if EMBEDDINGS_MODEL_SETTING == "OPENAI":
    print("🤖 Mode: Utilizing Cloud OpenAI Embeddings...")
    embeddings = OpenAIEmbeddings()
    COLLECTION_NAME = "fde-sop-index-openai"  # Isolated OpenAI Collection
else:
    # Read the explicit model identifier casing string from the .env parameters
    local_model_target = os.getenv("Local_Embedding_Model", "BAAI/bge-m3").strip()

    print(f"🤗 Mode: Local Fallback Settings Activated. Launching [{local_model_target}]...")
    from langchain_huggingface import HuggingFaceEmbeddings
    embeddings = HuggingFaceEmbeddings(
        model_name=local_model_target,   # Passes parameter dynamically
        model_kwargs={'device': 'cpu'}
    )
    COLLECTION_NAME = "fde-sop-index-local"  # Isolated Local Model Collection

# Auto-detect the embedding dimension straight from the model, so any embedding
# model (bge-m3 = 1024, all-MiniLM-L6-v2 = 384, OpenAI = 1536) works unchanged.
TARGET_DIMENSION = len(embeddings.embed_query("dimension probe"))
print(f"📐 Detected embedding dimension: {TARGET_DIMENSION}")

# ==========================================
# 3. QDRANT PROVISIONING
# ==========================================
print(f"Connecting to Qdrant at [{QDRANT_URL}] -> collection [{COLLECTION_NAME}]...")

try:
    client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    existing_collections = [c.name for c in client.get_collections().collections]
except Exception as e:
    print(f"❌ Could not reach Qdrant: {e}")
    print("   - Local:    docker run -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage qdrant/qdrant")
    print("   - Cloud:    set QDRANT_URL and QDRANT_API_KEY in .env (https://cloud.qdrant.io)")
    raise SystemExit(1)


def _current_dimension(collection_name: str) -> int | None:
    """Return the vector size of an existing collection, or None if unknown."""
    try:
        info = client.get_collection(collection_name)
        vectors = info.config.params.vectors
        # Unnamed (single) vector config -> VectorParams with .size
        if isinstance(vectors, VectorParams):
            return vectors.size
        # Named vectors -> pick the first configured vector
        if isinstance(vectors, dict) and vectors:
            return next(iter(vectors.values())).size
    except Exception:
        return None
    return None


# Self-healing verification in case a collection was created with a wrong legacy dimension
if COLLECTION_NAME in existing_collections:
    current_dim = _current_dimension(COLLECTION_NAME)
    if current_dim is not None and current_dim != TARGET_DIMENSION:
        print(f"⚠️ Fixing tracking: Purging mismatched {current_dim} dim collection...")
        client.delete_collection(COLLECTION_NAME)
        existing_collections = [name for name in existing_collections if name != COLLECTION_NAME]

if COLLECTION_NAME not in existing_collections:
    print(f"Creating isolated target collection: {COLLECTION_NAME} ({TARGET_DIMENSION} Dim)...")
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=TARGET_DIMENSION, distance=Distance.COSINE),
    )

vector_store = QdrantVectorStore(
    client=client,
    collection_name=COLLECTION_NAME,
    embedding=embeddings,
)


# ==========================================
# 4. ROBUST POLYMORPHIC PARSER
# ==========================================
def parse_and_chunk_document(doc_path: Path) -> list[Document]:
    ext = doc_path.suffix.lower()
    raw_chunks: list[Document] = []
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=60)

    if ext == ".md":
        headers_to_split_on = [("#", "Header_1"), ("##", "Header_2"), ("###", "Header_3")]
        md_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
        raw_text = doc_path.read_text(encoding="utf-8")
        header_docs = md_splitter.split_text(raw_text)
        raw_chunks = text_splitter.split_documents(header_docs)

    elif ext == ".txt":
        raw_text = doc_path.read_text(encoding="utf-8")
        raw_docs = [Document(page_content=raw_text)]
        raw_chunks = text_splitter.split_documents(raw_docs)

    elif ext == ".pdf":
        pdf_docs = []
        try:
            with open(doc_path, "rb") as f:
                reader = pypdf.PdfReader(f)
                for page_num, page in enumerate(reader.pages):
                    page_text = page.extract_text()
                    if page_text and page_text.strip():
                        pdf_docs.append(Document(page_content=page_text, metadata={"page_number": page_num + 1}))
            raw_chunks = text_splitter.split_documents(pdf_docs)
        except Exception as e:
            print(f"  ❌ Error parsing PDF {doc_path.name}: {e}")
            return []

    elif ext in [".csv", ".xlsx"]:
        try:
            df = pd.read_csv(doc_path) if ext == ".csv" else pd.read_excel(doc_path)
        except Exception as e:
            print(f"  ❌ Error reading table: {e}")
            return []

        for idx, row in df.iterrows():
            row_dict = row.to_dict()
            row_items = [
                f"{str(col)}: {str(val)}"
                for col, val in row_dict.items()
                if pd.notna(val) and str(val).strip() != ""
            ]

            if row_items:
                row_text = " | ".join(row_items)
                doc_item = Document(page_content=row_text, metadata={"row_index": int(idx)})
                raw_chunks.append(doc_item)

    # sanity check
    valid_chunks = []
    for chunk in raw_chunks:
        clean_text = chunk.page_content.strip()
        if clean_text:
            chunk.page_content = clean_text
            valid_chunks.append(chunk)

    return valid_chunks


def purge_file(file_name: str) -> None:
    """Delete every point whose payload metadata.source_file matches file_name."""
    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="metadata.source_file",
                        match=models.MatchValue(value=file_name),
                    )
                ]
            )
        ),
    )


def stable_point_id(raw_id: str) -> str:
    """Qdrant only accepts UUIDs or ints as point ids, so derive a stable UUID."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, raw_id))


# ==========================================
# 5. INCREMENTAL PIPELINE WITH BATCHING
# ==========================================
policy_dir = project_root / "data" / "policy"
target_patterns = ["*.md", "*.txt", "*.pdf", "*.csv", "*.xlsx"]
current_files = {}
for pattern in target_patterns:
    for file_path in policy_dir.glob(pattern):
        current_files[file_path.name] = file_path

print(f"Found {len(current_files)} policy file(s) in {policy_dir}...")

updated_cache = {}
cache_modified = False

cached_filenames = set(hash_cache.keys())
current_filenames = set(current_files.keys())
deleted_files = cached_filenames - current_filenames

for deleted_file in deleted_files:
    print(f"🗑️ Detected deleted file: {deleted_file}. Purging from Qdrant...")
    try:
        purge_file(deleted_file)
        cache_modified = True
    except Exception as e:
        print(f"  ❌ Failed to purge {deleted_file}: {e}")


for file_name, file_path in current_files.items():
    file_bytes = file_path.read_bytes()
    file_hash = hashlib.md5(file_bytes).hexdigest()
    updated_cache[file_name] = file_hash

    if hash_cache.get(file_name) == file_hash:
        print(f"✨ Skipped (Unchanged): {file_name}")
        continue

    print(f"🔄 Processing updates: {file_name}...")
    cache_modified = True

    try:
        try:
            purge_file(file_name)
        except Exception:
            pass

        chunks = parse_and_chunk_document(file_path)
        if not chunks:
            print(f"  ⚠️ No valid text chunks extracted from {file_name}.")
            continue

        explicit_ids = []
        for idx, chunk in enumerate(chunks):
            chunk.metadata["source_file"] = file_name
            chunk.metadata["file_format"] = file_path.suffix.replace(".", "").upper()
            chunk.metadata["document_type"] = "Compliance Asset"
            explicit_ids.append(stable_point_id(f"{file_name}-chunk-{idx}"))

        batch_size = 100
        total_chunks = len(chunks)
        print(f"  📤 Upserting {total_chunks} chunk(s) in batches of {batch_size}...")

        for i in range(0, total_chunks, batch_size):
            batch_docs = chunks[i : i + batch_size]
            batch_ids = explicit_ids[i : i + batch_size]
            vector_store.add_documents(documents=batch_docs, ids=batch_ids)

    except Exception as e:
        print(f"❌ Error during ingestion of {file_name}: {e}")
        updated_cache.pop(file_name, None)

# ==========================================
# 6. SYNC HASH CACHE
# ==========================================
if cache_modified:
    with open(HASH_CACHE_FILE, "w") as f:
        json.dump(updated_cache, f, indent=4)
    print("✅ Ingestion & cache update complete.")
else:
    print("🌴 Index is already up-to-date.")
