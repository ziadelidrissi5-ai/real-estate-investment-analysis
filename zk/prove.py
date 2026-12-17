"""INVESTOR SIDE - prove a minimum ROI without revealing the figures.

From the project folder:
    python -m zk.prove 10        (proves that the ROI is at least 10%)
"""

import json
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path

from src.financial_model import build_deal, load_property, validate_deal

ZK_FOLDER = Path(__file__).resolve().parent
PROPERTY_FILE = ZK_FOLDER.parent / "data" / "property.json"
SALT_FILE = ZK_FOLDER / "private" / "salt.txt"
PROOF_FILE = ZK_FOLDER / "proof" / "proof.json"

# Same order as in the circuit
PRIVATE_FIGURES = [
    "acquisition_price",
    "acquisition_costs",
    "renovation_cost",
    "additional_expenses",
    "resale_price",
    "selling_costs",
]


def private_figures(deal):
    """Return the six private figures as whole euros (circuits have no decimals)."""
    validate_deal(deal)
    figures = []
    for name in PRIVATE_FIGURES:
        if deal[name] != int(deal[name]):
            raise ValueError(f"{name} must be a whole number of euros")
        figures.append(str(int(deal[name])))
    return figures


def load_or_create_salt():
    """The salt stays secret and must not change once the commitment is shared."""
    if not SALT_FILE.exists():
        SALT_FILE.parent.mkdir(exist_ok=True)
        SALT_FILE.write_text(str(secrets.randbits(128)))
    return SALT_FILE.read_text().strip()


def compute_commitment(deal, salt):
    """Fingerprint of the figures: it hides them, but they can no longer be changed."""
    result = subprocess.run(
        ["node", "commitment.js", *private_figures(deal), salt],
        cwd=ZK_FOLDER, capture_output=True, text=True, check=True,
    )
    return result.stdout.strip()


def prove(deal, salt, commitment, min_roi_pct, proof_file=PROOF_FILE):
    """Create the PLONK proof. Return False if the statement is not true."""
    circuit_input = {
        "figures": private_figures(deal),
        "salt": salt,
        "commitment": commitment,
        "min_roi_pct": str(min_roi_pct),
    }
    Path(proof_file).parent.mkdir(exist_ok=True)

    # The private figures are only written in a temporary folder
    with tempfile.TemporaryDirectory() as folder:
        input_file = Path(folder) / "input.json"
        input_file.write_text(json.dumps(circuit_input))
        result = subprocess.run(
            ["npx", "--no-install", "snarkjs", "plonk", "fullprove",
             str(input_file),
             "build/roi_proof_js/roi_proof.wasm",
             "build/roi_proof.zkey",
             str(Path(proof_file).resolve()),
             str(Path(folder) / "public.json")],
            cwd=ZK_FOLDER, capture_output=True, text=True,
        )

    if result.returncode == 0:
        return True
    output = result.stdout + result.stderr
    if "Assert Failed" in output:  # a constraint of the circuit is not respected
        return False
    raise RuntimeError("The proof program failed:\n" + output)


def main():
    if len(sys.argv) != 2 or not sys.argv[1].isdigit() or int(sys.argv[1]) > 255:
        sys.exit("Usage: python -m zk.prove MINIMUM_ROI   (whole number, e.g. 10)")
    if not (ZK_FOLDER / "build" / "roi_proof.zkey").exists():
        sys.exit("Run the setup first: cd zk && npm install && bash setup.sh")
    min_roi_pct = int(sys.argv[1])

    deal = build_deal(load_property(PROPERTY_FILE))
    salt = load_or_create_salt()
    commitment = compute_commitment(deal, salt)
    print("Public commitment:", commitment)

    PROOF_FILE.unlink(missing_ok=True)  # never leave an old proof behind
    if prove(deal, salt, commitment, min_roi_pct):
        print(f"Proof created: the ROI is at least {min_roi_pct}%")
        print("Send to the bank: zk/proof/proof.json and the commitment")
    else:
        sys.exit(f"Impossible to create the proof: the ROI is lower than {min_roi_pct}%")


if __name__ == "__main__":
    main()
