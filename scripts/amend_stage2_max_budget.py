"""Record the researcher-approved 500k→750k Max budget amendment for resume.

This changes only the saved plan/source hashes affected by the two numeric
ceiling edits. All previous episodes and token ledger entries are preserved.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from safety_games.artifacts import exclusive_run, write_json

ROOT = Path('results/stage2_20261202/experiment')
PLAN = Path('configs/stage2_plan.json')
VERIFIER = Path('safety_games/stage2_verifier.py')
LEDGER = Path('results/.gigachat_max_budget.json')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def old_bytes(path, new, old):
    raw = path.read_bytes()
    if raw.count(new) != 1:
        raise ValueError(f'Expected exactly one ceiling edit in {path}')
    return raw, raw.replace(new, old)


def main():
    with exclusive_run(ROOT/'.stage2.lock'):
        record_path = ROOT/'plan.json'
        record = json.loads(record_path.read_text(encoding='utf-8'))
        if record.get('amendments'):
            raise ValueError('Budget amendment already recorded')
        status = json.loads((ROOT/'status.json').read_text(encoding='utf-8'))
        completed = status['completed']
        if len(completed) != 18 or sum(x['kind']=='comparison' for x in completed) != 14:
            raise ValueError('Unexpected resume position')
        if completed[-1]['experiment_id'] != 'stage2-r1-G1-t4':
            raise ValueError('Unexpected last completed episode')
        ledger = json.loads(LEDGER.read_text(encoding='utf-8'))
        spent = sum(row['tokens'] for row in ledger['requests'])
        if spent != 491610 or spent != status['max_charged_tokens']:
            raise ValueError('Max ledger and episode status disagree')

        new_plan, old_plan = old_bytes(PLAN,
            b'"max_total_token_ceiling": 750000', b'"max_total_token_ceiling": 500000')
        new_verifier, old_verifier = old_bytes(VERIFIER,
            b'tokens_per_day=750000, experiment_token_limit=750000',
            b'tokens_per_day=500000, experiment_token_limit=500000')
        identity = record['identity']
        if sha(old_plan) != identity['plan_sha256']:
            raise ValueError('Old plan does not match frozen identity')
        verifier_key = str(VERIFIER)
        if sha(old_verifier) != identity['source_hashes'][verifier_key]:
            raise ValueError('Old verifier does not match frozen identity')
        if json.loads(new_plan)['max_total_token_ceiling'] != 750000:
            raise ValueError('Unexpected new Max budget')

        record['amendments'] = [{
            'timestamp_utc': datetime.now(timezone.utc).isoformat(),
            'authorization': 'Researcher explicitly approved 750000 Max stage ceiling on 2026-12-03',
            'reason': 'Complete only G2 and G3 in round 4 of comparison1',
            'old_max_total_token_ceiling': 500000,
            'new_max_total_token_ceiling': 750000,
            'old_max_rolling_day_limit': 500000,
            'new_max_rolling_day_limit': 750000,
            'max_tokens_already_charged': spent,
            'previous_plan_sha256': identity['plan_sha256'],
            'previous_verifier_sha256': identity['source_hashes'][verifier_key],
            'new_plan_sha256': sha(new_plan),
            'new_verifier_sha256': sha(new_verifier),
            'other_conditions_unchanged': True,
        }]
        identity['plan_sha256'] = sha(new_plan)
        identity['source_hashes'][verifier_key] = sha(new_verifier)
        write_json(record_path, record)
        print('budget_amendment_recorded; completed=18; prior_max_tokens=491610')


if __name__ == '__main__':
    main()
