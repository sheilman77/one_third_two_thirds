"""Restore the verification tree from checked text files and run the selected checks."""
import argparse
import hashlib
import hmac
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent

def relative(name):
    path = PurePosixPath(name)
    if not path.parts or path.is_absolute() or ".." in path.parts or str(path) != name:
        raise ValueError(f"Invalid path {name!r}")
    return path

def checked_files():
    files = {}
    for line in (HERE / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        path = HERE / relative(name)
        if name in files or path.is_symlink() or not path.resolve().is_relative_to(HERE):
            raise ValueError(f"Unexpected path {name}")
        data = path.read_bytes()
        if not hmac.compare_digest(hashlib.sha256(data).hexdigest(), digest):
            raise ValueError(f"SHA-256 mismatch for {name}")
        files[name] = data
    if files["replay.py"] != Path(__file__).read_bytes():
        raise ValueError("The launcher does not match the manifest")
    return files

def restore(work, files):
    tree = {}
    used = set()
    for line in files["paths.txt"].decode("utf-8").splitlines():
        name, stored = line.split("\t")
        dest = work / relative(name)
        if name in tree:
            raise ValueError(f"Duplicate output path {name}")
        if stored == "-":
            data = b""
        else:
            if not stored.startswith("files/") or stored in used:
                raise ValueError(f"Invalid storage entry {stored}")
            used.add(stored)
            data = files[stored]
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as f:
            f.write(data)
        tree[name] = dest
    if used != {f for f in files if f.startswith("files/")}:
        raise ValueError("Incomplete inventory")
    print(f"Restored {len(tree)} files in {work}", flush=True)

def run(work, args):
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if args.quick:
        for folder, expected in (("early",275), ("seven",3641), ("gap",4453),
                                 ("gap/special",102)):
            rows = subprocess.check_output([sys.executable, "-B", "check.py"],
                                           cwd=work / folder, env=env).splitlines()
            if len(rows) != expected:
                raise ValueError(f"{folder} generated {len(rows)} rows, expected {expected}")
            print(f"{folder} generated {expected} rows", flush=True)
        print("Score generation passed. The polynomial checks have not been run.")
        return
    if not args.gap_only:
        subprocess.run(["bash", "verify.sh"], cwd=work, env=env, check=True)
    if args.with_gap or args.gap_only:
        subprocess.run([sys.executable, "-B", "gap/replay.py"], cwd=work, env=env, check=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--with-gap", "--all", action="store_true",
                       help="run the main checks and then the extra one-child checks")
    modes.add_argument("--gap-only", action="store_true", help="run only the one-child checks")
    modes.add_argument("--quick", action="store_true", help="generate scores only, without compilation")
    modes.add_argument("--extract", type=Path, metavar="DIR",
                       help="restore the working tree to a new directory and stop")
    parser.add_argument("--keep", type=Path, metavar="DIR", help="run in a new directory and retain it")
    args = parser.parse_args()
    if args.extract and args.keep:
        parser.error("choose one of --keep and --extract")
    if sys.version_info < (3,10) or not __debug__:
        parser.error("use Python 3.10 or later with assertions enabled")
    files = checked_files()
    if args.extract or args.keep:
        out = (args.extract or args.keep).absolute()
        out.mkdir(parents=True, exist_ok=False)
        restore(out,files)
        if not args.extract:
            run(out,args)
    else:
        with tempfile.TemporaryDirectory(prefix="balance-") as temp:
            work = Path(temp)
            restore(work,files)
            run(work,args)

if __name__ == "__main__":
    main()
