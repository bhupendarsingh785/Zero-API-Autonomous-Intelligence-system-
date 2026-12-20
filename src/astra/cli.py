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
    args = parser.parse_args()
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
