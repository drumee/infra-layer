#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Allowlisted audit export; raw networking/NSS evidence stays private."""
import hashlib,ipaddress,json,os,pathlib
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path.home()/'artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01'
out={'scope':'read-only production baseline; no WireGuard deployed','hosts':[]}
for ip in ['15.235.100.230','159.173.81.93']:
 p=R/'evidence'/('audit-'+ip+'.json');x=json.loads(p.read_text());c=x['commands'];nets=[{'name':n['Name'],'id':n['Id'],'subnets':n['IPAM']['Config']} for n in x['docker_networks']];conflicts=[]
 for n in nets:
  for s in n['subnets'] or []:
   if any(ipaddress.ip_address(a) in ipaddress.ip_network(s['Subnet']) for a in ['10.200.0.1','10.200.0.2']):conflicts.append(n['name'])
 public=[{'interface':a['ifname'],'mtu':a['mtu'],'addresses':[{k:v for k,v in b.items() if k in ['family','local','prefixlen','dynamic','scope']} for b in a['addr_info']]} for a in json.loads(c['interfaces']['stdout']) if a['ifname'] in ['ens3','ens16']]
 def defaults(k):return [{k:v for k,v in r.items() if k in ['dst','gateway','dev','metric','protocol']} for r in json.loads(c[k]['stdout']) if r.get('dst')=='default']
 row={'at':x['at'],'host':x['host'],'public_ipv4':ip,'audit_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'os':c['os']['stdout'].splitlines()[0],'kernel':c['kernel']['stdout'],'wireguard_module_available':c['module']['exit']==0,'wireguard_tools_installed':not 'no packages found matching wireguard-tools' in c['packages'].get('stderr',''),'package_candidates':c['package_candidates']['stdout'],'public_interfaces':public,'default4':defaults('routes4'),'default6':defaults('routes6'),'forwarding':c['forwarding']['stdout'],'docker_networks':nets,'addressing_conflicts':conflicts,'containers':x['containers'],'failed_units':c['failed']['stdout'],'timers':c['timers']['stdout'],'memory':c['memory']['stdout'],'disk':c['disk']['stdout'],'provider_firewall':x['provider_firewall'],'vpn_config_presence':x['vpn_config_presence']}
 out['hosts'].append(row)
out['external']=json.loads((R/'evidence/preparation.json').read_text());out['external'].pop('dns',None)
p=R/'evidence/public-audit.json';p.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'file':str(p),'hosts':len(out['hosts'])}))
