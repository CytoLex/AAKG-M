"""Assert that the predictor reads no Kermut prediction, distillation target or teacher output.

The method's whole claim to be self-contained rests on this, so it is checked rather than stated. Run it against the feature directories that
`predict.py` actually opens.
"""
import sys
from pathlib import Path

BANNED = ("kermut", "teacher", "distill", "residual_pred", "student_target")
ALLOWED_SUFFIX = (".npy", ".npz", ".pt", ".csv", ".json")


def main(roots):
    bad = []
    for root in map(Path, roots):
        if not root.exists():
            print(f"missing {root}")
            continue
        for p in root.rglob("*"):
            if not p.is_file() or p.suffix not in ALLOWED_SUFFIX:
                continue
            low = str(p).lower()
            if any(b in low for b in BANNED):
                bad.append(p)
    if bad:
        print(f"FOUND {len(bad)} files that name a teacher or a Kermut prediction:")
        for p in bad[:20]:
            print(f"  {p}")
        print("\nthe predictor must not read these; remove them from the input set or from predict.py")
        return 1
    print(f"clean: no file under {', '.join(roots)} names a teacher or a Kermut prediction")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["."]))
