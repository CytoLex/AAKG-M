"""Verify the inputs a rebuild needs, and hash them so a reported number can be tied to a specific set.

Missing inputs are reported rather than skipped: a reproduction that silently runs on a subset is how a reported score stops corresponding to a
model.
"""
import hashlib
import sys
from pathlib import Path

REQUIRED = {
    "benchmark": "the ProteinGym substitution release directory with the 217 assays and their three fold schemes",
    "esmc": "ESM-C 600M per-residue feature caches, one directory per assay",
    "esm2_site": "ESM-2 650M per-site caches, one .npz per assay",
    "side": "the 9-dim evolutionary block, one .pt per assay",
}


def digest(root, limit=64):
    """A directory's fingerprint: the hashes of its first `limit` files plus the file count, which is enough to detect a different cache."""
    h = hashlib.sha256()
    files = sorted(p for p in root.rglob("*") if p.is_file())
    for p in files[:limit]:
        h.update(p.name.encode())
        h.update(p.read_bytes()[:1 << 20])
    return h.hexdigest()[:16], len(files)


def main(roots):
    ok = True
    for name, desc in REQUIRED.items():
        root = Path(roots.get(name, "")) if roots.get(name) else None
        if root is None or not root.exists():
            print(f"MISSING  {name:10s} {desc}")
            ok = False
            continue
        d, n = digest(root)
        print(f"ok       {name:10s} {n:5d} files  sha256:{d}  {root}")
    print("\nall inputs present" if ok else "\nsome inputs are missing; the rebuild will be partial")
    return 0 if ok else 1


if __name__ == "__main__":
    # paths can be given as key=path pairs, or defaulted from the environment
    import os
    roots = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    for k in REQUIRED:
        roots.setdefault(k, os.environ.get(f"AAKG_{k.upper()}", ""))
    sys.exit(main(roots))
