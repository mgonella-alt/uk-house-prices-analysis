"""Rebuild the dashboard (index.html) from the raw data in ../data and print the findings."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import dash, p_housing

spec = p_housing.housing()
out = Path(__file__).resolve().parent.parent / "index.html"
dash.render({k: v for k, v in spec.items() if not k.startswith("_")}, out)
print("Wrote", out)
for k in spec["views"][next(iter(spec["views"]))]["kpis"]:
    print(f"  {k[0]}: {k[1]} ({k[2]})")
for x in spec["insights"]:
    print(" -", x)
