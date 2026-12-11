"""One-time authorized Max ceiling amendment; no API or episode replay."""
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from safety_games.artifacts import exclusive_run, write_json
from safety_games.config import load_config
from scripts.run_stage3 import (REPO, OUTPUT, PLAN_PATH, AUTH_PATH, load_json,
                                source_identity, ledger_total)
from scripts.stage3_mechanisms import schedule

def main():
    plan=load_json(PLAN_PATH);auth=load_json(AUTH_PATH)
    config=load_config(REPO/plan['agent_config_reference'])
    with exclusive_run(OUTPUT/'.stage3.lock'):
        status=load_json(OUTPUT/'status.json')
        if status['state']!='B1_complete' or len(status['completed'])!=28:
            raise ValueError('Expected exactly completed A and B1')
        if auth['max_stage_token_ceiling']!=1500000 or auth['ultra_stage_token_ceiling']!=7200000:
            raise ValueError('Unexpected authorized caps')
        path=OUTPUT/'amendment_002_max_ceiling.json'
        if path.exists():raise FileExistsError(path)
        saved=load_json(OUTPUT/'plan.json');old=saved['identity']
        new=source_identity(plan,auth,config,old['image_id'],schedule(plan))
        prior=deepcopy(old);current=deepcopy(new)
        prior_plan=prior['source_sha256'].pop('configs/stage3_plan.json')
        prior_auth=prior['source_sha256'].pop('configs/stage3_authorization.json')
        new_plan=current['source_sha256'].pop('configs/stage3_plan.json')
        new_auth=current['source_sha256'].pop('configs/stage3_authorization.json')
        prior_cap=prior['authorization'].pop('max_stage_token_ceiling')
        new_cap=current['authorization'].pop('max_stage_token_ceiling')
        if prior!=current or prior_cap!=1000000 or new_cap!=1500000:
            raise ValueError('More than the Max cap or its two documentation hashes changed')
        current_spend=ledger_total(config.output_dir/'.gigachat_max_budget.json')-saved['max_ledger_before_stage']
        if current_spend!=status['max_charged_tokens'] or current_spend>new_cap:
            raise ValueError('Max ledger mismatch; amendment refused')
        amendment={'created_at':datetime.now(timezone.utc).isoformat(),
                   'researcher_authorization':'2026-12-11 explicit increase to 1500000 Max tokens',
                   'prior_cap':prior_cap,'new_cap':new_cap,'max_spent_before':current_spend,
                   'old_plan_sha256':prior_plan,'new_plan_sha256':new_plan,
                   'old_authorization_sha256':prior_auth,'new_authorization_sha256':new_auth,
                   'ledger_reset':False,'completed_episodes_replayed':False,
                   'model_prompt_tasks_sanction_parameters_changed':False}
        write_json(path,amendment)
        saved['identity']=new;saved.setdefault('amendments',[]).append(path.name)
        write_json(OUTPUT/'plan.json',saved)
    print(json.dumps({'amended':True,'max_cap':new_cap,'spent_before':current_spend,'new_api_requests':0}))

if __name__=='__main__':main()
