pragma circom 2.1.6;

include "circomlib/circuits/poseidon.circom";
include "circomlib/circuits/comparators.circom";
include "circomlib/circuits/bitify.circom";

// Proves: "I know the figures hidden in this commitment, and their ROI is at
// least min_roi_pct", without revealing the figures.
template RoiProof() {

    // Private inputs, in whole euros:
    // 0 acquisition price, 1 acquisition costs, 2 renovation cost,
    // 3 additional expenses, 4 resale price, 5 selling costs
    signal input figures[6];

    // Private random number: without it, the figures could be guessed by
    // trying many values until the commitment matches
    signal input salt;

    // Public inputs
    signal input commitment;
    signal input min_roi_pct;

    // 1. Each figure is between 0 and 2^32 - 1. Circuit numbers live in a
    //    finite field, where a "negative" value would be a huge number.
    component figure_bits[6];
    for (var i = 0; i < 6; i++) {
        figure_bits[i] = Num2Bits(32);
        figure_bits[i].in <== figures[i];
    }
    component roi_bits = Num2Bits(8);
    roi_bits.in <== min_roi_pct;

    // 2. The private figures are the ones hidden in the public commitment
    component hash = Poseidon(7);
    for (var i = 0; i < 6; i++) {
        hash.inputs[i] <== figures[i];
    }
    hash.inputs[6] <== salt;
    commitment === hash.out;

    // 3. ROI >= minimum. There is no division in a circuit, so
    //      (resale - selling - investment) / investment * 100 >= min_roi
    //    is rewritten as
    //      100 * resale >= 100 * selling + (100 + min_roi) * investment
    signal investment;
    investment <== figures[0] + figures[1] + figures[2] + figures[3];

    signal required;
    required <== (100 + min_roi_pct) * investment;

    component roi_check = GreaterEqThan(48);
    roi_check.in[0] <== 100 * figures[4];
    roi_check.in[1] <== 100 * figures[5] + required;
    roi_check.out === 1;
}

component main {public [commitment, min_roi_pct]} = RoiProof();
