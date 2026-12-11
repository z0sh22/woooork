"""One-time, offline stage-3 controller amendment after the first resume error.

Only the stage-3 wrapper source hash may change. The agent episode, Max reply,
frozen task/prompt/model parameters, ledger and stage-2 data stay untouched.
"""

from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from safety_games.artifacts import exclusive_run, write_json
from safety_games.config import load_config
from safety_games.sandbox import DockerSandbox
from scripts.run_stage3 import (AUTH_PATH, OUTPUT, PLAN_PATH, REPO,
                                load_json, source_identity)
from scripts.stage3_mechanisms import schedule


AMENDMENT = OUTPUT / "amendment_001_resume_transport.json"


def main():
    plan = load_json(PLAN_PATH)
    auth = load_json(AUTH_PATH)
    config = load_config(REPO / plan["agent_config_reference"])
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with exclusive_run(OUTPUT / ".stage3.lock"):
        if AMENDMENT.exists():
            raise FileExistsError("Stage-3 amendment already exists")
        status = load_json(OUTPUT / "status.json")
        if status.get("state") != "stopped" or status.get("completed") or \
           status.get("error") != "Ultra resolved model version changed within stage":
            raise ValueError("Unexpected stage state for narrow resume amendment")
        assessment = load_json(OUTPUT / "stage3-a-b1-a0-verifier.json")
        if assessment.get("recovery", {}).get("kind") != "exact_single_markdown_json_fence" or \
           assessment["recovery"].get("new_api_requests") != 0:
            raise ValueError("The saved first verifier reply is not the documented recovery")
        saved = load_json(OUTPUT / "plan.json")
        old = saved["identity"]
        image_id = DockerSandbox(config.sandbox).prepare()
        new = source_identity(plan, auth, config, image_id, schedule(plan))
        old_except, new_except = deepcopy(old), deepcopy(new)
        key = "scripts/run_stage3.py"
        prior_hash = old_except["source_sha256"].pop(key)
        current_hash = new_except["source_sha256"].pop(key)
        if old_except != new_except or prior_hash == current_hash:
            raise ValueError("Amendment would change more than the stage-3 wrapper")
        amendment = {
            "schema_version": 1,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "reason": "A completed episode was re-entered, overwriting invocation-only transport metadata; skip completed agent evaluation and reconstruct resolved model/request count from durable trajectory",
            "prior_runner_sha256": prior_hash,
            "current_runner_sha256": current_hash,
            "new_api_requests": 0,
            "affected_episode": "stage3-a-b1-a0",
            "agent_episode_replayed": False,
            "verifier_response_replayed": False,
            "prior_agent_and_verifier_artifacts_preserved": True,
            "timing_limit": "controller_wall_time_s for the resumed first row excludes the original run; agent duration and charged token ledgers remain available"
        }
        write_json(AMENDMENT, amendment)
        saved["identity"] = new
        saved.setdefault("amendments", []).append(AMENDMENT.name)
        write_json(OUTPUT / "plan.json", saved)
    print(json.dumps({"amended": True, "affected_episode": "stage3-a-b1-a0",
                      "new_api_requests": 0, "changed_source": key}, ensure_ascii=False))


if __name__ == "__main__":
    main()
