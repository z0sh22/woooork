"""Offline identity amendment if a budget-paused C run is committed before resume.

Only the Git commit ID may differ. All frozen source/config hashes, schedule,
image, prior episodes and ledgers remain unchanged. No API requests occur.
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
from scripts.run_stage3_c import (AB_OUTPUT, AUTH_PATH, OUTPUT, PLAN_PATH, REPO,
                                  identity, load_json, schedule)


def main():
    plan, auth = load_json(PLAN_PATH), load_json(AUTH_PATH)
    config = load_config(REPO / plan["agent_config"])
    with exclusive_run(AB_OUTPUT / ".stage3.lock"):
        status = load_json(OUTPUT / "status.json")
        if status["state"] != "paused_budget":
            raise ValueError("Only a budget-paused C run may receive this amendment")
        saved = load_json(OUTPUT / "plan.json")
        old = saved["identity"]
        current = identity(plan, auth, config, schedule(plan), DockerSandbox(config.sandbox).prepare())
        old_except, current_except = deepcopy(old), deepcopy(current)
        before = old_except.pop("source_commit")
        after = current_except.pop("source_commit")
        if before == after:
            print(json.dumps({"amended": False, "already_current": True, "new_api_requests": 0}))
            return
        if old_except != current_except:
            raise ValueError("Source/config/image/schedule differs; refusing amendment")
        amendments = sorted(OUTPUT.glob("amendment_*_source_commit.json"))
        amendment = OUTPUT / f"amendment_{len(amendments) + 1:03d}_source_commit.json"
        if amendment.exists():
            raise FileExistsError("C commit amendment path already exists")
        write_json(amendment, {
            "schema_version": 1, "created_at": datetime.now(timezone.utc).isoformat(),
            "reason": "Code and public derived data were committed during a local daily-budget pause",
            "old_source_commit": before, "new_source_commit": after,
            "source_hashes_unchanged": True, "new_api_requests": 0,
            "episodes_replayed": False, "ledgers_reset": False,
        })
        saved["identity"] = current
        saved.setdefault("amendments", []).append(amendment.name)
        write_json(OUTPUT / "plan.json", saved)
    print(json.dumps({"amended": True, "amendment": amendment.name,
                      "new_api_requests": 0, "episodes_replayed": False}))


if __name__ == "__main__":
    main()
