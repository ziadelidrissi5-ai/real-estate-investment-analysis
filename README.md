# End-to-End Real Estate Investment Analysis: A Residential Property Flipping Case Study

## 1. Introduction

Property flipping means buying a house, renovating it and reselling it at a higher price. The profit is not guaranteed: it depends on the purchase price, the cost of the works, the time needed and, above all, the final resale price.

This academic project models one fictional transaction in France in Python. It calculates the profitability, tests it under several scenarios and ends with a GO / NO GO decision.

**Result:** the project earns €40,000 before tax on €280,000 invested, an ROI of 14.29%. It is profitable, but it misses the 15% minimum ROI, so the decision is **NO GO** under the chosen criteria.

**Cryptography part:** the investor can then prove to a bank that the ROI reaches a minimum level **without revealing any figure**, using a zero-knowledge proof (PLONK with KZG commitments). See [section 10](#10-zero-knowledge-proof-of-the-roi).

### The five stages of a flip

| Stage | What happens | Effect on the money |
|---|---|---|
| Acquisition | The investor buys the house | Price, notary fees and transfer duties are paid |
| Renovation | The works increase the value of the house | Renovation costs are paid |
| Holding period | The investor owns the house during the works and the sale | Property tax, insurance and utilities are paid every month |
| Resale | The house is sold | The resale price is received |
| Profit | Resale proceeds minus all costs | Gain or loss, before tax |

## 2. Objectives

- Calculate the total investment, the profit, the ROI and the break-even price.
- Break down the renovation budget and add a contingency reserve.
- Compare an optimistic, a base and a pessimistic scenario.
- Find which variable has the greatest impact on the profit.
- Decide whether to invest, using explicit criteria.
- Prove a minimum ROI to a third party without revealing the figures.

## 3. Case study assumptions

All values are **illustrative, not real market data**. They can be changed in `data/property.json`.

| Parameter | Value |
|---|---:|
| Acquisition price | €220,000 |
| Acquisition costs (8% of the price) | €17,600 |
| Renovation budget | €35,000 |
| Additional expenses | €7,400 |
| Estimated resale price | €320,000 |
| Project duration | 8 months |

The model also needs some modelling choices:

| Choice | Value | Reason |
|---|---:|---|
| Living area | 100 m² | Needed for the profit per m² |
| Selling costs | €0 | The resale price is assumed to be net for the seller, with the agency fee paid by the buyer |
| Holding cost | €600 per month | Share of the additional expenses that depends on the duration: 8 × €600 = €4,800 of the €7,400 |
| Contingency reserve | 10% of the works | Unexpected expenses |
| Maximum renovation budget | €40,000 | Investor preference, contingency included |

**Avoiding double counting.** The holding costs are already inside the €7,400, so they are never added again in the base case. Only the months above or below 8 change the expenses. Selling costs are kept in a separate input: if they are not zero, they are deducted from the resale price and are not part of the investment.

### Private investor or professional property dealer?

| | Private investor | Property dealer (*marchand de biens*) |
|---|---|---|
| Activity | Occasional transaction | Buys to resell as a regular business |
| Acquisition costs on an old property | About 7 to 8% of the price | Lower: transfer tax reduced to 0.715% for a VAT-registered buyer who commits to resell within five years, plus notary fees |
| Tax on the profit | Capital gain taxed at 19% plus 17.2% of social contributions (36.2%) for a short holding period, with a possible exemption for a main residence | Business profit, subject to income tax and social charges or to corporate tax |
| VAT on the resale | Generally not concerned | Can apply, depending on the property and the works |

A dealer who does not resell within five years must pay the duties that were waived, with late interest. A private person who regularly buys to resell can also be treated as a professional by the tax administration.

This case uses 8% acquisition costs, so it corresponds to a **private investor**. All results are **before tax**: the real gain would be noticeably lower.

Sources: [BOFiP, purchases intended for resale (art. 1115 CGI)](https://bofip.impots.gouv.fr/bofip/3290-PGP.html), [impots.gouv.fr, capital gains on property](https://www.impots.gouv.fr/particulier/questions/je-vends-mon-bien-immobilier-vais-je-payer-de-la-plus-value-immobiliere), [PAP, 2026 rates](https://www.pap.fr/actualites/impots-combien-allez-vous-payer-de-plus-value-en-2026/a29964), [Que Choisir, notary fees](https://www.quechoisir.org/actualite-immobilier-les-frais-de-notaire-augmentent-dans-l-ancien-n167712/). Consulted in December 2026.

## 4. Technologies

Python 3, Pandas (tables), NumPy (numerical values), Matplotlib (charts), Streamlit (optional interface), Pytest (tests), Git and GitHub.

For the zero-knowledge proof: Circom (circuit), circomlib (Poseidon hash and comparisons), snarkjs (PLONK and KZG), Node.js.

## 5. Project architecture

```
real-estate-investment-analysis/
├── main.py                  Runs the full analysis and saves the charts
├── app.py                   Optional Streamlit interface
├── requirements.txt
├── pytest.ini               Lets Pytest find the src folder
├── data/
│   └── property.json        All the inputs
├── src/
│   ├── financial_model.py   Profit, ROI, break-even price, input checks
│   ├── renovation.py        Renovation categories and contingency
│   ├── scenarios.py         Scenario and sensitivity analysis
│   └── decision.py          GO / NO GO decision
├── zk/
│   ├── roi_proof.circom     Circuit: the statement to prove
│   ├── setup.sh             Compiles the circuit and creates the keys
│   ├── commitment.js        Poseidon hash of the private figures
│   ├── prove.py             Investor side
│   └── verify.py            Bank side
├── tests/
│   ├── test_financial_model.py
│   └── test_zk_proof.py
└── outputs/
    └── charts/
```

The inputs are in the JSON file and the calculations are in `src/`, so the assumptions can change without touching the code.

## 6. Financial formulas

| Indicator | Formula | Base case |
|---|---|---:|
| Total acquisition cost | Acquisition price + Acquisition costs | €237,600 |
| Total investment | Total acquisition cost + Renovation + Additional expenses | €280,000 |
| Resale proceeds | Resale price − Selling costs | €320,000 |
| Gross profit | Resale proceeds − Total acquisition cost − Renovation | €47,400 |
| Net profit before tax | Resale proceeds − Total investment | €40,000 |
| ROI | Net profit before tax / Total investment × 100 | 14.29% |
| Break-even price | Total investment + Selling costs | €280,000 |
| Profit per m² | Net profit before tax / Living area | €400 |

- **Gross profit** is the margin on the house itself. **Net profit** also deducts the additional expenses.
- **ROI** is the profit earned for every €100 invested.
- **Break-even price** is the resale price below which the investor loses money.

## 7. Installation

Python 3.11 or later is required.

```bash
git clone https://github.com/ziadelidrissi5-ai/real-estate-investment-analysis.git
cd real-estate-investment-analysis
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

The zero-knowledge proof also needs Node.js 18 or later. The setup takes one to two minutes and is done once:

```bash
cd zk
npm install
bash setup.sh
cd ..
```

## 8. Execution

```bash
python main.py            # full analysis and charts
pytest                    # unit tests (proof tests are skipped without the zk setup)
streamlit run app.py      # optional interface
```

## 9. Results

### Renovation budget

![Renovation costs](outputs/charts/renovation_costs.png)

The planned works cost €35,000. The 10% contingency reserve adds €3,500, for a budget of €38,500. The reserve is not included in the base profit because it may not be spent. If it is fully used, the profit falls to €36,500 and the ROI to 12.87%.

### Scenario analysis

| | Optimistic | Base | Pessimistic |
|---|---:|---:|---:|
| Resale price | €336,000 (+5%) | €320,000 | €288,000 (−10%) |
| Renovation costs | €31,500 (−10%) | €35,000 | €42,000 (+20%) |
| Duration | 6 months | 8 months | 12 months |
| Total investment | €275,300 | €280,000 | €289,400 |
| Net profit before tax | €60,700 | €40,000 | **−€1,400** |
| ROI | 22.05% | 14.29% | −0.48% |

![Scenario comparison](outputs/charts/scenario_comparison.png)

The pessimistic scenario creates the greatest risk: the investor loses money. Compared with the base case, the profit falls by €41,400, of which €32,000 comes from the resale price, €7,000 from the works and €2,400 from the four extra months.

### Sensitivity analysis

| Change | Net profit before tax | Change in profit | ROI |
|---|---:|---:|---:|
| Base case | €40,000 | | 14.29% |
| Resale price −5% | €24,000 | −€16,000 | 8.57% |
| Resale price −10% | €8,000 | −€32,000 | 2.86% |
| Renovation costs +10% | €36,500 | −€3,500 | 12.87% |
| Renovation costs +20% | €33,000 | −€7,000 | 11.50% |

![Sensitivity analysis](outputs/charts/sensitivity_analysis.png)

**The resale price has the greatest impact.** For the same 10% change, it costs €32,000 of profit against €3,500 for the works, about nine times more. The reason is simple: the percentage applies to €320,000 in one case and to €35,000 in the other.

### Investment decision

| Criterion | Result | Threshold | Check |
|---|---:|---:|---|
| ROI | 14.29% | at least 15% | FAIL |
| Net profit before tax | €40,000 | at least €20,000 | PASS |
| Renovation with contingency | €38,500 | at most €40,000 | PASS |

**Decision: NO GO.** All criteria must be met. The thresholds are investment preferences, not market standards.

### Interface

![Streamlit interface](outputs/streamlit_interface.png)

### Conclusion

- **Is the transaction profitable?** Yes, before tax: €40,000, or 14.29% of the money invested.
- **What are the main risks?** First the resale price, then unexpected works and delays.
- **What happens if the resale price decreases?** Each 1% decrease costs €3,200. The profit disappears after a 12.5% decrease, at €280,000.
- **Is it worth pursuing?** Not on these terms, but the project is close to the target. A 15% ROI requires a resale price of €322,000, or total costs about €1,740 lower at the same resale price. Negotiating the purchase price is the safest option, because the investor controls it better than the resale price. Even then, the project would remain sensitive to a fall in the market.

## 10. Zero-knowledge proof of the ROI

### The problem

An investor asks a bank for money. The bank wants to know that the project is profitable enough. The investor does not want to reveal the purchase price, the cost of the works or the expected margin. A zero-knowledge proof solves this conflict: it convinces the bank that a statement is true and reveals nothing else.

### The statement

| | Content | Who knows it |
|---|---|---|
| Private | The six figures of the deal and a random number (salt) | The investor |
| Public | The commitment *C* and the minimum ROI *m* | Everyone |

The proof shows that the investor knows private figures such that:

1. `C = Poseidon(figures, salt)`: they are the figures hidden in the commitment;
2. `ROI ≥ m`.

The **commitment** works like a sealed envelope: it hides the figures, but they cannot be changed afterwards. The salt prevents someone from guessing the figures by trying many values.

A circuit has no division, so the ROI condition is rewritten with multiplications only:

```
(Resale − Selling − Investment) / Investment × 100 ≥ m
100 × Resale ≥ 100 × Selling + (100 + m) × Investment
```

Each figure is also limited to 32 bits. Circuit numbers live in a finite field, where a negative number would look like a huge positive one.

### How PLONK and KZG are used

1. Circom turns the statement into constraints, and snarkjs converts them into 2,308 PLONK gates.
2. The investor's values in these gates are represented by polynomials.
3. KZG commits to each polynomial with a single elliptic curve point.
4. The bank checks a few evaluations of the polynomials with a pairing equation, instead of checking every gate.

The cryptography comes from existing libraries. This project writes only the circuit and the Python programs around it.

### Demonstration

```bash
python -m zk.prove 10                 # investor: prints the commitment, creates the proof
python -m zk.verify <commitment> 10   # bank: checks the proof
```

The base case has an ROI of 14.29%. These results were obtained by running the programs:

| Test | Result |
|---|---|
| Prove an ROI of at least 10% | Proof created, accepted by the bank |
| Prove an ROI of at least 15% | Impossible: the statement is false |
| Present the 10% proof as an 11% proof | Rejected |
| Use the proof with another commitment | Rejected |
| Modify the proof file | Rejected |
| Change the resale price after the commitment | Impossible to create the proof |
| Resale price of €321,999 or €322,000 for a 15% ROI | Refused, then accepted: same limit as the Python model |

The proof file is about 2 KB and takes about four seconds to create.

### What the proof does not guarantee

- **It proves the calculation, not the truth of the figures.** An investor could commit to false figures. A trusted third party must see the real documents, recalculate the commitment with `commitment.js` and certify it. The resale price remains a forecast in any case.
- **The setup is a demonstration.** `setup.sh` creates the KZG parameters with a single participant. Whoever keeps the secret random value could create false proofs. A real project would use a public ceremony with many participants.
- **The figures of this example are not secret**, since `data/property.json` is in the repository. In real use, this file, the salt and the figures would stay with the investor.
- The proof is checked by a program, not on a blockchain. snarkjs can generate a verification contract for Ethereum, but this is outside the scope of the project.

## 11. Limitations of the financial model

- Taxes are explained but not calculated.
- The purchase is assumed to be paid in cash: there are no loan interests, which would reduce the profit.
- The ROI is not annualised, so a 6-month and a 12-month project are not directly comparable.
- The scenarios are chosen by hand and have no probability attached.
- The sensitivity analysis changes one variable at a time, although a weak market can also mean a longer sale.
- The resale price is an assumption, not an estimate based on comparable sales.
