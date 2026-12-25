# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *
import json

# ClaimLedger — an on-chain fact-check registry.
#
# Anyone can register a factual claim together with a public evidence URL.
# Resolution is the interesting part: validators independently fetch the
# evidence page and ask an LLM whether the page supports, refutes, or is
# inconclusive about the claim. Consensus uses the Equivalence Principle
# with a custom validator: each validator re-runs the whole fetch+judge
# task and only accepts the leader's result if its own verdict matches.
# The agreed verdict, confidence and reasoning are stored on-chain, so the
# outcome is auditable and cannot be quietly edited afterwards.
#
# Lifecycle: submit_claim -> status "pending"
#            resolve_claim -> status "resolved" (verdict stored)
# A resolved claim cannot be resolved again; submit a new claim instead.

MAX_CLAIM_LEN = 500
MAX_EVIDENCE_CHARS = 6000
VERDICTS = ("supported", "refuted", "inconclusive")


class ClaimLedger(gl.Contract):
    claims: TreeMap[u256, str]  # id -> JSON record
    count: u256
    owner: str

    def __init__(self):
        self.count = u256(0)
        self.owner = str(gl.message.sender_address)

    # ---------- writes ----------

    @gl.public.write
    def submit_claim(self, claim: str, evidence_url: str) -> u256:
        claim = claim.strip()
        evidence_url = evidence_url.strip()
        if not claim or len(claim) > MAX_CLAIM_LEN:
            raise Exception("claim must be 1-500 characters")
        if not (evidence_url.startswith("https://") or evidence_url.startswith("http://")):
            raise Exception("evidence_url must be an http(s) URL")
        claim_id = self.count
        record = {
            "id": int(claim_id),
            "claim": claim,
            "evidence_url": evidence_url,
            "submitter": str(gl.message.sender_address),
            "status": "pending",
            "verdict": "",
            "confidence": 0,
            "reasoning": "",
        }
        self.claims[claim_id] = json.dumps(record)
        self.count = claim_id + u256(1)
        return claim_id

    @gl.public.write
    def resolve_claim(self, claim_id: u256) -> str:
        if claim_id not in self.claims:
            raise Exception("unknown claim id")
        record = json.loads(self.claims[claim_id])
        if record["status"] != "pending":
            raise Exception("claim already resolved")
        claim = record["claim"]
        url = record["evidence_url"]

        def judge() -> dict:
            # Runs on leader and, independently, on every validator.
            page = gl.nondet.web.get(url)
            body = page.body
            if isinstance(body, (bytes, bytearray)):
                body = body.decode("utf-8", errors="ignore")
            evidence = str(body)[:MAX_EVIDENCE_CHARS]
            prompt = f"""You are a careful fact-checker. Decide whether the evidence
page below supports or refutes the claim, using ONLY the evidence text.
If the evidence does not settle the claim either way, answer inconclusive.
Do not use outside knowledge.

CLAIM: {claim}

EVIDENCE (from {url}):
<evidence>
{evidence}
</evidence>

Reply with ONLY a JSON object, no markdown fences:
{{"verdict": "supported" | "refuted" | "inconclusive",
  "confidence": <integer 0-100>,
  "reasoning": "<one or two sentences citing what the evidence says>"}}"""
            raw = gl.nondet.exec_prompt(prompt)
            text = str(raw).strip()
            start, end = text.find("{"), text.rfind("}")
            if start < 0 or end <= start:
                raise Exception("LLM did not return JSON")
            parsed = json.loads(text[start:end + 1])
            verdict = str(parsed.get("verdict", "")).strip().lower()
            if verdict not in VERDICTS:
                raise Exception("invalid verdict from LLM")
            confidence = int(parsed.get("confidence", 0))
            confidence = max(0, min(100, confidence))
            return {
                "verdict": verdict,
                "confidence": confidence,
                "reasoning": str(parsed.get("reasoning", ""))[:600],
            }

        def validator_fn(leader_result) -> bool:
            if not isinstance(leader_result, gl.vm.Return):
                return False
            leader = leader_result.calldata
            if not isinstance(leader, dict) or leader.get("verdict") not in VERDICTS:
                return False
            # Independent verification: redo fetch + judgment, compare the
            # decision field exactly and confidence within a tolerance.
            mine = judge()
            return (
                mine["verdict"] == leader["verdict"]
                and abs(mine["confidence"] - int(leader["confidence"])) <= 40
            )

        result = gl.vm.run_nondet_unsafe(judge, validator_fn)
        record["status"] = "resolved"
        record["verdict"] = result["verdict"]
        record["confidence"] = int(result["confidence"])
        record["reasoning"] = result["reasoning"]
        self.claims[claim_id] = json.dumps(record)
        return json.dumps(record)

    # ---------- views ----------

    @gl.public.view
    def get_claim(self, claim_id: u256) -> str:
        if claim_id not in self.claims:
            raise Exception("unknown claim id")
        return self.claims[claim_id]

    @gl.public.view
    def get_count(self) -> u256:
        return self.count

    @gl.public.view
    def get_owner(self) -> str:
        return self.owner
