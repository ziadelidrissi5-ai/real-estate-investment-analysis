"""BANK SIDE - check the proof without seeing the figures.

From the project folder:
    python -m zk.verify COMMITMENT 10

The bank types the commitment certified by a trusted third party and its OWN minimum
ROI. It never trusts values sent along with the proof.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ZK_FOLDER = Path(__file__).resolve().parent
PROOF_FILE = ZK_FOLDER / "proof" / "proof.json"


def verify(commitment, min_roi_pct, proof_file=PROOF_FILE):
    """Return True only if the proof matches these public values."""
    with tempfile.TemporaryDirectory() as folder:
        public_file = Path(folder) / "public.json"
        public_file.write_text(json.dumps([str(commitment), str(min_roi_pct)]))
        result = subprocess.run(
            ["npx", "--no-install", "snarkjs", "plonk", "verify",
             "build/verification_key.json", str(public_file),
             str(Path(proof_file).resolve())],
            cwd=ZK_FOLDER, capture_output=True, text=True,
        )
    return result.returncode == 0 and "OK" in result.stdout


def main():
    if len(sys.argv) != 3 or not all(value.isdigit() for value in sys.argv[1:]):
        sys.exit("Usage: python -m zk.verify COMMITMENT MINIMUM_ROI")
    if not PROOF_FILE.exists():
        sys.exit("No proof found in zk/proof/")
    commitment, min_roi_pct = sys.argv[1:]

    if verify(commitment, min_roi_pct):
        print(f"VALID: the ROI is at least {min_roi_pct}%")
    else:
        sys.exit("REJECTED: the proof does not match these values")


if __name__ == "__main__":
    main()
