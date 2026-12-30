#!/usr/bin/env python3
"""Deterministic source-only prototype handoff. This is not an installation tool."""
import argparse,gzip,hashlib,io,json,os,pathlib,subprocess,tarfile
os.umask(0o077)
p=argparse.ArgumentParser();p.add_argument('--revision',default='HEAD');p.add_argument('--output',required=True);a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[2]
def git(*args):return subprocess.check_output(['git',*args],cwd=root)
commit=git('rev-parse','--verify',a.revision+'^{commit}').decode().strip()
paths=['deployment/blog01ir','deployment/vpn','capabilities','internal','lib','adapters','lifecycle','package.json','package-lock.json','LICENSE','PROVENANCE.md','docs/ka-blog-01ir','docs/mail-01','test/mail-service','test/unit/mail-sender-only.test.js','test/unit/mail-submission-quota.test.js','test/unit/mail-provider-administration-boundary.test.js','tooling/blog01ir','tooling/artifacts.py','tooling/artifacts-cleanup']
raw=git('archive','--format=tar','--prefix=infra-blog01ir-prototype/',commit,*paths)
files={}
with tarfile.open(fileobj=io.BytesIO(raw)) as t:
 for m in t.getmembers():
  if m.isdir():continue
  if not m.isfile() or not m.name.startswith('infra-blog01ir-prototype/') or '..' in pathlib.PurePosixPath(m.name).parts:raise ValueError('SOURCE_ARCHIVE_UNSAFE')
  files[m.name]={'sha256':hashlib.sha256(t.extractfile(m).read()).hexdigest(),'bytes':m.size,'mode':oct(m.mode)}
data=gzip.compress(raw,mtime=0);out=pathlib.Path(a.output);out.mkdir(parents=True,exist_ok=True,mode=0o700)
archive=out/('blog01ir-prototype-'+commit[:12]+'.tar.gz');archive.write_bytes(data)
manifest={'contract':'ka-blog-01ir.development-handoff/1','sourceCommit':commit,'branch':'feat/ka-blog-01ir','integratedCandidateQualified':False,'productionDeployable':False,'verdict':'KA_BLOG_01IR_BLOCKED','blocker':'frozen MAIL SDK acquisition and producer administrative projection need integrated qualification','archive':{'file':archive.name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)},'files':files}
(out/'delivery.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({k:v for k,v in manifest.items() if k!='files'}))
