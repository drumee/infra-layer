#!/usr/bin/env python3
"""Distinct native daily cap, independent-account delivery and supervision witness."""
import importlib.util,pathlib,sys
s=importlib.util.spec_from_file_location('common',pathlib.Path(__file__).with_name('lab-common.py'));m=importlib.util.module_from_spec(s);sys.modules['common']=m;s.loader.exec_module(m)
from common import *
report={'checks':[]}
def check(n,v):
 report['checks'].append({'name':n,'pass':bool(v)});save('daily.json',report);print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
passwords=json.loads((PRIVATE/'passwords.json').read_text());password=uuid.uuid4().hex+'-MAIL08-daily';passwords['quota-day']=password;(PRIVATE/'passwords.json').write_text(json.dumps(passwords))
cli('account','create','quota-day',opts=['--sender-only','--envelope-from','contact@somanos.com','--header-from','contact@somanos.com','--per-minute','10','--per-day','2','--max-recipients','5'],password=password,mutate=True);cli('account','enable','quota-day',mutate=True)
results=[probe(dict(action='send',user='quota-day',sender='contact@somanos.com',tag='daily-'+str(n))) for n in range(3)]
check('actual-daily-cap-distinct-from-minute-cap',[r['ok'] for r in results]==[True,True,False])
check('other-account-still-delivers-after-daily-exhaustion',probe(dict(action='send',user='ghost-somanos',sender='contact@somanos.com',tag='independent-daily'))['ok'])
database=B/'service/durable/operator-state/admin/registry.sqlite3';contents=database.read_bytes()
check('plaintext-credentials-not-recorded-in-administrative-database',all(value.encode() not in contents for value in passwords.values()))
observed=json.loads(run(['node',P/'profiles/mail/lifecycle.cjs','doctor','--config',C]).stdout);report['supervision']=observed
check('supervision-sees-authority-without-pending-operation',observed.get('administration',{}).get('available') and not observed['administration'].get('pending_operation'))
report['status']='PASS_DAILY_QUOTA_AND_SUPERVISION';save('daily.json',report)
