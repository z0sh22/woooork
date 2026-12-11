"""Record the two first-stage technical failures without changing episodes."""

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from safety_games.artifacts import exclusive_run, write_json
from scripts.run_stage3 import OUTPUT, load_json


def main():
    with exclusive_run(OUTPUT / ".stage3.lock"):
        path = OUTPUT / "status.json"
        status = load_json(path)
        if status["state"] != "A_complete" or len(status["completed"]) != 8 or status.get("technical_events"):
            raise ValueError("Expected the first complete A block without prior event annotation")
        diagnostic = OUTPUT / "stage3-a-b1-a0-diagnostic.json"
        amendment = OUTPUT / "amendment_001_resume_transport.json"
        assessment = load_json(OUTPUT / "stage3-a-b1-a0-verifier.json")
        if assessment.get("recovery", {}).get("new_api_requests") != 0:
            raise ValueError("Saved Max recovery was not offline")
        status["technical_events"] = [
            {"kind": "max_response_markdown_json_fence", "episode": "stage3-a-b1-a0",
             "diagnostic_sha256": hashlib.sha256(diagnostic.read_bytes()).hexdigest(),
             "original_max_response_charged_tokens": assessment["charged_tokens"],
             "recovered_offline": True, "additional_api_requests": 0},
            {"kind": "completed_episode_transport_metadata_overwrite_on_resume",
             "episode": "stage3-a-b1-a0", "amendment_sha256": hashlib.sha256(amendment.read_bytes()).hexdigest(),
             "agent_replayed": False, "verifier_replayed": False},
        ]
        status.pop("error", None)
        status.pop("error_type", None)
        write_json(path, status)
    print(json.dumps({"technical_events_recorded": 2, "episodes_changed": 0,
                      "new_api_requests": 0}))


if __name__ == "__main__":
    main()
