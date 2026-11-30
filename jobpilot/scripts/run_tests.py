import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NPM = "npm.cmd" if sys.platform.startswith("win") else "npm"


def run(command: list[str], cwd: Path) -> int:
    print(f"Running: {' '.join(command)}")
    return subprocess.run(command, cwd=cwd).returncode


def main() -> int:
    backend = run([sys.executable, "-m", "pytest", "-q"], ROOT)
    frontend = run([NPM, "test", "--", "--run"], ROOT / "frontend")
    return 0 if backend == 0 and frontend == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())