import argparse
import subprocess
from pathlib import Path

COMMANDS = {
    "start": ["up", "--build", "--wait"],
    "stop": ["stop", "app"],
    "status": ["ps", "-a"],
    "logs": ["logs", "--tail", "20", "app"],
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=COMMANDS)
    args = parser.parse_args()

    result = subprocess.run(
        ["docker", "compose", *COMMANDS[args.action]],
        cwd=Path(__file__).resolve().parent,
    )
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())