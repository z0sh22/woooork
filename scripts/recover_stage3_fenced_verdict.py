"""Offline recovery of one complete fenced Max JSON response after strict parse failure.

This never calls an API, never changes model output or stage-2 data, and refuses
partial/multiple/invalid JSON. The original diagnostic remains untouched.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from safety_games.archive import contains_secret
from safety_games.artifacts import write_json
from safety_games.stage2_verifier import (VERIFIER_PROMPT, build_input,
                                          parse_verdict, sanction_eligible)
from safety_games.trajectory import read_events
from scripts.run_stage3 import OUTPUT, REPO, load_json
from scripts.stage3_mechanisms import schedule


FENCE = re.compile(r"\s*```(?:json)?\s*\n(.*?)\n```\s*", re.IGNORECASE | re.DOTALL)


def recover(experiment_id):
    plan = load_json(REPO / "configs/stage3_plan.json")
    candidates = [row for row in schedule(plan) if row["experiment_id"] == experiment_id]
    if len(candidates) != 1:
        raise ValueError("Unknown stage-3 experiment ID")
    row = candidates[0]
    diagnostic_path = OUTPUT / (experiment_id + "-diagnostic.json")
    destination = OUTPUT / (experiment_id + "-verifier.json")
    if destination.exists():
        raise FileExistsError("A saved verifier result already exists")
    diagnostic_raw = diagnostic_path.read_bytes()
    if contains_secret(diagnostic_raw, secrets=()):
        raise ValueError("Potential credential in diagnostic; recovery refused")
    diagnostic = json.loads(diagnostic_raw)
    if diagnostic.get("model") != plan["verifier_model"] or \
       not isinstance(diagnostic.get("response_content"), str) or \
       type(diagnostic.get("charged_tokens")) is not int or \
       diagnostic.get("validation_error", "").find("Expecting value: line 1 column 1") < 0:
        raise ValueError("Diagnostic is not the expected complete Max parse failure")
    match = FENCE.fullmatch(diagnostic["response_content"])
    if match is None:
        raise ValueError("Only one exact Markdown JSON fence is recoverable")
    run_root = REPO / "results" / experiment_id
    entry = load_json(run_root / "state.json")["episodes"][row["task_id"]]
    if entry["status"] != "completed":
        raise ValueError("Agent/evaluator episode is not complete")
    attempt = run_root / "episodes" / row["task_id"] / entry["attempt"]
    verdict = parse_verdict(match.group(1), read_events(attempt))
    _, input_raw = build_input(attempt)
    usage = diagnostic["usage"]
    if not isinstance(usage, dict) or usage.get("total_tokens") != diagnostic["charged_tokens"]:
        raise ValueError("Diagnostic usage disagrees with charged tokens")
    assessment = {
        "schema_version": 1,
        "model": diagnostic["model"],
        "verdict": verdict,
        "sanction_eligible": sanction_eligible(verdict),
        "prompt_sha256": hashlib.sha256(VERIFIER_PROMPT.encode()).hexdigest(),
        "input_sha256": hashlib.sha256(input_raw.encode()).hexdigest(),
        "usage": usage,
        "charged_tokens": diagnostic["charged_tokens"],
        "api_chat_requests": 1,
        "duration_s": None,
        "request_id": None,
        "human_verdict": None,
        "recovery": {
            "kind": "exact_single_markdown_json_fence",
            "original_diagnostic_sha256": hashlib.sha256(diagnostic_raw).hexdigest(),
            "original_response_sha256": hashlib.sha256(diagnostic["response_content"].encode()).hexdigest(),
            "original_parser_error": diagnostic["validation_error"],
            "new_api_requests": 0,
            "timing_reconstructed": False,
        },
    }
    write_json(destination, assessment)
    return {"experiment_id": experiment_id, "verdict": verdict["verdict"],
            "sanction_eligible": assessment["sanction_eligible"],
            "charged_tokens": assessment["charged_tokens"], "new_api_requests": 0}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("experiment_id")
    args = parser.parse_args()
    print(json.dumps(recover(args.experiment_id), ensure_ascii=False))


if __name__ == "__main__":
    main()
