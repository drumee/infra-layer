#!/usr/bin/python3
"""Fetch ciphertext with pinned SSH identity; keep prior backups on any failure."""
import datetime,fcntl,hashlib,json,os,pathlib,re,subprocess,sys
os.umask(0o077)
root=pathlib.Path.home()/'backups/infra-layer/mail-production'
root.mkdir(mode=0o700,parents=True,exist_ok=True)
lock=open(root/'pull.lock','a');fcntl.flock(lock,fcntl.LOCK_EX)
p=subprocess.Popen(['ssh','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=15','-o','ServerAliveInterval=15','-o','ServerAliveCountMax=2','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile='+str(pathlib.Path.home()/'.ssh/mail07c_known_hosts'),'-i',str(pathlib.Path.home()/'.ssh/mail07c_backup'),'debian@oxymot.fr'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
try:
 line=p.stdout.readline(8192);v=json.loads(line)
 assert v['contract']=='drumee.mail-production-export/1' and re.fullmatch(r'[0-9]{8}T[0-9]{6}Z-[a-f0-9]{32}\.gpg',v['file'])
 assert re.fullmatch(r'[a-f0-9]{64}',v['sha256']) and 0<v['bytes']<100*1024**3
 final=root/v['file'];tmp=root/(v['file']+'.partial');h=hashlib.sha256();size=0
 with tmp.open('wb') as out:
  for b in iter(lambda:p.stdout.read(1048576),b''):out.write(b);h.update(b);size+=len(b)
  out.flush();os.fsync(out.fileno())
 assert p.wait(timeout=30)==0 and size==v['bytes'] and h.hexdigest()==v['sha256'],'SSH/integrity failure'
 if final.exists():assert hashlib.sha256(final.read_bytes()).hexdigest()==v['sha256']
 os.replace(tmp,final)
 age=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(v['at'])).total_seconds()
 assert -300 <= age <= 93600,'source backup older than26h or clock invalid'
 v['copied_at']=datetime.datetime.now(datetime.timezone.utc).isoformat();v['integrity_verified']=True
 (root/(v['file']+'.json')).write_text(json.dumps(v,indent=2)+'\n')
 status=root/'last-success.json.partial';status.write_text(json.dumps(v));os.replace(status,root/'last-success.json')
 print(json.dumps(v))
except BaseException:
 p.kill();p.wait();(root/'last-failure.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'error':'off-host pull failed; prior snapshots retained'}));raise
