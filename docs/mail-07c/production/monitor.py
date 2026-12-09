#!/usr/bin/python3
import pathlib,subprocess,json,time,shutil,datetime,os
os.umask(0o077)
def call(args,timeout=20):return subprocess.run(args,capture_output=True,text=True,timeout=timeout)
if call(['systemctl','is-active','--quiet','infra-mail-pilot.service']).returncode:raise SystemExit(0)
state=pathlib.Path('/run/infra-mail-pilot-monitor');state.mkdir(mode=0o700,exist_ok=True)
p=state/'state.json';v=json.loads(p.read_text()) if p.exists() else {'low_memory_samples':0}
m=dict(x.split(':',1) for x in pathlib.Path('/proc/meminfo').read_text().splitlines());available=int(m['MemAvailable'].split()[0])*1024
v['low_memory_samples']=v['low_memory_samples']+1 if available<536870912 else 0;p.write_text(json.dumps(v));p.chmod(0o600)
critical=[];warnings=[]
if v['low_memory_samples']>=3:critical.append('SUSTAINED_LOW_MEMORY')
if shutil.disk_usage('/srv/infra-mail-pilot').free<8589934592:critical.append('LOW_DISK')
if os.statvfs('/srv/infra-mail-pilot').f_favail<10000:critical.append('LOW_INODES')
f=call(['nft','-j','list','table','inet','infra_mail_pilot']);g=call(['nft','-j','list','chain','inet','oxymot_guard','input'])
if f.returncode or 'MAIL-07B owned pilot rules' not in f.stdout or g.returncode or 'MAIL-07B:infra-mail-pilot:public-v4' not in g.stdout:critical.append('FIREWALL_FENCE_MISSING')
roles=['postfix','dovecot','opendkim','policy','rspamd','filter-cache']
x=call(['docker','inspect','--format','{{json .State}}',*['infra-mail-pilot-'+x+'-1' for x in roles]])
if x.returncode:critical.append('CONTAINER_MISSING')
else:
 for line in x.stdout.splitlines():
  q=json.loads(line)
  age=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(q['StartedAt'].replace('Z','+00:00'))).total_seconds()
  if not q.get('Running') or q.get('OOMKilled') or q.get('Paused'):critical.append('CONTAINER_NOT_RUNNING')
  elif q.get('Health',{}).get('Status','healthy')!='healthy' and age>=120:critical.append('CONTAINER_UNHEALTHY_AFTER_STARTUP_GRACE')
cfg=json.loads(pathlib.Path('/srv/infra-mail-pilot/config.json').read_text());cert=next(x['file'] for x in cfg['secret_sources'] if x['ref']=='secret:mail-tls/certificate')
if call(['openssl','x509','-in',cert,'-checkend','2592000','-noout']).returncode:warnings.append('TLS_RENEWAL_REQUIRED')
meta=pathlib.Path('/srv/infra-mail-pilot-backups/selective-infra-mail-pilot/metadata')
dates=[p.stat().st_mtime for p in meta.glob('*.json') if json.loads(p.read_text()).get('phase')=='complete']
if not dates or time.time()-max(dates)>93600:warnings.append('BACKUP_OLDER_THAN26H')
latest=pathlib.Path('/srv/infra-mail-pilot-backups/production-exports/latest.json')
try:
 export=json.loads(latest.read_text());age=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(export['at'])).total_seconds()
 if age>93600:warnings.append('SEALED_PRODUCTION_EXPORT_OLDER_THAN26H')
except (OSError,ValueError,KeyError):warnings.append('SEALED_PRODUCTION_EXPORT_MISSING')
private=pathlib.Path('/etc/infra-mail-pilot/private-oxymot.json')
if private.exists() and 'MAIL-07C:infra-mail-pilot:oxymot-private' not in g.stdout:
 warnings.append('PRIVATE_APPLICATION_FENCE_MISSING');call(['systemctl','stop','infra-mail-oxymot-private.socket','infra-mail-oxymot-private.service'])
if private.exists():
 holder=call(['docker','inspect','--format','{{.State.Running}}','infra-mail-private-client'])
 if holder.returncode or holder.stdout.strip()!='true':
  warnings.append('PRIVATE_CLIENT_NETWORK_IDENTITY_MISSING');call(['systemctl','stop','infra-mail-oxymot-private.socket','infra-mail-oxymot-private.service'])
if critical:
 if f.returncode==0:call(['nft','insert','rule','inet','infra_mail_pilot','forward','iifname','ens3','ip','daddr','10.77.7.0/24','drop'])
 call(['systemctl','stop','infra-mail-pilot.service'],120)
 call(['systemctl','stop','infra-mail-pilot-firewall.service'],60)
print(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'critical':critical,'warnings':warnings,'available_ram_bytes':available,'pilot_only_stop':bool(critical)}))
raise SystemExit(1 if critical or warnings else 0)
