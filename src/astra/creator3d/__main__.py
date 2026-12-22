"""Run: python -m astra.creator3d --type human --format glb --output human.glb"""
import argparse
from . import create_asset, export_glb, export_obj

def main():
    parser=argparse.ArgumentParser(prog="astra-3d",description="Offline procedural 3D asset creator")
    parser.add_argument("--type",required=True,help="human, robot, animal, car, tree, house, cube, sphere, cylinder, cone")
    parser.add_argument("--quality",choices=("low","medium","high"),default="low")
    parser.add_argument("--format",choices=("glb","obj"),default="glb")
    parser.add_argument("--output",required=True)
    args=parser.parse_args()
    mesh=create_asset(args.type,quality=args.quality)
    out=(export_glb if args.format=="glb" else export_obj)(mesh,args.output)
    print(f"Created {args.type}: {len(mesh.vertices)} vertices, {len(mesh.faces)} faces -> {out}")

if __name__=="__main__": main()
