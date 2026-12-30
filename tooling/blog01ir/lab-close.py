#!/usr/bin/env python3
"""Pause only this run's fixtures; retain data, configuration, keys and old VM services."""
import json,os,pathlib,subprocess
os.umask(0o077)
G=pathlib.Path('/home/lab/artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01');R=pathlib.Path('/var/lib/blog01ir-lab');S=G/'work/src'
assert os.geteuid()==0 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
def run(a,ok=True):
 p=subprocess.run(list(map(str,a)),capture_output=True,timeout=90)
 if ok and p.returncode:raise RuntimeError('OWNED_PAUSE_COMMAND_FAILED '+str(a[:3]))
 return p
allc=json.loads(run(['docker','inspect',*run(['docker','ps','-aq']).stdout.decode().split()]).stdout);owned=[]
for c in allc:
 n=c['Name'].lstrip('/');labels=c['Config'].get('Labels') or {}
 if n.startswith('blog01ir-native-20261230-') or n.startswith('blog01ir-provider-'):
  assert labels.get('com.docker.compose.project') in ['blog01ir-native-20261230','blog01ir-native-20261230-fixtures','blog01ir-provider'];owned.append(c)
 elif n in ['blog01ir-ghost-sim','blog01ir-smtp-link']:
  assert labels.get('org.drumee.qualification')=='blog01ir';owned.append(c)
old=[x for x in json.loads((R/'neighbours.json').read_text()) if not x['name'].startswith('/blog01ir-')]
assert owned and old
run(['systemctl','stop','blog01ir-lab-client.service','blog01ir-lab-server.service'])
for role in ['b','a']:
 pre=['ip','netns','exec','blog01ir-b'] if role=='b' else []
 for action in ['down','firewall-down']:run(pre+['python3','-B',S/'deployment/blog01ir/vpn.py','--config',R/role/'peer.json',action])
for c in owned:
 if c['State']['Running']:run(['docker','stop','--time','10',c['Id']])
after=json.loads(run(['docker','inspect',*[x['id'] for x in old]]).stdout)
assert all(x['State']['StartedAt']==next(b['started'] for b in old if b['id']==x['Id']) and x['Image']==next(b['image'] for b in old if b['id']==x['Id']) for x in after)
assert json.loads(run(['ip','-j','route','show','default']).stdout)==json.loads((R/'defaults.json').read_text())
assert run(['sysctl','net.ipv4.ip_forward','net.ipv6.conf.all.forwarding']).stdout.decode()==(R/'forwarding.txt').read_text()
report={'status':'PAUSED_INTEGRATION_BLOCK','production_modified':False,'old_vm_preserved':True,'preexisting_neighbors_unchanged':True,'data_and_volumes_deleted':False,'fixtures_stopped':[c['Name'] for c in owned],'owned_network_namespace_preserved_for_resume':True,'reason':'producer acquisition and administrative integration not qualified'}
p=G/'evidence/pause.json';p.write_text(json.dumps(report,indent=2));os.chown(p,1000,1000);print(json.dumps(report))
