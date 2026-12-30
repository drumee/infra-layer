#!/usr/bin/env python3
"""Formal unpublished archive + closed inventory derived from a committed source."""
import argparse,base64,hashlib,json,os,pathlib,subprocess,tarfile
os.umask(0o077)
p=argparse.ArgumentParser();p.add_argument('--previous-receipt',required=True);p.add_argument('--output',required=True);a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[2]
def run(*args):return subprocess.check_output(args,cwd=root)
if run('git','status','--porcelain').strip():raise ValueError('COMMITTED_CLEAN_SOURCE_REQUIRED')
revision=run('git','rev-parse','HEAD').decode().strip();old_bytes=pathlib.Path(a.previous_receipt).read_bytes();old=json.loads(old_bytes)
out=pathlib.Path(a.output).resolve();out.mkdir(parents=True,exist_ok=True,mode=0o700)
packed=json.loads(run('npm','pack','--ignore-scripts','--json','--cache',str(out/'npm-cache'),'--pack-destination',str(out)))[0];archive=out/packed['filename'];data=archive.read_bytes();files={}
with tarfile.open(archive) as t:
 for m in t.getmembers():
  if not m.isfile() or not m.name.startswith('package/') or '..' in pathlib.PurePosixPath(m.name).parts:raise ValueError('SDK_MEMBER_UNSAFE')
  name=m.name[len('package/'):]
  if name in files:raise ValueError('SDK_MEMBER_DUPLICATE')
  files[name]=hashlib.sha256(t.extractfile(m).read()).hexdigest()
if set(files)!=set(old['files']) or len(files)!=58:raise ValueError('CLOSED_SDK_INVENTORY_CHANGED')
allowed={'capabilities/mail-service/'+n for n in ['domains.js','index.js','index.d.ts','policy.js','schema.json','validation.js']}|{'package.json','CHANGELOG.md'}
changed={n:{'before':old['files'][n],'after':v} for n,v in files.items() if old['files'][n]!=v}
if set(changed)-allowed:raise ValueError('UNRELATED_SDK_MEMBER_CHANGE')
receipt={'acquisition':'local-unpublished-archive','revision':revision,'sha256':hashlib.sha256(data).hexdigest(),'integrity':'sha512-'+base64.b64encode(hashlib.sha512(data).digest()).decode(),'files':dict(sorted(files.items())),'delivery':{'contract':'drumee.mail-source-delivery/1','sdk_version':packed['version'],'previous_revision':old['revision'],'previous_archive_sha256':old['sha256'],'previous_receipt_sha256':hashlib.sha256(old_bytes).hexdigest(),'changed_members':changed,'published':False,'production_installed':False,'npm_version':run('npm','--version').decode().strip()}}
(out/'infra-source-lock.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'source':revision,'sdk_version':packed['version'],'archive':str(archive),'sha256':receipt['sha256'],'members':len(files),'changed_members':list(changed),'published':False}))
