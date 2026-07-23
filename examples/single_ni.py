from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pourbaix_plotter import generate_single_pourbaix


generate_single_pourbaix(
    metal="Ni",
    activity=1e-4,
    ligands={"NH3": 0.02, "NO2": 0.0, "Gly": 0.005, "CN": 0.0},
)
