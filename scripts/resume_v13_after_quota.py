"""Resume the already approved v1.3 schedule when rolling local quota permits."""
from datetime import datetime,timezone,timedelta
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from safety_games.api import QuotaLedger
from safety_games.artifacts import exclusive_run,write_json
from safety_games.config import load_config

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/'results/gigachat-ultra-v13-pilot-20261202'
STATE=RUN/'quota_resume.json'
DEADLINE=datetime(2026,12,3,23,0,tzinfo=timezone(timedelta(hours=3))).timestamp()


def load(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def finalize():
    for script in ('summarize_v13.py','package_v13_audit.py'):
        result=subprocess.run([sys.executable,str(ROOT/'scripts'/script)],cwd=ROOT,
                              stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False)
        if result.returncode:
            write_json(STATE,{'state':'results_complete_artifact_error','script':script})
            return 1
    write_json(STATE,{'state':'completed','episodes':12,
                      'summary':'results/baseline-v1.3-preparation/summary.json',
                      'audit_archive':'results/baseline-v1.3-preparation/v13-manual-audit-extended.zip'})
    return 0


def main():
    with exclusive_run(RUN/'.quota-resume.lock'):
        config=load_config(ROOT/'configs/baseline_v1_3_exploratory.toml')
        ledger=QuotaLedger(ROOT/'results/.gigachat_api_budget.json',config.budget)
        plan=load(RUN/'plan.json')['identity']
        if plan['episode_limit']!=12 or plan['charged_token_ceiling']!=2400000:
            raise ValueError('Frozen plan does not match approval')
        while time.time()<DEADLINE:
            status=load(RUN/'status.json')
            if status['state']=='completed':
                return finalize()
            if status['state'] not in ('stopped','checkpoint_4','running'):
                write_json(STATE,{'state':'unexpected_status','status':status['state']})
                return 1
            if status['state']=='stopped' and status.get('error_type') not in ('BudgetExceeded',):
                write_json(STATE,{'state':'infrastructure_stop','error_type':status.get('error_type')})
                return 1
            quota=ledger.daily_status(200000)
            if not quota['ready_now']:
                write_json(STATE,{'state':'waiting_for_daily_quota','episodes':len(status['completed']),
                                  'ready_at_epoch':quota['ready_at_epoch']})
                time.sleep(min(60,max(1,quota['ready_at_epoch']-time.time())))
                continue
            write_json(STATE,{'state':'resuming','episodes':len(status['completed'])})
            result=subprocess.run([sys.executable,str(ROOT/'scripts/run_v13_pilot.py'),'--approved','--limit','12'],
                                  cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False)
            status=load(RUN/'status.json')
            if result.returncode==0 and status['state']=='completed':
                return finalize()
            if status.get('error_type')!='BudgetExceeded':
                write_json(STATE,{'state':'infrastructure_stop','episodes':len(status['completed']),
                                  'error_type':status.get('error_type')})
                return 1
        write_json(STATE,{'state':'deadline_reached','episodes':len(load(RUN/'status.json')['completed'])})
        return 2


if __name__=='__main__':raise SystemExit(main())
