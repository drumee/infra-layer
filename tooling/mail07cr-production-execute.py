#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Execute only the independently approved plan/candidate; no service lifecycle."""
import argparse,base64,datetime,hashlib,json,os,pathlib,stat,subprocess,sys
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path('/root/artifacts/infra-layer/MAIL-07C-R/production-execution-20261228-01');assert os.getuid()==0 and os.uname().nodename=='oxymot-fr'
A=pathlib.Path('/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01');release=pathlib.Path('/opt/infra-host-identity/releases/a387b41e478a-e64257fc37fd');sys.dont_write_bytecode=True;sys.path.insert(0,str(release/'runtime'));import engine as E
ap=argparse.ArgumentParser();ap.add_argument('action',choices=['apply','post']);args=ap.parse_args()
plan=E.decode(E.file_bytes(A/'production-plan.json'));grant=A/'work/administrative-approval.json';gh='eab86be698af3e25a960eda441f67d676136860f92d0d582810824d85d574f87';assert E.digest(E.canonical(plan))=='5bb798e1396432815b81cbd13126e4850a18422419b6bd6cc7817523a56f91b5';assert E.capsule_hash()=='e64257fc37fd7765a6207171a78d73ee8ca66c8af6d5f7ccfb16ca6cfff7a083'
def write(n,v):
 p=R/n;p.parent.mkdir(parents=True,exist_ok=True,mode=0o700);E.atomic(p,v if isinstance(v,bytes) else E.canonical(v)+b'\n')
def run(n,a,ok=True):
 p=subprocess.run(list(map(str,a)),capture_output=True,timeout=120);write('evidence/'+n+'.stdout',p.stdout);write('evidence/'+n+'.stderr',p.stderr)
 if ok and p.returncode:raise RuntimeError('PRODUCTION_COMMAND_FAILED '+n)
 return p
def containers():
 ids=subprocess.check_output(['docker','ps','-aq']).decode().split();return {c['Id']:{'id':c['Id'],'name':c['Name'],'image':c['Image'],'started':c['State']['StartedAt'],'running':c['State']['Running']} for c in json.loads(subprocess.check_output(['docker','inspect',*ids]))}
def source_check():
 expected=json.loads((A/'inputs/expected.json').read_text());result={}
 for key,base in [('sdk',pathlib.Path(plan['profile']['producer'])/'.cache/consumer/node_modules/@drumee/infra-layer'),('debian',pathlib.Path('/opt/infra-mail-pilot/debian'))]:
  bad=[n for n,h in expected[key].items() if not (base/n).is_file() or (base/n).is_symlink() or E.digest((base/n).read_bytes())!=h];assert not bad;result[key]={'files':len(expected[key]),'mismatches':bad}
 return result
if args.action=='apply':
 m=E.Migration(plan);m._check_stable();m._verify_original();source=source_check();assert E.digest((A/'inputs/authorized.tar.gz').read_bytes())=='71d98b6f4e2e40270bf006668317e9f9377eeb14cd1d17b79c70d9daebefadc9';assert E.digest((A/'inputs/scoped-preimage.tar.gz').read_bytes())=='ac58f7392e92452def3879c4e02417d5752537808100597ddc4ea24ac7d96c43'
 fd=E.open_authority(grant)
 try:authority=E.authority(fd,gh,'apply',plan)
 finally:os.close(fd)
 assert not list(pathlib.Path(plan['profile']['state']).iterdir());baseline=json.loads((A/'evidence/preflight.json').read_text())
 for x in baseline['secret_source_fingerprints']:assert E.digest(pathlib.Path(x['file']).read_bytes())==x['sha256']
 # Recheck higher-priority cloud inputs from the audited real merger input set.
 for x in baseline['cloud_sources']:
  label=x['label'];p=pathlib.Path('/var/lib/cloud/instance')/label.split('/',1)[1] if label.startswith('instance/') else pathlib.Path(label);assert E.digest(p.read_bytes())==x['sha256'],label
 run('nss-revalidation',['getent','hosts','oxymot-fr']);assert run('provider-active',['systemctl','is-active','infra-mail-pilot.service']).stdout.strip()==b'active'
 before=containers();old=json.loads((A/'evidence/container-baseline.json').read_text());assert all(x['id'] in before and before[x['id']]['image']==x['image'] and before[x['id']]['started']==x['started_at'] and before[x['id']]['running']==x['running'] for x in old)
 meta=json.loads((A/'evidence/scoped-preimage.json').read_text())['files']['/usr/local/sbin/infra-mail-pilot-backup'];original=pathlib.Path('/usr/local/sbin/infra-mail-pilot-backup');patched=A/'work/backup.patched.py';assert E.digest(original.read_bytes())=='0a89947ae8e51857911f45ac6507f79db37a5d236d59d0cabc2020e3cd7a9073';assert E.metadata_matches(original,meta);assert E.digest(patched.read_bytes())=='0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec'
 start=datetime.datetime.now(datetime.timezone.utc).isoformat();write('evidence/pre-execution.json',{'at':start,'source':source,'grant_sha256':gh,'grant_fields_valid':True,'grant_expires_at':authority['expires_at'],'preconditions':True,'containers':before,'independently_issued_grant':True,'caller_confirmation_received':True})
 write('evidence/administrative-approval.snapshot.json',E.file_bytes(grant));write('evidence/approved-plan.snapshot.json',E.file_bytes(A/'production-plan.json'))
 z=run('qualified-apply',['python3','-I','-B',release/'runtime/cli.py','apply','--plan',A/'production-plan.json','--approval-file',grant,'--approval-sha256',gh]);result=json.loads(z.stdout);assert result['phase']=='completed'
 m._verify_files(m._journal());E.System().preflight(plan['profile'],plan['operation_id']);assert containers()==before
 # Exact error-only patch, preserving all original executable metadata.
 E.atomic(original,patched.read_bytes(),meta['uid'],meta['gid'],meta['mode'],meta['xattrs']);assert E.digest(original.read_bytes())=='0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec' and E.metadata_matches(original,meta)
 end=datetime.datetime.now(datetime.timezone.utc).isoformat();events=run('docker-migration-events',['docker','events','--since',start,'--until',end,'--filter','type=container','--format','{{json .}}']).stdout;forbidden={'create','start','restart','die','destroy','kill','update','pause','unpause'};rows=[json.loads(line) for line in events.splitlines()];actions=[v.get('Action') for v in rows];assert not any(v.get('Action') in forbidden and v['Actor']['ID'] in before for v in rows)
 write('evidence/execution.json',{'at':end,'result':result,'grant_sha256':gh,'source':source_check(),'all_containers_preserved':True,'provider_lifecycle_events':False,'event_actions':sorted(set(actions)),'wrapper_patch_installed':True,'wrapper_metadata_preserved':True,'hostname':os.uname().nodename,'static_hostname':pathlib.Path('/etc/hostname').read_text().strip(),'original_receipt_preserved':E.digest(pathlib.Path(plan['inputs']['receipt_path']).read_bytes())==plan['inputs']['receipt_sha256'],'reboot_performed':False,'smtp_identity_modified':False});print(json.dumps({'phase':'completed','source':source,'containers_preserved':True,'wrapper_patch_installed':True,'reboot':False}))
else:
 m=E.Migration(plan);m._check_stable();m._verify_files(m._journal());E.System().preflight(plan['profile'],plan['operation_id']);write('evidence/post-source.json',source_check());print(json.dumps({'legacy_preflight':True,'journal_phase':m._journal()['phase'],'hostname':os.uname().nodename,'source':source_check()}))
