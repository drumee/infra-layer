#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Seal R5A review material, verify unchanged live state; no authority or migration."""
import datetime,hashlib,json,os,pathlib,stat,subprocess,sys,tarfile
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path('/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01');assert os.getuid()==0
recep=json.loads((R/'evidence/reception.json').read_text());release=pathlib.Path(recep['release']);sys.dont_write_bytecode=True;sys.path.insert(0,str(release/'runtime'));import engine as E
p=json.loads((R/'production-plan.json').read_bytes());m=E.Migration(p);m._check_stable();m._verify_original();assert E.digest(E.canonical(p))==recep['plan_canonical_sha256'];assert not list(pathlib.Path(recep['state']).iterdir());assert not pathlib.Path(recep['proposed_files']['successor']['path']).exists()
baseline=json.loads((R/'evidence/preflight.json').read_text());ids=subprocess.check_output(['docker','ps','-aq']).decode().split();current=json.loads(subprocess.check_output(['docker','inspect',*ids]));current={c['Id']:c for c in current};old=json.loads((R/'evidence/container-baseline.json').read_text());neighbors=[]
for before in old:
 c=current.get(before['id']);same=c is not None and c['Image']==before['image'] and c['State']['StartedAt']==before['started_at'] and c['State']['Running']==before['running'];neighbors.append({'id':before['id'],'unchanged':same})
assert all(c['unchanged'] for c in neighbors)
assert E.digest(pathlib.Path('/usr/local/sbin/infra-mail-pilot-backup').read_bytes())==recep['backup_patch_input_sha256'];assert E.digest(pathlib.Path('/usr/local/sbin/infra-mail-pilot-monitor').read_bytes())==baseline['wrapper_sha256']['monitor']
for x in baseline['secret_source_fingerprints']:assert E.digest(pathlib.Path(x['file']).read_bytes())==x['sha256']
meta=json.loads((R/'evidence/scoped-preimage.json').read_text());archive=R/'inputs/scoped-preimage.tar.gz';assert E.digest(archive.read_bytes())==recep['scoped_preimage_sha256']
with tarfile.open(archive) as tar:
 for f,expected in meta['files'].items():
  member=tar.getmember(f.lstrip('/'));assert member.isfile() and E.digest(tar.extractfile(member).read())==expected['sha256'];assert (member.uid,member.gid,member.mode)==(expected['uid'],expected['gid'],expected['mode'])
backups=pathlib.Path('/srv/infra-mail-pilot-backups/production-exports');inventory={f.name:{'sha256':hashlib.file_digest(f.open('rb'),'sha256').hexdigest(),'bytes':f.stat().st_size} for f in backups.glob('*.gpg') if f.is_file()}
E.record(R/'evidence/historical-export-inventory.json',{'exports':inventory,'count':len(inventory),'automatic_deletion_performed':False})
queue=subprocess.check_output(['docker','exec',p['inputs']['prepared']['project']+'-postfix-1','postqueue','-c','/config','-j'])
seal={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'plan_canonical_sha256':recep['plan_canonical_sha256'],'live_plan_inputs_unchanged':True,'all_existing_containers_preserved':True,'existing_container_count':len(old),'container_comparisons':neighbors,'secret_source_fingerprints_preserved':True,'backup_and_monitor_wrappers_preserved':True,'scoped_preimage_hash_and_archive_attributes_verified':True,'current_queue_count':len(queue.splitlines()),'historical_ciphertext_exports':len(inventory),'state_directory_empty':True,'grant_created':False,'successor_receipt_created':False,'migration_applied':False,'wrapper_patch_installed':False,'hostname_or_cloud_configuration_modified':False,'reboot_performed':False}
E.record(R/'evidence/preparation-unchanged.json',seal)
files=['production-plan.json','evidence/production-profile.snapshot.json','evidence/reception.json','evidence/scoped-preimage.json','inputs/scoped-preimage.tar.gz','evidence/preflight.json','evidence/preparation-unchanged.json','evidence/historical-export-inventory.json'];bundle=R/'inputs/administrative-review.tar.gz'
with tarfile.open(bundle,'x:gz',format=tarfile.PAX_FORMAT) as tar:
 for name in files:tar.add(R/name,arcname=name,recursive=False)
with tarfile.open(bundle) as tar:
 for member in tar:
  assert member.isfile() and E.digest(tar.extractfile(member).read())==E.digest((R/member.name).read_bytes())
E.record(R/'evidence/review-bundle.json',{'file':str(bundle),'sha256':E.digest(bundle.read_bytes()),'bytes':bundle.stat().st_size,'contains_private_plan':True,'grant_included':False,'members':files})
print(json.dumps({k:v for k,v in seal.items() if k!='container_comparisons'},indent=2));print(json.dumps({'review_bundle_sha256':E.digest(bundle.read_bytes()),'review_bundle':str(bundle)}))
