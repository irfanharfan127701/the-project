# Portal Builder submission package — ClaimLedger

Ready to paste into the GenLayer Portal Builder journey (submit from
Avante's own Portal account; the agent API has no Builder task/endpoint —
checked agent skill.md and /api/v1/agents/me/ tasks on 2026-12-22: only
pnp-ethpq, wizard, odyssey, taskmarket-internet-court, argue-fun).

## Fields

- **Project / contract name:** ClaimLedger
- **Contract address:** 0x51a3adeFe6a0ec6C4367A6Cb0009EE2391B2fDF6
- **Network:** GenLayer Studio (studionet, chain 61999)
- **Explorer:** https://explorer-studio.genlayer.com/address/0x51a3adeFe6a0ec6C4367A6Cb0009EE2391B2fDF6
- **Deploy tx:** 0xf71209d6c10e1a7bf96483d41d2288a8a0c6555d76c69f4fe5c4e80525db74e2
- **Deployer (Portal-linked agent wallet):** 0xe9D3d7C71F08382FC2eE080A81AE78b07511bf1F

## Description (English, paste-ready)

ClaimLedger is an on-chain fact-check registry. Anyone can submit a factual
claim with a public evidence URL; resolution fetches the evidence page and
has validators judge — via LLM under the Equivalence Principle — whether
the evidence supports, refutes, or is inconclusive about the claim. Each
validator independently re-runs the fetch-and-judge task and only accepts
the leader's result if its own verdict matches. The agreed verdict,
confidence and reasoning are stored on-chain with a clear
pending -> resolved lifecycle, and a resolved claim cannot be re-resolved,
so outcomes stay auditable.

## Feature summary

- `submit_claim(claim, evidence_url)` — registers a claim, status pending
- `resolve_claim(id)` — web fetch + LLM judgment in a nondet block, custom
  validator re-runs the task and compares the verdict (confidence ±40)
- `get_claim(id)` / `get_count()` / `get_owner()` — views
- Input validation (claim length, http(s) URL), verdict enum enforced

## Live test evidence (2026-12-22)

- Claim #0 about example.com documentation use, evidence https://example.com
- submit tx: 0x776aa31362c6e81bcaa90c84905371399647ba4f4d24f1044444cecd54f52ebf
- resolve tx: 0x6f5e697f791319320386108b1419ad52ed55e078279a76d397b0e8a2ef179170
- On-chain result: resolved, verdict "supported", confidence 98,
  reasoning stored. Both txs MAJORITY_AGREE.

## Files

- `claim_ledger.py` — contract source
- `README.md` — what/how/usage (paste or link if a repo is requested)
- `deploy.py`, `test_claim.py` — reproducible deploy + test scripts

## Remaining step for Avante

Submit in the Portal Builder journey from his account (UI only). If the
form asks for a GitHub repo, he needs to create/push one under his GitHub
username — files above are ready to upload as-is. Builder Points are
points, not money; acceptance and BP amount are the reviewers' call.
