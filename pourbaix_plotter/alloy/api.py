from dataclasses import dataclass, field
from pathlib import Path

from pourbaix_plotter.paths import DATA_DIR, DEFAULT_OUTPUT_DIR

from .methods.runner import plot_pourbaix


MU_LIGAND = {
    "NH3": -0.276037,
    "Gly": -3.263014109,
    "CN": 1.786800089,
}


@dataclass(frozen=True)
class AlloyPourbaixSettings:
    metals: tuple[str, str] = ("Ni", "Ti")
    temperature: float = 298.15
    activity: float = 1e-4
    ligands: dict[str, float] = field(
        default_factory=lambda: {"NH3": 0.02, "NO2": 0.0, "Gly": 0.005, "CN": 0.0}
    )
    pH_range: tuple[float, float] = (11.5, 13.5)
    V_range: tuple[float, float] = (-2.0, 2.3)
    data_dir: Path = DATA_DIR / "alloy"
    complex_data_path: Path = DATA_DIR / "common" / "metal_complex_del_G.json"
    output_dir: Path = DEFAULT_OUTPUT_DIR / "alloy"
    save_pdf: bool = True


def generate_alloy_pourbaix(
    metals: tuple[str, str] = ("Ni", "Ti"),
    activity: float = 1e-4,
    ligands: dict[str, float] | None = None,
    temperature: float = 298.15,
    output_dir: str | Path | None = None,
    save_pdf: bool = True,
):
    """Generate alloy Pourbaix diagram files and return the alloy output directory."""
    settings = AlloyPourbaixSettings(
        metals=metals,
        activity=activity,
        ligands=ligands,# or {"NH3": 0.02, "NO2": 0.0, "Gly": 0.005, "CN": 0.0},
        temperature=temperature,
        output_dir=Path(output_dir) if output_dir else DEFAULT_OUTPUT_DIR / "alloy",
        save_pdf=save_pdf,
    )
    metal_1, metal_2 = settings.metals
    plot_pourbaix(
        metal_1,
        metal_2,
        MU_LIGAND,
        settings.temperature,
        settings.activity,
        settings.ligands,
        settings.data_dir,
        settings.pH_range,
        settings.V_range,
        save_fig=True,
        outdir=settings.output_dir,
        complex_data_path=settings.complex_data_path,
        save_pdf=settings.save_pdf,
    )
    return settings.output_dir / f"{metal_1}_{metal_2}"
