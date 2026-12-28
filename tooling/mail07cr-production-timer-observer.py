#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""One read-only observation of unchanged production timers; never starts jobs."""
import datetime,hashlib,json,os,pathlib,subprocess,sys,uuid
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);host=os.uname().nodename
assert (host=='oxymot-fr' and str(R)=='/root/artifacts/infra-layer/MAIL-07C-R/production-execution-20261228-01') or (host=='testbox' and R==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/production-observer-20261228-01')
attempt=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex;out=R/'evidence'/('timer-observation-'+attempt+'.json')
def call(a):return subprocess.check_output(a,timeout=60)
def unit(n):
 p=call(['systemctl','show',n,'--property=Result,ExecMainStatus,ExecMainStartTimestamp,ExecMainExitTimestamp,LastTriggerUSec,ActiveState,OnFailure,UnitFileState']).decode();v=dict(x.split('=',1) for x in p.splitlines() if '=' in x)
 path='/org/freedesktop/systemd1/unit/'+n.replace('-','_2d').replace('.','_2e');interface='Timer' if n.endswith('.timer') else 'Service'
 fields=['LastTriggerUSec','LastTriggerUSecMonotonic'] if interface=='Timer' else ['ExecMainStartTimestamp','ExecMainStartTimestampMonotonic']
 for k in fields:
  raw=call(['busctl','get-property','org.freedesktop.systemd1',path,'org.freedesktop.systemd1.'+interface,k]).decode().split();assert len(raw)==2 and raw[0]=='t';v[k+'_raw']=int(raw[1])
 return v
names=['infra-mail-pilot-backup','infra-mail-pilot-monitor'] if host=='oxymot-fr' else ['infra-mail-production-pull'];result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'host':host,'read_only':True,'jobs':{}}
for n in names:
 t=unit(n+'.timer');s=unit(n+'.service');trigger=t['LastTriggerUSec_raw'];start=s['ExecMainStartTimestamp_raw'];passed=trigger>1798467094000000 and start>=trigger and s['ExecMainStartTimestampMonotonic_raw']>=t['LastTriggerUSecMonotonic_raw'] and s.get('Result')=='success' and s.get('ExecMainStatus')=='0' and s.get('ActiveState')!='activating' and t.get('ActiveState')=='active'
 result['jobs'][n]={'scheduled_success_after_migration':passed,'timer':t,'service':s}
 journal=call((['sudo','-n'] if os.getuid()!=0 else [])+['journalctl','-u',n+'.service','--since','2026-12-28 14:10:00 UTC','--no-pager','-o','json']);(R/'evidence'/('timer-journal-'+n+'-'+attempt+'.jsonl')).write_bytes(journal)
if host=='testbox':
 B=pathlib.Path.home()/'backups/infra-layer/mail-production';receipt=json.loads((B/'last-success.json').read_text());f=B/receipt['file'];assert f.parent==B and f.name==receipt['file'];result['offhost_receipt']=receipt;h=hashlib.sha256()
 with f.open('rb') as stream:
  for b in iter(lambda:stream.read(1048576),b''):h.update(b)
 result['offhost_integrity']=h.hexdigest()==receipt['sha256'] and f.stat().st_size==receipt['bytes'];assert result['offhost_integrity']
result['all_scheduled_success']=all(v['scheduled_success_after_migration'] for v in result['jobs'].values());out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));raise SystemExit(0 if result['all_scheduled_success'] else 2)
