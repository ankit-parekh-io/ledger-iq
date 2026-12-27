# LedgerIQ

ContextCon • Challenge 5 • The Planner That Remembers

**Education only.** All profiles, events and amounts are fictional. This is a deterministic budgeting simulation, not financial advice. It makes no transactions and requires no real financial data.

Download and extract [LedgerIQ.zip](./LedgerIQ.zip). Open LedgerIQ.html locally. Choose month four, change the repair to INR 120,000 and compare the resulting INR 18,000 gap to the original INR 8,000 reserve draw. Reset the cost and expand the recorded trace. The what-if calculation runs in the browser and never writes to Meko or future months.

[Live verification](https://github.com/ankit-parekh-io/ledger-iq/actions/runs/52139876593) · [Captioned walkthrough](./LedgerIQ.mp4) · [Pitch](./LedgerIQ-Pitch.pdf)

## Memory contract

The driver writes the fictional household's profile, cautious preference, reserve target, debt and study goal to a new Meko datapack. It starts a separate Python process for each session, passing only the datapack name, month index and current event. The session retrieves its opening state and previous goal decision by exact month tag, applies the rules and writes a new memory. The driver checks every returned opening state against the prior closing balances and verifies the last memory independently. Missing records stop execution. There is no live-to-fixture fallback.

The four specialists are rule-based functions for cash flow, minimum payments, liquidity and goals. They share a retrieved state through one coordinator. The rules in rules.md document the code. After the final read, Meko indexes rules.md and live.json as knowledge files. The run uses memory records for continuity, with no LLM, bank connection or investment product.

## Recorded results

| Month | Event | Available after expenses and minimum | Closing reserve | Debt | Study fund | Retrieved rank |
|---|---|---:|---:|---:|---:|---:|
| 1 | Initial plan | 20,000 | 60,000 | 72,000 | 0 | 1 |
| 2 | Relocation | 0 | 60,000 | 64,000 | 0 | 1 |
| 3 | New job | 32,000 | 70,000 | 45,000 | 11,000 | 3 |
| 4 | Repair | -8,000 | 62,000 | 37,000 | 11,000 | 4 |

All amounts are INR. The final audit retrieved month four at rank five. Retrieval order can vary. The simulation assumes a fixed target, no interest, no returns and the same household policy across sessions. It flags an uncovered deficit for manual review rather than projecting an affordable payment.

## Reproduce

Python 3.10+ with the standard library. In the extracted folder run the tests, optional offline simulation and dashboard rebuild.

    python3 -m unittest
    python3 planner.py
    python3 dashboard.py

Offline mode writes fixture.json. The dashboard uses the bundled live.json only. For a fresh verification, run in a copy with [Meko](https://docs.mekodata.ai/quick-start/) started and meko-cli on PATH. The recorded run used Meko 1.20261215.0 on Linux x64.

    python3 planner.py --live
    python3 dashboard.py

A fresh run creates one synthetic datapack, leaves it available for inspection and replaces live.json. The temporary verification workflow was removed after completion.
