"""ASTRA command-line entry point."""
import argparse
from .config import Settings
from .inference import LocalCLIModel, InferenceError
from .memory import MemoryStore


def main():
    parser = argparse.ArgumentParser(prog="astra")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="check local runtime prerequisites")
    run = sub.add_parser("run", help="run a prompt through the local model CLI")
    run.add_argument("prompt")
    run.add_argument("--max-tokens", type=int, default=256)
    create = sub.add_parser("create-3d", help="create an offline procedural 3D asset")
    create.add_argument("--type", required=True, help="human, robot, animal, car, tree, house, cube, sphere, cylinder, cone")
    create.add_argument("--quality", choices=("low", "medium", "high"), default="low")
    create.add_argument("--format", choices=("glb", "obj"), default="glb")
    create.add_argument("--output", required=True)
    args = parser.parse_args()

    if args.command == "create-3d":
        from .creator3d import create_asset, export_glb, export_obj
        mesh = create_asset(args.type, quality=args.quality)
        output = (export_glb if args.format == "glb" else export_obj)(mesh, args.output)
        print(f"Created {args.type}: {len(mesh.vertices)} vertices, {len(mesh.faces)} faces -> {output}")
        return

    settings = Settings.from_env()
    if args.command == "doctor":
        model = LocalCLIModel(settings.llama_cli, settings.model_path, settings.inference_timeout, settings.threads, settings.context_size)
        print(f"CLI available: {model.available()}")
        print(f"Model configured: {bool(settings.model_path)}")
        print(f"Database: {settings.database_path}")
        MemoryStore(settings.database_path)
        return
    model = LocalCLIModel(settings.llama_cli, settings.model_path)
    try:
        print(model.generate(args.prompt, args.max_tokens))
    except (InferenceError, ValueError) as exc:
        parser.exit(2, f"ASTRA: {exc}\n")


if __name__ == "__main__":
    main()
