from pathlib import Path
import sys

# Ensure the repository root is importable in CI regardless of pytest import mode.
ROOT = str(Path(__file__).resolve().parent)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
