#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Build twice from the exact code commit and compare with the exercised VM."""
import argparse,hashlib,json,os,pathlib,subprocess,tarfile
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert r==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01'
p=argparse.ArgumentParser();p.add_argument('--revision',required=True);p.add_argument('--source-archive',required=True);a=p.parse_args();revision=a.revision;short=revision[:12]
source=r/'work'/('package-source-'+short);source.mkdir(mode=0o700,exist_ok=False)
with tarfile.open(pathlib.Path(a.source_archive)) as t:t.extractall(source,filter='data')
receipts=[]
for suffix in ['a','b']:
 dest=r/'evidence'/('host-identity-'+short+'-'+suffix+'.tar.gz');z=subprocess.check_output(['python3','-I','-B',str(source/'tooling/package-host-identity.py'),'--source',str(source),'--revision',revision,'--output',str(dest)]);receipts.append(json.loads(z))
assert receipts[0]==receipts[1]
code="import sys;sys.dont_write_bytecode=True;sys.path.insert(0,'/opt/mail07cr-src/capabilities/host-identity');import engine;print(engine.capsule_hash())"
import shlex
actual=subprocess.check_output(['docker','exec','-u','0','mail07cr-identity-vm','ssh','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-p','2222','lab@127.0.0.1','sudo python3 -B -c '+shlex.quote(code)]).decode().strip()
assert actual==receipts[0]['capsule_sha256']
# Exercise the exact packaged patch producer with the historical source, rather
# than assuming repository-relative resource paths work after packaging.
verify=r/'work'/('package-verification-'+short);verify.mkdir(mode=0o700)
with tarfile.open(r/'evidence'/('host-identity-'+short+'-a.tar.gz')) as t:t.extractall(verify,filter='data')
patched=verify/'backup.patched.py';z=subprocess.check_output(['python3','-I','-B',str(verify/'host-identity-1/backup-patch/mail07cr-patch-backup.py'),str(r/'inputs/backup.original.py'),str(patched)])
assert hashlib.sha256(patched.read_bytes()).hexdigest()=='0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec'
(r/'evidence/package-qualification.json').write_text(json.dumps({**receipts[0],'deterministic':True,'vm_runtime_matches_archive':True,'packaged_patch_producer_verified':True,'artifact':'host-identity-'+short+'-a.tar.gz'},indent=2));print(json.dumps({'deterministic':True,'vm_runtime_matches_archive':True,'packaged_patch_producer_verified':True,'archive_sha256':receipts[0]['archive_sha256'],'capsule_sha256':actual}))
