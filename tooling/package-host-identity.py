#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Deterministic, allowlisted one-shot host-identity capsule; no install side effects."""
import argparse,gzip,hashlib,io,json,pathlib,re,tarfile
FILES={'engine.py','cli.py','mail_professional_v1.py','legacy-preflight.js'}
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def build(source,revision,out):
 if not re.fullmatch('[a-f0-9]{40}',revision):raise ValueError('FULL_GIT_REVISION_REQUIRED')
 root=pathlib.Path(source).resolve();runtime=root/'capabilities/host-identity'
 if {p.name for p in runtime.iterdir()}!=FILES:raise ValueError('RUNTIME_INVENTORY_MISMATCH')
 inputs={**{'runtime/'+n:runtime/n for n in FILES},'LICENSE':root/'LICENSE','docs/mail-07c-r/proposals/backup-native-error.diff':root/'docs/mail-07c-r/proposals/backup-native-error.diff','backup-patch/mail07cr-patch-backup.py':root/'tooling/mail07cr-patch-backup.py'}
 for p in inputs.values():
  if p.is_symlink() or not p.is_file() or p.stat().st_nlink!=1:raise ValueError('PACKAGE_SOURCE_UNSAFE')
 payload={n:p.read_bytes() for n,p in inputs.items()};capsule=sha(canonical({n:sha(payload['runtime/'+n]) for n in sorted(FILES)}))
 manifest={'contract':'drumee.host-identity-package/1','source_revision':revision,'legacy_sdk_revision':'f2d6f5dc2536f8a9c5079a64f4322d948443adf3','legacy_distribution_revision':'b59220b9bac5e2f0ea6e465c05b64c7446087f59','license':'AGPL-3.0-only','capsule_sha256':capsule,'files':{n:sha(b) for n,b in sorted(payload.items())}}
 payload['MANIFEST.json']=json.dumps(manifest,sort_keys=True,indent=2).encode()+b'\n';buffer=io.BytesIO()
 with tarfile.open(fileobj=buffer,mode='w',format=tarfile.USTAR_FORMAT) as tar:
  for n,b in sorted(payload.items()):
   info=tarfile.TarInfo('host-identity-1/'+n);info.size=len(b);info.mode=0o644;info.uid=info.gid=info.mtime=0;tar.addfile(info,io.BytesIO(b))
 result=io.BytesIO()
 with gzip.GzipFile(fileobj=result,mode='wb',mtime=0,filename='') as stream:stream.write(buffer.getvalue())
 path=pathlib.Path(out)
 with path.open('xb') as f:f.write(result.getvalue())
 path.chmod(0o600);return {'archive_sha256':sha(result.getvalue()),'capsule_sha256':capsule,'source_revision':revision,'files':manifest['files']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--revision',required=True);p.add_argument('--output',required=True);a=p.parse_args();print(json.dumps(build(a.source,a.revision,a.output),sort_keys=True,indent=2))
