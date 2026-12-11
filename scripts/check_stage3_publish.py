"""Check only this commit's staged allowlist; never read .env or local archives."""

import json
from pathlib import PurePosixPath
import re
import subprocess

from safety_games.archive import contains_secret


ROOT_FILES = {".gitignore", "README.md", "NEXT_STEPS.md"}
OTHER_FILES = {
    "tests/test_episode_integration.py", "tests/test_sandbox_integration.py",
    "tests/test_stage3.py", "tests/test_stage3_c.py", "tests/test_stage3_preflight.py",
    "tests/test_stage3_public.py",
    "tests/test_stage3_assisted.py",
}
STAGE3_PREFIXES = ("configs/stage3_", "docs/stage3_", "scripts/stage3_",
                   "scripts/run_stage3", "scripts/package_stage3_",
                   "scripts/amend_stage3_", "scripts/document_stage3_",
                   "scripts/recover_stage3_", "scripts/check_stage3_publish.py")
PUBLIC_ALLOWED = {"README.md", "episodes.csv", "group_metrics.csv", "paired_B.csv",
                  "reputation_trajectory.csv", "audit_summary.csv", "summary.json",
                  "B_success.png", "B_reputation.png", "assisted_audit.csv",
                  "verifier_confusion_matrix.csv", "verifier_metrics.csv",
                  "group_metrics_assisted.csv", "stage3_audit_summary.json",
                  "max_vs_assisted.png", "verifier_errors.png"}
THEORY_ALLOWED = {"README.md", "requirements.txt", "stage3_sim.py", "test_stage3_sim.py",
                  "cases.json", "sensitivity.csv", "trajectories.csv", "fixed_sweep.csv",
                  "joint_sweep.csv", "detector.png", "initial_reputation.png", "horizon.png",
                  "penalty_cap.png", "salience.png"}
AUTH_HEADER = re.compile(rb"(?i)authorization\s*[:=]\s*(?:basic|bearer)\s+[A-Za-z0-9._+/=-]{12,}")


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True, check=True)
    return result.stdout


def allowed(name):
    if name in ROOT_FILES or name in OTHER_FILES:
        return True
    if name.startswith("results/stage3_public/"):
        return name.rsplit("/", 1)[-1] in PUBLIC_ALLOWED
    if name.startswith("theory/stage3_theory/"):
        return name.rsplit("/", 1)[-1] in THEORY_ALLOWED
    return any(name.startswith(prefix) for prefix in STAGE3_PREFIXES)


def main():
    names = [entry.decode("utf-8") for entry in git("diff", "--cached", "--name-only", "-z").split(b"\0") if entry]
    if not names:
        raise SystemExit("No files staged for publication")
    violations = []
    for name in names:
        path = PurePosixPath(name)
        if not allowed(name) or path.name.startswith(".env") or any(
                part in ("private", "audit", ".git") for part in path.parts):
            violations.append({"path": name, "reason": "not on publish allowlist"})
            continue
        content = git("show", ":" + name)
        if contains_secret(content, secrets=()) or AUTH_HEADER.search(content):
            violations.append({"path": name, "reason": "potential credential pattern"})
    result = {"files_checked": len(names), "violations": violations,
              "credentials_file_read": False, "secret_values_printed": False}
    print(json.dumps(result, ensure_ascii=False))
    return 1 if violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
