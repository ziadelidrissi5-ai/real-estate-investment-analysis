// Prints the Poseidon hash of the numbers given as arguments.
// Poseidon is a hash function designed for circuits: it needs far fewer
// constraints than SHA-256.
const { buildPoseidon } = require("circomlibjs");

buildPoseidon().then((poseidon) => {
  const numbers = process.argv.slice(2).map(BigInt);
  console.log(poseidon.F.toString(poseidon(numbers)));
  process.exit(0);
});
