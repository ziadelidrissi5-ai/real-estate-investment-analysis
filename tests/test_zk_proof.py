"""Tests of the zero-knowledge proof. Skipped if zk/setup.sh was not run."""

import json

import pytest

from src.financial_model import build_deal, load_property
from zk.prove import PROPERTY_FILE, ZK_FOLDER, compute_commitment, prove
from zk.verify import verify

pytestmark = pytest.mark.skipif(
    not (ZK_FOLDER / "build" / "roi_proof.zkey").exists(),
    reason="run zk/setup.sh first",
)

SALT = "123456789"  # fixed value for the tests only


@pytest.fixture
def deal():
    return build_deal(load_property(PROPERTY_FILE))  # ROI of 14.29%


def test_valid_proof_and_modified_public_values(deal, tmp_path):
    proof_file = tmp_path / "proof.json"
    commitment = compute_commitment(deal, SALT)
    assert prove(deal, SALT, commitment, 10, proof_file)

    assert verify(commitment, 10, proof_file)
    assert not verify(commitment, 11, proof_file)  # other minimum ROI
    assert not verify(int(commitment) + 1, 10, proof_file)  # other commitment

    # Changing the proof itself must also make it invalid
    proof = json.loads(proof_file.read_text())
    proof["eval_a"] = str(int(proof["eval_a"]) + 1)
    proof_file.write_text(json.dumps(proof))
    assert not verify(commitment, 10, proof_file)


def test_false_statement_cannot_be_proved(deal, tmp_path):
    commitment = compute_commitment(deal, SALT)
    assert not prove(deal, SALT, commitment, 15, tmp_path / "proof.json")


def test_figures_cannot_change_after_the_commitment(deal, tmp_path):
    commitment = compute_commitment(deal, SALT)
    deal["resale_price"] = 400000
    assert not prove(deal, SALT, commitment, 15, tmp_path / "proof.json")


@pytest.mark.parametrize("resale_price, expected", [(321999, False), (322000, True)])
def test_exact_limit_is_the_same_as_in_the_python_model(deal, tmp_path, resale_price, expected):
    deal["resale_price"] = resale_price  # 322,000 gives exactly 15%
    commitment = compute_commitment(deal, SALT)
    assert prove(deal, SALT, commitment, 15, tmp_path / "proof.json") is expected
