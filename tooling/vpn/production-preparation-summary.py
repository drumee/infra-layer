#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Summarize read-only preparation; does not grant or perform deployment."""
import hashlib,json,os,pathlib,tarfile
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path.home()/'artifacts/infra-layer/INFRA-VPN-01/production-20261228-01'
C=R.parent/'candidate-20261228-01'
def load(n):return json.loads((R/'evidence'/n).read_text())
def clean(v):
 if isinstance(v,list):return [clean(x) for x in v]
 if isinstance(v,dict):return {k:({} if k=='counter' else clean(x)) for k,x in v.items() if k not in ['handle','metainfo','packets','bytes']}
 return v
def defaults(c,version):return [{k:r[k] for k in ['dst','gateway','dev','table','protocol','metric'] if k in r} for r in json.loads(c['routes'+version]['stdout']) if r.get('dst')=='default']
out={'verdict':'INFRA_VPN_01_BLOCKED','reason':'real post-migration scheduled backup is not yet proven; no production action is permitted','accepted_candidate':{'source':'2fe594a041756129aeb50baee223335c5df35d61','qualification':'f0bed93','branch':'feat/infra-vpn-01','archive_sha256':'4bd6859e50f630897f7b49448a65f72e894c234d65c1722c1ba1666e8277bc15','runtime_sha256':'749179f6f6c3e43efddf5aa03b969696d43b42a9f889113958511bc2c97b0034'},'conditional_authorization_received':True,'additional_candidate_approval_required':False,'production_changes':False,'keys_generated':False,'deployed':False,'host_preparation':[],'rescue':{'kvm_both_available':True,'provider_firewall_inactive':True,'source':'owner confirmation during candidate reception; no provider-console login performed'}}
archive=C/'inputs/infra-vpn-01-2fe594a.tar.gz';assert hashlib.sha256(archive.read_bytes()).hexdigest()==out['accepted_candidate']['archive_sha256']
with tarfile.open(archive) as t:
 manifest=json.loads(t.extractfile('manifest.json').read());assert len(manifest['files'])==9
 for n,x in manifest['files'].items():assert hashlib.sha256(t.extractfile(n).read()).hexdigest()==x['sha256']
 assert manifest['files']['deployment/vpn/vpn.py']['sha256']==out['accepted_candidate']['runtime_sha256']
out['accepted_archive_reverified']=True
for ip in ['15.235.100.230','159.173.81.93']:
 before=json.loads((C/'evidence'/('audit-after-'+ip+'.json')).read_text());after=load('audit-'+ip+'.json');p=load('probe-'+ip+'.json');a=before['commands'];b=after['commands']
 compare={'hostname':before['host']==after['host'],'network_files':before['config_files']==after['config_files'],'containers':before['containers']==after['containers'],'docker_networks':before['docker_networks']==after['docker_networks'],'default4':defaults(a,'4')==defaults(b,'4'),'default6':defaults(a,'6')==defaults(b,'6'),'rules4':a['rules4']['stdout']==b['rules4']['stdout'],'rules6':a['rules6']['stdout']==b['rules6']['stdout'],'forwarding':a['forwarding']['stdout']==b['forwarding']['stdout'],'firewall_policy':clean(json.loads(a['nft']['stdout']))==clean(json.loads(b['nft']['stdout'])),'nss':a['nss']['stdout']==b['nss']['stdout'],'resolver':a['resolver']['stdout']==b['resolver']['stdout']}
 plan=(R/'evidence'/('apt-'+ip+'.txt')).read_text();inst=[x for x in plan.splitlines() if x.startswith('Inst ')];apt_ok=len(inst)==1 and inst[0].startswith('Inst wireguard-tools (1.0.20210914-3 ') and '0 upgraded, 1 newly installed, 0 to remove' in plan
 out['host_preparation'].append({'host':after['host'],'at':after['at'],'public_ipv4':ip,'preconditions':p['preconditions'],'accepted_baseline_preserved':compare,'apt_simulation_only':True,'apt_single_exact_package':apt_ok,'container_count':len(after['containers']),'private_audit_sha256':hashlib.sha256((R/'evidence'/('audit-'+ip+'.json')).read_bytes()).hexdigest()})
 assert all(p['preconditions'].values()) and all(compare.values()) and apt_ok
mail=load('probe-15.235.100.230.json')['mail'];copy=load('probe-testbox.json')['mail'];public=load('readiness.json');source=mail['source_export'];dest=copy['offhost_export']
out['mail_gate']={'real_scheduled_backup':mail['new_scheduled_backup_proven'],'export_conforms_to_recorded_run':mail['export_matches_service_window'] and mail['export_count_matches_registry'] and mail['export_hash_verified'],'real_scheduled_copy':copy['copy_matches_scheduled_service_window'],'source_and_offhost_ciphertext_match':all(source[k]==dest[k] for k in ['file','sha256','bytes']) and copy['offhost_hash_verified'],'monitor_nominal':mail['monitor_nominal'],'smtp_imaps_available':public['smtp'].get('ehlo')==250 and public['smtp'].get('starttls')==220 and public['imaps'].get('unauthenticated_noop')=='OK','new_scheduled_payload_inner_integrity':'PENDING: validate the new scheduled export, not the earlier manually generated one','pass':False}
out['mail_source_export']=source;out['mail_backup_timer']=mail['backup']['timer'];out['mail_backup_service']=mail['backup']['service'];out['mail_offhost']=copy;out['mail_monitor_report']=mail['monitor_last_report'];out['public_observation']={k:public[k] for k in ['at','sites','smtp','imaps','ptr','messages_sent','smtp_auth_attempts']}
# Fail closed: this preparatory report cannot emit a deployment permission.
assert out['mail_gate']['real_scheduled_backup'] is False
out['next_collections_utc']={'scheduled_backup':'2026-12-29 01:15 UTC','mail_observer':'2026-12-29 02:10 UTC','offhost_observer':'2026-12-29 02:12 UTC'}
(R/'evidence/production-readiness-public.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'verdict':out['verdict'],'production_changes':False,'gate':out['mail_gate']}))
