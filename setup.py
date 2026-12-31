"""Prepare a local environment and optionally register the skill for a project or user."""

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "skills" / "seaboard-composer"
ENV = ROOT / ".venv-seaboard"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def fingerprint(folder):
    """Compare stock trees across platforms, ignoring line ending differences in text."""
    value = hashlib.sha256()
    for path in sorted(folder.rglob("*"), key=lambda p: p.as_posix()):
        if path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction()):
            raise SystemExit(f"Review linked files before upgrading {folder}")
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        data = path.read_bytes()
        if path.suffix in {".py", ".json", ".md", ".txt", ".yaml"}:
            data = data.replace(b"\r\n", b"\n")
        value.update(
            path.relative_to(folder).as_posix().encode()
            + b"\0"
            + hashlib.sha256(data).digest()
        )
    return value.hexdigest()


def register(agent, user):
    if agent == "codex":
        base = (
            Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
            if user
            else ROOT / ".agents"
        )
    else:
        base = Path.home() / ".claude" if user else ROOT / ".claude"
    dest = base / "skills" / SOURCE.name
    if dest.is_symlink() or (hasattr(dest, "is_junction") and dest.is_junction()):
        raise SystemExit(f"Review linked installation at {dest}")
    if dest.exists():
        current = fingerprint(dest)
        if current == fingerprint(SOURCE):
            print("Skill already registered at", dest)
            return
        if current not in {
            "0a2fab59eeb8205e1a8fd1377e283fa5a103857dd6637c7c48ec23165df267cc",  # 1.3.0
            "4e1f7f6704d8dfdf862f228fe7777ccbf1fbc981767ded18cbbf813f1783dcb9",  # early 2.0 checkout
        }:
            raise SystemExit(
                f"Existing skill at {dest} differs from the stock release. Your files are unchanged."
            )
        shutil.copytree(
            SOURCE,
            dest,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        print("Updated stock skill at", dest)
        return
    shutil.copytree(SOURCE, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    print("Skill registered at", dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=["codex", "claude", "both"])
    parser.add_argument(
        "--user",
        action="store_true",
        help="Install the skill for all projects under the current user account",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run the skill checks and render the 5D demo",
    )
    args = parser.parse_args()
    if args.user and not args.agent:
        parser.error("--user requires --agent")
    if sys.version_info < (3, 10):  # noqa: UP036 - explain the minimum before installing
        parser.error("Use Python 3.10 or newer.")
    if not PYTHON.exists():
        venv.EnvBuilder(with_pip=True).create(ENV)
    deps = ["-r", str(SOURCE / "scripts" / "requirements.txt")]
    subprocess.run([str(PYTHON), "-m", "pip", "install", *deps], check=True)
    if args.test:
        base = ROOT / "output" / "test"
        subprocess.run(
            [str(PYTHON), "-B", str(SOURCE / "scripts" / "verify.py"), str(base)],
            check=True,
        )
        subprocess.run(
            [
                str(PYTHON),
                "-B",
                str(SOURCE / "scripts" / "seaboard.py"),
                "--demo",
                "--out",
                str(base / "mare"),
                "--mp3",
            ],
            check=True,
        )
    if args.agent:
        for agent in ["codex", "claude"] if args.agent == "both" else [args.agent]:
            register(agent, args.user)
    print(
        "Ready. To hear the voices, run python compose.py --demo --out output/voices --mp3"
    )


if __name__ == "__main__":
    main()
