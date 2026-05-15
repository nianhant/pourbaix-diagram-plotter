from pourbaix_plotter import generate_single_pourbaix


generate_single_pourbaix(
    metal="Ni",
    activity=1e-4,
    ligands={"NH3": 0.02, "NO2": 0.0, "Gly": 0.005, "CN": 0.0},
)
