# Pourbaix Diagram Plotter

Generate single-metal or alloy Pourbaix diagrams from one small interface.

## Quick Start

```bash
python scripts/generate.py single --metal Ni
```

```bash
python scripts/generate.py alloy --metals Ni Ti
```

The same interface is available from Python:

```python
from pourbaix_plotter import generate_single_pourbaix

generate_single_pourbaix(
    metal="Ni",
    activity=1e-4,
    ligands={"NH3": 0.02, "NO2": 0.0, "Gly": 0.005, "CN": 0.0},
)
```

```python
from pourbaix_plotter import generate_alloy_pourbaix

generate_alloy_pourbaix(
    metals=("Ni", "Ti"),
    activity=1e-4,
    ligands={"NH3": 0.02, "NO2": 0.0, "Gly": 0.005, "CN": 0.0},
)
```

## Data

The single-metal Ni example includes cached ion and solid formation-energy JSON
files in `data/single/`. If a required formation-energy file is missing, the
code fetches it from Materials Project and caches it locally.

Set your Materials Project key outside the code:

```bash
export MP_API_KEY=your_key_here
```

No API key is stored in this repository.
