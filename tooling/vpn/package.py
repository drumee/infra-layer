#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Deterministic public deployment bundle from an exact Git commit."""
import argparse,gzip,hashlib,io,json,os,pathlib,subprocess,tarfile
os.umask(0o077)
p=argparse.ArgumentParser();p.add_argument('--commit',required=True);p.add_argument('--output',required=True);a=p.parse_args()
commit=subprocess.check_output(['git','rev-parse',a.commit+'^{commit}']).decode().strip();paths=subprocess.check_output(['git','ls-tree','-r','--name-only',commit,'deployment/vpn']).decode().splitlines();assert len(paths)==9 and all('__pycache__' not in n for n in paths)
files={n:subprocess.check_output(['git','show',commit+':'+n]) for n in paths};manifest={'contract':'infra-vpn.candidate/1','source_commit':commit,'production_authorized':False,'files':{n:{'sha256':hashlib.sha256(b).hexdigest(),'mode':0o755 if n.endswith('/vpn.py') else 0o644} for n,b in sorted(files.items())}}
mb=json.dumps(manifest,sort_keys=True,indent=2).encode()+b'\n';files['manifest.json']=mb;buf=io.BytesIO()
with gzip.GzipFile(fileobj=buf,mode='wb',mtime=0,filename='') as gz:
 with tarfile.open(fileobj=gz,mode='w',format=tarfile.USTAR_FORMAT) as tar:
  for n,b in sorted(files.items()):
   m=tarfile.TarInfo(n);m.size=len(b);m.mtime=0;m.uid=m.gid=0;m.uname=m.gname='root';m.mode=manifest['files'].get(n,{'mode':0o644})['mode'];tar.addfile(m,io.BytesIO(b))
blob=buf.getvalue();out=pathlib.Path(a.output)
with out.open('xb') as f:f.write(blob)
receipt={'source_commit':commit,'archive_sha256':hashlib.sha256(blob).hexdigest(),'manifest_sha256':hashlib.sha256(mb).hexdigest(),'bytes':len(blob),'runtime_sha256':manifest['files']['deployment/vpn/vpn.py']['sha256'],'deployment_files':len(paths),'contains_secrets':False}
out.with_suffix(out.suffix+'.receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
