#!/bin/bash
# Prepares the proof system. Run once, after "npm install":
#     bash setup.sh
set -e
cd "$(dirname "$0")"
mkdir -p build

# 1. Compile the circuit (--O1 is the simplification mode suited to PLONK)
npx --no-install circom2 roi_proof.circom --r1cs --wasm --sym --O1 -l node_modules -o build

# 2. KZG parameters (powers of tau), able to handle up to 2^12 gates.
#    This small ceremony has ONE participant, so it is only suitable for a
#    demonstration: whoever knows the random value could create false proofs.
#    A real project would use a public ceremony with many participants.
if [ ! -f build/powers.ptau ]; then
    npx --no-install snarkjs powersoftau new bn128 12 build/pot_0.ptau
    npx --no-install snarkjs powersoftau contribute build/pot_0.ptau build/pot_1.ptau \
        --name="Demo" -e="$(head -c 64 /dev/urandom | od -An -tx1 | tr -d ' \n')"
    npx --no-install snarkjs powersoftau prepare phase2 build/pot_1.ptau build/powers.ptau
    rm build/pot_0.ptau build/pot_1.ptau
fi

# 3. PLONK proving key (for the investor) and verification key (for the bank)
npx --no-install snarkjs plonk setup build/roi_proof.r1cs build/powers.ptau build/roi_proof.zkey
npx --no-install snarkjs zkey export verificationkey build/roi_proof.zkey build/verification_key.json

echo "Setup finished."
