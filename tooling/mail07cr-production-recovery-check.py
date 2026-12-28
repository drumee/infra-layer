#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Verify off-host encrypted identity recovery capsule without deploying it."""
import hashlib,io,json,os,pathlib,subprocess,tarfile
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/production-observer-20261228-01'
f=R/'inputs/migration-recovery.gpg';blob=f.read_bytes();assert hashlib.sha256(blob).hexdigest()=='b1ba29229dbca05d96e0cb464d81ea003de6a51221802ecb18e51922bbacba03'
plain=subprocess.run(['gpg','--homedir',str(pathlib.Path.home()/'backups/infra-layer/mail-production/gnupg'),'--batch','--decrypt',str(f)],capture_output=True,check=True,timeout=60).stdout
with tarfile.open(fileobj=io.BytesIO(plain)) as a:
 def read(n):return a.extractfile(n.lstrip('/')).read()
 base='/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01'
 plan=json.loads(read(base+'/production-plan.json'));op=plan['operation_id'];assert op=='1f936944-59bf-45c1-b54d-d1a54dd22c1a'
 grant=read(base+'/work/administrative-approval.json');assert hashlib.sha256(grant).hexdigest()=='eab86be698af3e25a960eda441f67d676136860f92d0d582810824d85d574f87'
 journal=json.loads(read('/var/lib/drumee-host-identity/operations/'+op+'/journal.json'));assert journal['phase']=='completed' and journal['plan_sha256']=='5bb798e1396432815b81cbd13126e4850a18422419b6bd6cc7817523a56f91b5'
 consumed=json.loads(read('/var/lib/drumee-host-identity/consumed/'+journal['approval_id']));assert consumed['operation_id']==op and consumed['status']=='consumed'
 assert read('/etc/hostname').strip()==b'oxymot-fr'
 assert hashlib.sha256(read(base+'/inputs/scoped-preimage.tar.gz')).hexdigest()=='ac58f7392e92452def3879c4e02417d5752537808100597ddc4ea24ac7d96c43'
 for x in journal['new'].values():assert hashlib.sha256(read(x['path'])).hexdigest()==x['sha256']
result={'ciphertext_sha256':hashlib.sha256(blob).hexdigest(),'bytes':len(blob),'offhost_decryption_verified':True,'exact_plan_grant_and_scoped_preimage':True,'journal_completed':True,'consumption_record_preserved':True,'all_successor_files_verified':True,'production_rollback_executed':False,'private_key_exported':False}
(R/'evidence/migration-recovery-offhost.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
