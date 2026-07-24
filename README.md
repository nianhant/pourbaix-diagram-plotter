# Pourbaix Diagram Plotter

Generate single-metal and alloy Pourbaix diagrams for aqueous electrolyte
conditions, including N-ligand-assisted chemistry such as NH3, glycine, CN-,
and NO2-, from one small interface.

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

## Example Output

Single-metal Ni Pourbaix diagram:

![Single-metal Ni Pourbaix diagram](figures/examples/single-ni.png)

Ti-Ni alloy Pourbaix diagram:

![Ti-Ni alloy Pourbaix diagram](figures/examples/alloy-ti-ni.png)

## Data

The single-metal Ni example includes cached ion and solid formation-energy JSON
files in `data/single/`. Metal-ligand complex formation energies are shared by
single-metal and alloy diagrams under `data/common/`. If a required
formation-energy file is missing, the code fetches it from Materials Project
and caches it locally.

Set your Materials Project key outside the code:

```bash
export MP_API_KEY=your_key_here
```

No API key is stored in this repository.

## Adding Materials And Species

There are two common ways to add data:

1. Let the code fetch missing solid and aqueous-ion formation energies from
   Materials Project.
2. Add or edit local JSON files directly when you have custom energies,
   literature values, or species that Materials Project does not provide.

### New Single Metal

To generate a single-metal diagram for another element, run:

```bash
python scripts/generate.py single --metal Cu
```

If `data/single/Cu_solid_formation_energy.json` or
`data/single/Cu_ion_formation_energy.json` is missing, the code will fetch the
missing file from Materials Project and cache it in `data/single/`.

To provide your own data instead, create those files manually.

Solid phases use formula-to-energy JSON:

```json
{
  "Cu": 0.0,
  "Cu2O": -1.234,
  "CuO": -0.987
}
```

Aqueous ions use the same format:

```json
{
  "Cu[1+]": -0.12,
  "Cu[2+]": 0.34,
  "CuOH[1+]": -1.56
}
```

Use formulas and charge notation consistent with the existing files, such as
`Ni[2+]`, `NiOH[1+]`, or `Ni(OH)4[2-]`. Energies are in eV.

### New Aqueous Complexes

Ligand complex data lives in:

```text
data/common/metal_complex_del_G.json
```

Add one JSON object per complex. A typical entry looks like:

```json
{
  "ligand": "NH3",
  "metal_ion": "Ni2+",
  "n_metal": 1,
  "n_complex": 2,
  "G_ligand (kJ/mol)": -26.63,
  "G_metal (kJ/mol)": -45.56,
  "signed_metal_ion": "Ni[2+]",
  "del_G_eV": -0.25,
  "log_B": 8.0,
  "species": "Ni(NH3)2[2+]",
  "metal": "Ni"
}
```

For single-metal diagrams, `del_G_eV`, `species`, and `metal` are the most
important fields used by the plotter. Keep the other fields populated because
the alloy path can recompute temperature-dependent complex energies from
`log_B`, `G_ligand (kJ/mol)`, and `G_metal (kJ/mol)`.

When using a new ligand, also pass its concentration in the command or Python
API. The built-in command exposes `NH3`, `NO2`, `Gly`, and `CN`; for other
ligands, call the Python API and include the ligand in the `ligands` dictionary.

```python
from pourbaix_plotter import generate_single_pourbaix

generate_single_pourbaix(
    metal="Ni",
    ligands={"NH3": 0.02, "MyLigand": 0.001},
)
```

If the new ligand has a different chemical potential, add it to `MU_LIGAND` in
`pourbaix_plotter/single/api.py` and/or `pourbaix_plotter/alloy/api.py`.

### New Alloy System

Run an alloy pair with:

```bash
python scripts/generate.py alloy --metals Ni Ti
```

Alloy-specific cached files belong in `data/alloy/`:

```text
data/alloy/Ni_Ti_solid_formation_energy.json
data/alloy/Ni_Ti_ion_formation_energy.json
```

If these files are missing, the code fetches the missing data from Materials
Project using `MP_API_KEY` or `MAPI_KEY`. Metal-ligand complex formation
energies are shared with the single-metal plotter in:

```text
data/common/metal_complex_del_G.json
```

Use the same complex-entry schema shown above, and include entries for each
metal in the alloy pair.

Note: Alloy diagrams may change when `data/alloy/metal_stable_species.json` is
absent. In that case, the fallback candidate set includes all cached solid and
aqueous-ion species. Earlier versions used only cached solid species, which
could accidentally exclude stable aqueous ions from alloy diagrams.
