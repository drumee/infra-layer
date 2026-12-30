#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Cold teardown only of this owned VPN fixture; retain every artifact/key."""
import json,os,pathlib,signal,subprocess,sys
assert os.getuid()==0 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='infra-vpn-01-isolated-20261228'
R=pathlib.Path('/root/artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01');B=pathlib.Path(sys.argv[1]);
if sys.argv[1]=='active':
 current=subprocess.check_output(['wg','show','wg-infra','public-key']).strip();matches=[]
 for f in (R/'work').glob('fixture*/a.json'):
  c=json.loads(f.read_text());pub=subprocess.run(['wg','pubkey'],input=pathlib.Path(c['private_key_file']).read_bytes(),capture_output=True,check=True).stdout.strip()
  if pub==current:matches.append(f.parent)
 assert len(matches)==1;B=matches[0]
assert B.parent==R/'work' and B.name.startswith('fixture') and (B/'a.json').is_file()
def run(a):subprocess.run(list(map(str,a)),check=True,capture_output=True,timeout=60)
code=R/'work/deployment/vpn/vpn.py'
if pathlib.Path('/etc/systemd/system/infra-vpn.service').exists():run(['systemctl','stop','infra-vpn-health.timer','infra-vpn.service','infra-vpn-firewall.service'])
for n in ['b','a']:
 for action in ['down','firewall-down']:run((['ip','netns','exec','vpn01-b'] if n=='b' else [])+['python3',code,'--config',B/(n+'.json'),action])
expected=['python3','-m','http.server','8080','--bind','0.0.0.0','--directory',str(B/'www')]
for f in pathlib.Path('/proc').glob('[0-9]*/cmdline'):
 try:
  if f.read_bytes().split(b'\x00')[:-1]==[x.encode() for x in expected]:os.kill(int(f.parent.name),signal.SIGTERM)
 except (FileNotFoundError,ProcessLookupError):pass
info=json.loads(subprocess.check_output(['docker','inspect','vpn01-sentinel']))[0];assert set(info['NetworkSettings']['Networks'])=={'vpn01-docker'}
run(['docker','rm','-f','vpn01-sentinel']);run(['docker','network','rm','vpn01-docker']);run(['python3',R/'work/tooling/vpn/fixture.py','down']);print('owned fixture stopped; artifact trees retained')
