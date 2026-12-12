"""Rebrand the synthetic telemetry dataset to a Saudi Arabian geography.

The original public dataset uses Southern-California coordinates. For the
Najm Cold Chain portfolio project we remap only the GPS columns to the three
Saudi logistics corridors (Jeddah / Riyadh / Dammam) so the demo reads as a
Saudi operation. Every other column is left untouched.

Usage:
    python scripts/rebrand_dataset_saudi.py [path-to-csv]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

project_root = Path(__file__).resolve().parents[1]
csv_path = (
    Path(sys.argv[1])
    if len(sys.argv) > 1
    else project_root / "data" / "raw" / "dynamic_supply_chain_logistics_dataset.csv"
)

df = pd.read_csv(csv_path)

# Saudi logistics corridors (Jeddah / Riyadh / Dammam)
centers = {
    "Jeddah": (21.4858, 39.1925),
    "Riyadh": (24.7136, 46.6753),
    "Dammam": (26.4207, 50.0888),
}
names = list(centers)

rng = np.random.default_rng(42)
regions = np.arange(len(df)) % len(names)
lat = np.array([centers[names[r]][0] for r in regions]) + rng.normal(0, 0.15, len(df))
lon = np.array([centers[names[r]][1] for r in regions]) + rng.normal(0, 0.25, len(df))

df["vehicle_gps_latitude"] = lat.round(6)
df["vehicle_gps_longitude"] = lon.round(6)

df.to_csv(csv_path, index=False)
print(f"Rebranded {len(df)} rows to Saudi corridors -> {csv_path}")