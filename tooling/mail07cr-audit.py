#!/usr/bin/env python3
"""Read-only service diagnosis; writes evidence only into its pinned artifact run."""
import datetime,hashlib,json,os,pathlib,re,sqlite3,subprocess,sys
os.umask(0o077)
r=pathlib.Path('/root/artifacts/infra-layer/MAIL-07C-R/diagnosis-20261228');assert r.is_dir()
def command(name,args):
 p=subprocess.run(args,capture_output=True,timeout=60)
 (r/(name+'.stdout')).write_bytes(p.stdout);(r/(name+'.stderr')).write_bytes(p.stderr)
 return p
units=['infra-mail-pilot-backup.service','infra-mail-pilot-backup.timer','infra-mail-pilot-monitor.service','infra-mail-pilot-monitor.timer','infra-mail-pilot.service','infra-mail-pilot-firewall.service','infra-mail-production-backup-alert.service']
command('units-show',['systemctl','show',*units]);command('units-cat',['systemctl','cat',*units]);command('dependency-dot',['systemd-analyze','dot','infra-mail-pilot*','infra-mail-production-backup-alert.service'])
command('journal-backup',['journalctl','-u',units[0],'--since','2026-12-08','--no-pager','-o','json','--output-fields=MESSAGE,__REALTIME_TIMESTAMP,_SYSTEMD_UNIT'])
command('journal-monitor',['journalctl','-u',units[2],'--since','2026-12-08','--no-pager','-o','json','--output-fields=MESSAGE,__REALTIME_TIMESTAMP,_SYSTEMD_UNIT'])
for n in ['backup','monitor']:
 p=pathlib.Path('/usr/local/sbin/infra-mail-pilot-'+n);(r/(n+'.py')).write_bytes(p.read_bytes())
root=pathlib.Path('/srv/infra-mail-pilot/service');op=root/'durable/operator-state'
summary={'observedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'root':str(r),'operatorJournals':[],'mailboxBackupMetadata':[],'exportReceipts':[]}
def codes(j):
 found=[]
 def walk(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if k in ['code','error_code'] and isinstance(v,str) and re.fullmatch('[A-Z][A-Z_0-9]+',v):found.append(v)
    elif isinstance(v,(dict,list)):walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
 walk(j);return sorted(set(found))
for p in op.glob('*.json'):
 try:j=json.loads(p.read_bytes())
 except (ValueError,OSError):continue
 if 'request' in p.name:summary['operatorJournals'].append({'file':p.name,'mtime':datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat(),'fields':list(j),'codes':codes(j),'phase':j.get('phase')})
for p in pathlib.Path('/srv/infra-mail-pilot-backups/selective-infra-mail-pilot/metadata').glob('*.json'):
 j=json.loads(p.read_bytes());summary['mailboxBackupMetadata'].append({'file':p.name,'mtime':datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat(),'phase':j.get('phase'),'codes':codes(j),'fields':list(j)})
exp=pathlib.Path('/srv/infra-mail-pilot-backups/production-exports')
for p in sorted(exp.glob('*.json')):
 try:j=json.loads(p.read_bytes())
 except ValueError:continue
 summary['exportReceipts'].append({k:j.get(k) for k in ['file','at','bytes','mailboxes','sha256']})
summary['failedExportDirectories']=len([p for p in exp.iterdir() if p.is_dir() and not (p/'manifest.json').exists()])
db=sqlite3.connect('file:'+str(op/'admin/registry.sqlite3')+'?mode=ro',uri=True);db.execute('pragma query_only=ON')
summary['sqliteSchema']={n:[x[1] for x in db.execute('pragma table_info('+n+')')] for n, in db.execute("select name from sqlite_master where type='table'")}
rows=[]
for row in db.execute('select id,phase,result from operations'):
 j=json.loads(row[2]) if row[2] else {};rows.append({'id':row[0],'phase':row[1],'codes':codes(j)})
summary['adminOperations']=rows;db.close()
for label,unit in [('backup','infra-mail-pilot-backup.service'),('monitor','infra-mail-pilot-monitor.service')]:
 out=[]
 for line in (r/('journal-'+label+'.stdout')).read_text().splitlines():
  j=json.loads(line);msg=j.get('MESSAGE','');ts=j.get('__REALTIME_TIMESTAMP')
  if label=='backup' and ('RuntimeError:' in msg or 'Traceback' in msg or 'Starting ' in msg or 'Finished ' in msg):out.append({'us':ts,'message':msg})
  elif label=='monitor' and msg.startswith('{'):
   try:v=json.loads(msg);out.append({k:v.get(k) for k in ['at','critical','warnings','pilot_only_stop']})
   except ValueError:pass
 summary[label+'Chronology']=out
(r/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({'artifactRoot':str(r),'operatorJournalCount':len(summary['operatorJournals']),'snapshotCount':len(summary['mailboxBackupMetadata']),'exportReceiptCount':len(summary['exportReceipts']),'lastSnapshots':sorted(summary['mailboxBackupMetadata'],key=lambda x:x['mtime'])[-3:],'lastExport':summary['exportReceipts'][-2:],'sqliteTables':summary['sqliteSchema']},indent=2))
