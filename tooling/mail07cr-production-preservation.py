#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Seal preservation, scoped recovery and observer registration evidence."""
import datetime,hashlib,json,os,pathlib,subprocess,sys
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert str(R)=='/root/artifacts/infra-layer/MAIL-07C-R/production-execution-20261228-01';assert os.getuid()==0
A=R.parent/'production-preparation-20261228-01';sys.dont_write_bytecode=True;sys.path.insert(0,'/opt/infra-host-identity/releases/a387b41e478a-e64257fc37fd/runtime');import engine as E
def read(p):return pathlib.Path(p).read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
plan=json.loads(read(A/'production-plan.json'));m=E.Migration(plan);m._check_stable();m._verify_files(m._journal());assert m._journal()['phase']=='completed'
meta=json.loads(read(A/'evidence/scoped-preimage.json'))['files'];kept={}
for path,s in meta.items():
 if '/etc/systemd/system/' in path or path in ['/etc/hosts','/usr/local/sbin/infra-mail-pilot-monitor',plan['inputs']['receipt_path']]:
  assert E.metadata_matches(pathlib.Path(path),s) and sha(read(path))==s['sha256'];kept[path]=s['sha256']
wrapper=pathlib.Path('/usr/local/sbin/infra-mail-pilot-backup');assert E.metadata_matches(wrapper,meta[str(wrapper)]) and sha(read(wrapper))=='0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec'
history=json.loads(read(A/'evidence/historical-export-inventory.json'))['exports'];B=pathlib.Path('/srv/infra-mail-pilot-backups/production-exports')
for n,x in history.items():assert (B/n).stat().st_size==x['bytes'] and sha(read(B/n))==x['sha256']
receipt=json.loads(read(B/'latest.json'));assert receipt['file']=='20261228T141253Z-549df09d54b749f58bc47878c7ae3a66.gpg' and sha(read(B/receipt['file']))==receipt['sha256']
evidence={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'journal_phase':m._journal()['phase'],'preserved_files':kept,'historical_exports_verified':len(history),'wrapper_bytes_and_attributes_verified':True,'new_export':receipt,'scoped_preimage_sha256':sha(read(A/'inputs/scoped-preimage.tar.gz')),'services_restarted_by_migration':False,'vps_rebooted':False}
for label,args in [('observer-registration',['systemctl','show','mail07cr-reception-observer-20261229.timer','mail07cr-reception-observer-20261229.service','--property=Id,ActiveState,NextElapseUSecRealtime,ExecStart']),('post-dependency-graph',['systemd-analyze','dot','infra-mail-pilot*.service','infra-mail-pilot*.timer'])]:
 p=subprocess.run(args,capture_output=True,timeout=60);assert p.returncode==0;E.atomic(R/'evidence'/(label+'.stdout'),p.stdout);E.atomic(R/'evidence'/(label+'.stderr'),p.stderr)
E.atomic(R/'evidence/preservation.json',E.canonical(evidence)+b'\n');print(json.dumps({'journal_phase':evidence['journal_phase'],'preserved_files':len(kept),'historical_exports_verified':len(history),'wrapper_bytes_and_attributes_verified':True,'new_export':receipt}))
# Seal transaction/recovery state separately from mailbox backup. Use the same
# existing public recipient through its existing deployment-UID keyring; no
# secret key is copied, no provider backup is triggered by identity migration.
paths=[str(R),str(A/'production-plan.json'),str(A/'work/production-profile.json'),str(A/'work/administrative-approval.json'),str(A/'inputs/scoped-preimage.tar.gz'),str(pathlib.Path(plan['profile']['state']))]
paths += [x['path'] for x in m._newfiles().values()] if hasattr(m,'_newfiles') else []
plain=subprocess.run(['tar','--format=pax','--numeric-owner','--acls','--xattrs','-czf','-',*paths],capture_output=True,check=True,timeout=60).stdout
p=subprocess.run(['setpriv','--reuid=1000','--regid=1000','--init-groups','gpg','--homedir','/srv/infra-mail-pilot-backups/gnupg-public','--batch','--trust-model','always','--recipient','CF777E3628BC12F55FC92EB7133B9622DE159C08','--encrypt'],input=plain,capture_output=True,check=True,timeout=60)
sealed=R/'evidence/migration-recovery.gpg';E.atomic(sealed,p.stdout);E.atomic(R/'evidence/migration-recovery-receipt.json',E.canonical({'file':sealed.name,'sha256':sha(p.stdout),'bytes':len(p.stdout),'contains_mailbox_data':False,'recipient_existing':True,'state_included':True})+b'\n')
