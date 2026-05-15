from pathlib import Path
import argparse
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from pourbaix_plotter import generate_alloy_pourbaix, generate_single_pourbaix


def ligand_settings(args):
    return {
        "NH3": args.nh3,
        "NO2": args.no2,
        "Gly": args.gly,
        "CN": args.cn,
    }


def build_parser():
    parser = argparse.ArgumentParser(description="Generate single-metal or alloy Pourbaix diagrams.")
    subparsers = parser.add_subparsers(dest="method", required=True)

    single = subparsers.add_parser("single", help="Generate one single-metal Pourbaix diagram.")
    single.add_argument("--metal", default="Ni")
    single.add_argument("--activity", type=float, default=1e-4)
    single.add_argument("--temperature", type=float, default=298.15)
    single.add_argument("--nh3", type=float, default=0.02)
    single.add_argument("--no2", type=float, default=0.0)
    single.add_argument("--gly", type=float, default=0.005)
    single.add_argument("--cn", type=float, default=0.0)
    single.add_argument("--grid-size", type=int, default=400)
    single.add_argument("--output-dir", type=Path)

    alloy = subparsers.add_parser("alloy", help="Generate one alloy Pourbaix diagram set.")
    alloy.add_argument("--metals", nargs=2, metavar=("METAL_1", "METAL_2"), default=("Ni", "Ti"))
    alloy.add_argument("--activity", type=float, default=1e-4)
    alloy.add_argument("--temperature", type=float, default=298.15)
    alloy.add_argument("--nh3", type=float, default=0.02)
    alloy.add_argument("--no2", type=float, default=0.0)
    alloy.add_argument("--gly", type=float, default=0.005)
    alloy.add_argument("--cn", type=float, default=0.0)
    alloy.add_argument("--output-dir", type=Path)
    alloy.add_argument("--no-pdf", action="store_true", help="Skip alloy PDF output.")

    return parser


def main():
    args = build_parser().parse_args()
    if args.method == "single":
        output = generate_single_pourbaix(
            metal=args.metal,
            activity=args.activity,
            ligands=ligand_settings(args),
            temperature=args.temperature,
            grid_size=args.grid_size,
            output_dir=args.output_dir,
        )
    else:
        output = generate_alloy_pourbaix(
            metals=tuple(args.metals),
            activity=args.activity,
            ligands=ligand_settings(args),
            temperature=args.temperature,
            output_dir=args.output_dir,
            save_pdf=not args.no_pdf,
        )
    print(f"saved output to {output}")


if __name__ == "__main__":
    main()
