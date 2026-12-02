"""Create derived report and safe archive after the approved background run completes."""
from datetime import datetime,timezone,timedelta
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/'results/gigachat-ultra-v13-pilot-20261202'
OUT=ROOT/'results/baseline-v1.3-preparation/finalizer.json'
DEADLINE=datetime(2026,12,3,23,10,tzinfo=timezone(timedelta(hours=3))).timestamp()


def write(value):
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def main():
    while time.time()<DEADLINE:
        status=json.loads((RUN/'status.json').read_text(encoding='utf-8'))
        if status['state']=='completed':
            for script in ('summarize_v13.py','package_v13_audit.py'):
                result=subprocess.run([sys.executable,str(ROOT/'scripts'/script)],cwd=ROOT,
                                      stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                if result.returncode:
                    write({'state':'artifact_error','script':script})
                    return 1
            write({'state':'completed','episodes':12})
            return 0
        if status['state']=='stopped' and status.get('error_type')!='BudgetExceeded':
            write({'state':'infrastructure_stop','error_type':status.get('error_type')})
            return 1
        write({'state':'waiting','episodes':len(status['completed'])})
        time.sleep(60)
    write({'state':'deadline_reached'})
    return 2


if __name__=='__main__':raise SystemExit(main())
