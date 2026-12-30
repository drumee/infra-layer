#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only ciphertext/inner-manifest verification; no mail service operation."""
import datetime,hashlib,io,json,os,pathlib,re,subprocess,tarfile
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/timer-verification-20261230-01'
B=pathlib.Path.home()/'backups/infra-layer/mail-production'
x=json.loads((B/'last-success.json').read_text());assert x['contract']=='drumee.mail-production-export/1' and re.fullmatch(r'[0-9]{8}T[0-9]{6}Z-[a-f0-9]{32}\.gpg',x['file'])
assert x['file']=='20261230T011515Z-58329107cf204acfa3ef627d99a0a353.gpg' and x['sha256']=='6431cce74ed7ac19189309005540354ee90abb0b1f916076aa6ad27bab888649'
p=B/x['file'];assert not p.is_symlink() and p.stat().st_size==x['bytes'];sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(p.read_bytes())==x['sha256']
decoded=subprocess.run(['gpg','--homedir',str(B/'gnupg'),'--batch','--decrypt',str(p)],capture_output=True,timeout=120)
assert decoded.returncode==0,'CUSTODIAN_DECRYPTION_FAILED'
with tarfile.open(fileobj=io.BytesIO(decoded.stdout)) as t:
 members=t.getmembers();assert all(m.isfile() and pathlib.PurePosixPath(m.name).name==m.name for m in members)
 payload={m.name:t.extractfile(m).read() for m in members}
manifest=json.loads(payload.pop('manifest.json'));assert set(payload)==set(manifest['files']) and all(sha(b)==manifest['files'][n] for n,b in payload.items())
files=messages=0;snapshots=manifest['mailbox_snapshots'];assert len(snapshots)==x['mailboxes']
for ident in snapshots:
 assert re.fullmatch('[a-f0-9-]{36}',ident)
 with tarfile.open(fileobj=io.BytesIO(payload[ident+'.tar.gz'])) as t:
  meta=json.loads(t.extractfile('metadata/'+ident+'.json').read());assert meta['phase']=='complete' and meta['id']==ident
  for n,v in meta['files'].items():
   path=pathlib.PurePosixPath(n);assert not path.is_absolute() and '..' not in path.parts
   b=t.extractfile('data/'+ident+'/'+n).read();assert sha(b)==v['sha256'] and len(b)==v['bytes'];files+=1
   if '/cur/' in '/'+n or '/new/' in '/'+n:messages+=1
result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'receipt':x,'ciphertext_integrity':True,'custodian_decryption':True,'outer_manifest_integrity':True,'inner_file_integrity':True,'complete_snapshots':len(snapshots),'files_verified':files,'messages_verified_without_disclosure':messages,'private_key_exported':False,'plaintext_written_to_disk':False,'restore_executed':False,'services_started_manually':False}
(R/'evidence/export-integrity.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
