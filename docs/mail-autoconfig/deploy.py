#!/usr/bin/python3
"""Install the bounded static publication; preserve the active site and rollback on failure."""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
import pathlib
import subprocess
import uuid
import xml.etree.ElementTree as ET

p=argparse.ArgumentParser();p.add_argument('--run-dir',required=True);a=p.parse_args()
run=pathlib.Path(a.run_dir).resolve(strict=True);owner=run.stat()
assert os.geteuid()==0 and owner.st_mode & 0o077 == 0
os.umask(0o077)
lock=open('/run/lock/infra-mail-autoconfig.lock','a');fcntl.flock(lock,fcntl.LOCK_EX)
def record(name,data):
 path=run/name
 with path.open('xb') as f:f.write(data)
 os.chown(path,owner.st_uid,owner.st_gid)
def command(args):
 q=subprocess.run(args,capture_output=True,timeout=60)
 if q.returncode:raise RuntimeError('command failed: '+args[0]+': '+q.stderr.decode(errors='replace'))
 return q.stdout+q.stderr

def atomic(path,data,mode,uid,gid):
 tmp=path.with_name(path.name+'.autoconfig-'+uuid.uuid4().hex)
 fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,mode)
 try:
  with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
  os.chown(tmp,uid,gid);os.chmod(tmp,mode);os.replace(tmp,path)
 finally:
  if tmp.exists():tmp.unlink()

xml=(run/'config-v1.1.xml').read_bytes();doc=ET.fromstring(xml)
assert doc.tag=='clientConfig' and doc.attrib=={'version':'1.1'}
provider=doc.find('emailProvider');assert provider.findtext('domain')=='oxymot.fr'
for tag,kind,port in [('incomingServer','imap','993'),('outgoingServer','smtp','465')]:
 server=provider.find(tag);assert server.attrib=={'type':kind}
 assert {x:server.findtext(x) for x in ['hostname','port','socketType','authentication','username']}=={'hostname':'mail.oxymot.fr','port':port,'socketType':'SSL','authentication':'password-cleartext','username':'%EMAILADDRESS%'}
site=pathlib.Path('/etc/nginx/sites-enabled/oxymot').resolve(strict=True)
assert site.is_file();original=site.read_bytes();meta=site.stat()
assert original.count(b'    listen 80;\n')==1 and original.count(b'    listen 443 ssl;\n')==1
assert b'infra-mail-autoconfig-' not in original
changed=original.replace(b'    listen 80;\n',b'    listen 80;\n    include /etc/nginx/snippets/infra-mail-autoconfig-http.conf;\n').replace(b'    listen 443 ssl;\n',b'    listen 443 ssl;\n    include /etc/nginx/snippets/infra-mail-autoconfig-https.conf;\n')
public=pathlib.Path('/var/lib/infra-mail-autoconfig')
files={public/'config-v1.1.xml':xml,pathlib.Path('/etc/nginx/snippets/infra-mail-autoconfig-http.conf'):(run/'nginx-http.conf').read_bytes(),pathlib.Path('/etc/nginx/snippets/infra-mail-autoconfig-https.conf'):(run/'nginx-https.conf').read_bytes()}
assert not public.exists() and all(not x.exists() and not x.is_symlink() for x in files)
record('nginx-before-test.log',command(['nginx','-t']))
record('nginx-site-before.conf',original)
record('nginx-site-before-metadata.json',json.dumps({'path':str(site),'mode':meta.st_mode&0o777,'uid':meta.st_uid,'gid':meta.st_gid,'sha256':hashlib.sha256(original).hexdigest()},indent=2).encode())
created=[];modified=False
try:
 public.mkdir(mode=0o755)
 public.chmod(0o755)
 for path,data in files.items():
  atomic(path,data,0o644,0,0);created.append(path)
 assert site.read_bytes()==original,'concurrent site change; refuse overwrite'
 atomic(site,changed,meta.st_mode&0o777,meta.st_uid,meta.st_gid);modified=True
 record('nginx-after-test.log',command(['nginx','-t']))
 command(['systemctl','reload','nginx'])
 result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'published':True,'xml_sha256':hashlib.sha256(xml).hexdigest(),'site_file':str(site),'site_before_sha256':hashlib.sha256(original).hexdigest(),'site_after_sha256':hashlib.sha256(changed).hexdigest(),'created_files':[str(x) for x in files],'mail_services_restarted':False,'dns_changed':False,'website_release_root_changed':False}
 record('deployment.json',json.dumps(result,indent=2).encode()+b'\n');print(json.dumps(result))
except BaseException:
 if modified:
  assert site.read_bytes()==changed,'concurrent site change; manual rollback required'
  atomic(site,original,meta.st_mode&0o777,meta.st_uid,meta.st_gid)
  command(['nginx','-t']);command(['systemctl','reload','nginx'])
 for path in created:
  assert path.read_bytes()==files[path],'concurrent owned-file change; manual rollback required'
  path.unlink()
 if public.exists():public.rmdir()
 record('rollback.json',json.dumps({'restored_original_site':True,'mail_data_untouched':True}).encode());raise
