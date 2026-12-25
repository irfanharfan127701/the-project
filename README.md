# ClaimLedger

An on-chain fact-check registry built as a GenLayer Intelligent Contract
(Python) and deployed on GenLayer Studio (studionet, chain 61999).

**Contract:** `0x51a3adeFe6a0ec6C4367A6Cb0009EE2391B2fDF6`
**Explorer:** https://explorer-studio.genlayer.com/address/0x51a3adeFe6a0ec6C4367A6Cb0009EE2391B2fDF6
**Deploy tx:** `0xf71209d6c10e1a7bf96483d41d2288a8a0c6555d76c69f4fe5c4e80525db74e2`

## What it does

Anyone can register a factual claim together with a public evidence URL.
Resolution uses GenLayer's core capability — subjective judgment under
consensus:

1. `submit_claim(claim, evidence_url)` stores the claim with status
   `pending` and returns its id.
2. `resolve_claim(id)` runs a non-deterministic block: the leader fetches
   the evidence page (`gl.nondet.web.get`) and asks an LLM
   (`gl.nondet.exec_prompt`) whether the page **supports**, **refutes**, or
   is **inconclusive** about the claim, using only the evidence text.
3. Validators independently re-run the whole fetch-and-judge task and only
   accept the leader's result if their own verdict matches (confidence
   within a tolerance) — a custom Equivalence Principle validator via
   `gl.vm.run_nondet_unsafe`, not a shape check.
4. The agreed verdict, confidence (0–100) and reasoning are stored
   on-chain with status `resolved`. A resolved claim cannot be resolved
   again, so outcomes are auditable and cannot be quietly edited.

Views: `get_claim(id)` returns the full JSON record, `get_count()`,
`get_owner()`.

## Why this needs GenLayer

Fact-checking against a live web page is inherently subjective and
non-deterministic: different nodes fetch at different times and LLMs phrase
reasoning differently. A regular EVM contract cannot fetch the web or call
an LLM at all. ClaimLedger gets consensus on the *decision* (the verdict)
while tolerating variation in wording — exactly what the Equivalence
Principle is for.

## Verified live test (2026-12-22)

- Claim #0: "The domain example.com is reserved for use in documentation
  examples and may be used without prior coordination or asking for
  permission." Evidence: https://example.com
- submit tx: `0x776aa31362c6e81bcaa90c84905371399647ba4f4d24f1044444cecd54f52ebf`
- resolve tx: `0x6f5e697f791319320386108b1419ad52ed55e078279a76d397b0e8a2ef179170`
- Result read back on-chain: status `resolved`, verdict **supported**,
  confidence **98**, with reasoning citing the evidence page.
  Both transactions decided `MAJORITY_AGREE`.

## How to use

Deploy `claim_ledger.py` in GenLayer Studio (no constructor arguments), or
interact with the deployed contract above:

- Write `submit_claim` with your claim and an evidence URL.
- Write `resolve_claim` with the returned id.
- Read `get_claim` to see the verdict.

Source: `claim_ledger.py` in this folder. Deploy/test scripts:
`deploy.py`, `test_claim.py` (genlayer-py, studionet).
