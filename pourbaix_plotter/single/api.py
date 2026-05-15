import json
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib.pyplot as plt

from pourbaix_plotter.paths import DATA_DIR, DEFAULT_OUTPUT_DIR

from .methods.data import Data
from .methods.grid_plotter import GridPlotter
from .methods.metal_complex_dataloader import MetalComplexDataLoader
from .methods.pymatgen_api import (
    get_ion_formation_energy,
    get_mpr,
    get_solid_formation_energy,
)
from .methods.species import Species
from .methods.stability_calculator import StabilityCalculator
from .methods.thermodynamics import Thermodynamics


MU_LIGAND = {
    "NH3": -0.276037,
    "Gly": -3.263014109,
    "CN": 1.786800089,
    "NO2": -0.333729483,
}


@dataclass(frozen=True)
class SinglePourbaixSettings:
    metal: str = "Ni"
    temperature: float = 298.15
    activity: float = 1e-4
    ligands: dict[str, float] = field(
        default_factory=lambda: {"NH3": 0.02, "NO2": 0.0, "Gly": 0.005, "CN": 0.0}
    )
    grid_size: int = 400
    pH_range: tuple[float, float] = (-2.0, 16.0)
    V_range: tuple[float, float] = (-2.0, 3.0)
    data_dir: Path = DATA_DIR / "single"
    complex_data_path: Path = DATA_DIR / "common" / "metal_complex_del_G.json"
    output_dir: Path = DEFAULT_OUTPUT_DIR / "single"


def _set_publication_style():
    plt.rcParams.update(
        {
            "font.size": 16,
            "axes.labelsize": 27,
            "axes.titlesize": 16,
            "xtick.labelsize": 27,
            "ytick.labelsize": 27,
            "legend.fontsize": 14,
            "figure.titlesize": 27,
            "savefig.dpi": 300,
        }
    )


def _load_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=4)


def _load_formation_energies(settings: SinglePourbaixSettings):
    solid_path = settings.data_dir / f"{settings.metal}_solid_formation_energy.json"
    ion_path = settings.data_dir / f"{settings.metal}_ion_formation_energy.json"

    if not solid_path.exists() or not ion_path.exists():
        print(
            f"Missing cached formation-energy JSON files for {settings.metal}; "
            "fetching from Materials Project."
        )
        mpr = get_mpr()
        if not solid_path.exists():
            _save_json(
                solid_path,
                get_solid_formation_energy(settings.metal, mpr, save_json=False),
            )
        if not ion_path.exists():
            _save_json(
                ion_path,
                get_ion_formation_energy(settings.metal, mpr, save_json=False),
            )

    solid_eng = _load_json(solid_path)
    ion_eng = _load_json(ion_path)
    ion_eng.pop("FeOH[2+]", None)
    return solid_eng, ion_eng


def _load_complex_energies(settings: SinglePourbaixSettings):
    loader = MetalComplexDataLoader(str(settings.complex_data_path))
    complex_df = loader.load()
    target_df = complex_df[complex_df["metal"] == settings.metal].copy()
    return (
        target_df.set_index("species")["del_G_eV"].to_dict(),
        target_df.set_index("species")["species_label"].to_dict(),
    )


def _build_species(settings, thermo, metal_data, solid_eng, ion_eng, metal_complex):
    all_species = []
    for phase, chem_pot in (
        ("bulk", solid_eng),
        ("aqueous_ion", ion_eng),
        ("complex", metal_complex),
    ):
        phase_activity = 0 if phase == "bulk" else metal_data.ion_activity
        for formula in chem_pot:
            all_species.append(
                Species(
                    formula=formula,
                    metal=settings.metal,
                    thermo=thermo,
                    data=metal_data,
                    phase=phase,
                    activity=phase_activity,
                )
            )
    return all_species


def _format_ligands(ligands):
    return "_".join(f"{name}={value:g}M" for name, value in ligands.items())


def _output_filename(settings: SinglePourbaixSettings):
    return (
        f"{settings.metal}-single-pourbaix_T={settings.temperature:.2f}"
        f"_activity={settings.activity:.0e}_{_format_ligands(settings.ligands)}.png"
    )


def generate_single_pourbaix(
    metal: str = "Ni",
    activity: float = 1e-4,
    ligands: dict[str, float] | None = None,
    temperature: float = 298.15,
    grid_size: int = 400,
    output_dir: str | Path | None = None,
):
    """Generate one single-metal Pourbaix diagram and return the output path."""
    settings = SinglePourbaixSettings(
        metal=metal,
        activity=activity,
        ligands=ligands or {"NH3": 0.02, "NO2": 0.0, "Gly": 0.005, "CN": 0.0},
        temperature=temperature,
        grid_size=grid_size,
        output_dir=Path(output_dir) if output_dir else DEFAULT_OUTPUT_DIR / "single",
    )
    _set_publication_style()

    solid_eng, ion_eng = _load_formation_energies(settings)
    metal_complex, species_label_dict = _load_complex_energies(settings)
    thermo = Thermodynamics(T=settings.temperature)
    metal_data = Data(
        metal=settings.metal,
        mu_bulk=solid_eng,
        mu_aqueous_ion=ion_eng,
        mu_complex=metal_complex,
        mu_ligand=MU_LIGAND,
        ligand_concentration=settings.ligands,
        ion_activity=settings.activity,
        T=settings.temperature,
    )
    all_species = _build_species(settings, thermo, metal_data, solid_eng, ion_eng, metal_complex)
    output_path = settings.output_dir / settings.metal / _output_filename(settings)

    plotter = GridPlotter(
        pH_range=settings.pH_range,
        V_range=settings.V_range,
        data=metal_data,
        grid_size=settings.grid_size,
        save_fig=True,
        dir=str(output_path.parent),
        filename=output_path.name,
    )

    stable_regions = StabilityCalculator(plotter, all_species, thermo, metal_data).compute_stable_regions()
    plotter.plot_stable_regions(stable_regions, species_label_dict)
    return output_path
