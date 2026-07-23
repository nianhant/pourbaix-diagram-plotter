from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pourbaix_plotter import generate_alloy_pourbaix


try:
    generate_alloy_pourbaix(
        metals=("Ni", "Ti"),
        activity=1e-4,
        ligands={"NH3": 0.02, "NO2": 0.0, "Gly": 0.005, "CN": 0.0},
    )
except ValueError as exc:
    if "Materials Project API key" not in str(exc):
        raise
    print(
        "Skipping alloy Ni-Ti example: cached alloy formation-energy data are "
        "not present and no Materials Project API key is configured. Set "
        "MP_API_KEY or MAPI_KEY to fetch and cache the data, then rerun this "
        "example."
    )
