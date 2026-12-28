#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Export only non-sensitive laboratory and read-only preservation receipts."""
import hashlib,json,os,pathlib,subprocess,tarfile
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path.home()/'artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01'
with tarfile.open(R/'evidence/supplement-guest.tar.gz') as t:
 def load(n):return json.loads(t.extractfile('evidence/'+n).read())
 lab=load('lab-result.json');boot=load('post-reboot.json');extra=load('supplement.json')
assert extra.get('completed') is True and extra['checks'][-1]['name']=='docker-preserved-during-supplement'
assert all(x['pass'] for x in lab['checks']+extra['checks']) and boot['real_vm_reboot_observed'] and not boot['production_reboot_observed']
out={'verdict':'INFRA_VPN_01_CANDIDATE_QUALIFIED','production_deployed':False,'laboratory':lab,'supplement':extra,'persistence':boot,'production_preservation':[],'production_gates':['independent candidate and deployment approval','MAIL-07C-R scheduled observation collected and reviewed before any change'],'provider_confirmation':{'source':'owner response in this task','kvm_both_available':True,'provider_firewall_inactive':True,'provider_changes_proposed':False}}
out['laboratory'].pop('fixture',None)
def clean(v):
 if isinstance(v,list):return [clean(x) for x in v]
 if isinstance(v,dict):return {k:({} if k=='counter' else clean(x)) for k,x in v.items() if k not in ['handle','metainfo','packets','bytes']}
 return v
def defaults(c,version):return [{k:r[k] for k in ['dst','gateway','dev','table','protocol','metric'] if k in r} for r in json.loads(c['routes'+version]['stdout']) if r.get('dst')=='default']
for ip in ['15.235.100.230','159.173.81.93']:
 a=R/'evidence'/('audit-'+ip+'.json');b=R/'evidence'/('audit-after-'+ip+'.json');x=json.loads(a.read_text());y=json.loads(b.read_text());c=x['commands'];d=y['commands']
 checks={'hostname':x['host']==y['host'],'network_configuration_files':x['config_files']==y['config_files'],'containers':x['containers']==y['containers'],'docker_networks':x['docker_networks']==y['docker_networks'],'default4':defaults(c,'4')==defaults(d,'4'),'default6':defaults(c,'6')==defaults(d,'6'),'rules4':c['rules4']['stdout']==d['rules4']['stdout'],'rules6':c['rules6']['stdout']==d['rules6']['stdout'],'forwarding':c['forwarding']['stdout']==d['forwarding']['stdout'],'firewall_policy':clean(json.loads(c['nft']['stdout']))==clean(json.loads(d['nft']['stdout'])),'nss':c['nss']['stdout']==d['nss']['stdout'],'resolver':c['resolver']['stdout']==d['resolver']['stdout'],'no_vpn_config_created':x['vpn_config_presence']==y['vpn_config_presence'],'no_vpn_packages_installed':c['packages']['stdout']==d['packages']['stdout'],'public_peer_route':c['route_to_peer']['stdout']==d['route_to_peer']['stdout']}
 assert all(checks.values()),checks
 out['production_preservation'].append({'host':x['host'],'before':x['at'],'after':y['at'],'before_sha256':hashlib.sha256(a.read_bytes()).hexdigest(),'after_sha256':hashlib.sha256(b.read_bytes()).hexdigest(),'checks':checks,'mail_observation_closed':False if x['host']=='oxymot-fr' else None})
after=json.loads((R/'evidence/after-isolation.json').read_text());out['external_after']={k:after[k] for k in ['at','sites','smtp','imaps','ptr','messages_sent','smtp_auth_attempts']};assert all(x['status']==200 for x in after['sites'].values())
(R/'evidence/public-qualification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'verdict':out['verdict'],'lab_checks':len(lab['checks'])+len(extra['checks']),'production_deployed':False}))
