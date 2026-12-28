#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Own VM only; production addresses and SSH targets are never accepted."""
import argparse,hashlib,json,os,pathlib,shlex,subprocess,tarfile
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path.home()/'artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01'
def run(a,**kw):return subprocess.run(a,capture_output=True,check=True,timeout=900,**kw).stdout
state=json.loads(run(['docker','inspect','infra-vpn-01-vm']))[0];assert state['Config']['Labels']['org.drumee.qualification']=='infra-vpn-01' and not state['HostConfig'].get('PortBindings')
prefix=['docker','exec','-i','-u','0','infra-vpn-01-vm','ssh','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-p','2222','lab@127.0.0.1']
def guest(a,**kw):return run(prefix+[shlex.join(list(map(str,a)))],**kw)
assert guest(['cat','/var/lib/cloud/data/instance-id']).strip()==b'infra-vpn-01-isolated-20261228'
action=__import__('sys').argv[1]
G='/root/artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01'
if action=='bootstrap':
 script='''set -eu
install -d -m 755 /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
chmod 644 /etc/apt/keyrings/docker.asc
echo 'deb [arch=amd64 signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian trixie stable' > /etc/apt/sources.list.d/docker.list
apt-get update
apt-get install -y --no-install-recommends docker-ce=5:29.10.2-1~debian.13~trixie docker-ce-cli=5:29.10.2-1~debian.13~trixie containerd.io
docker pull debian:trixie-slim
'''
 result=guest(['sudo','sh','-s'],input=script.encode());(R/'evidence/docker-lab-bootstrap.log').write_bytes(result)
elif action=='stage':
 src=R/'inputs/candidate.tar.gz'
 exists=subprocess.run(prefix+[shlex.join(['sudo','test','-f',G+'/artifact-manifest.json'])],capture_output=True).returncode==0
 if not exists:guest(['sudo','python3','-','init','infra-layer','INFRA-VPN-01','candidate-20261228-01'],input=(R/'inputs/artifacts.py').read_bytes())
 guest(['sudo','mkdir','-p','-m','0700',G+'/work'])
 guest(['sudo','sh','-c','umask 077; cat > '+G+'/work/candidate.tar.gz'],input=src.read_bytes());guest(['sudo','tar','-xzf',G+'/work/candidate.tar.gz','-C',G+'/work'])
 tool=G+'/work/tooling/artifacts.py';assert guest(['sudo','sha256sum',tool]).decode().split()[0]=='9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76'
 guest(['sudo','python3',tool,'update','infra-layer','INFRA-VPN-01','candidate-20261228-01','--pinned','yes'])
elif action=='reset':
 for n in ['qualify.py','reset-lab.py']:
  guest(['sudo','sh','-c','umask 077; cat > '+G+'/work/tooling/vpn/'+n],input=(R/'inputs'/n).read_bytes())
 guest(['sudo','python3',G+'/work/tooling/artifacts.py','exec','infra-layer','INFRA-VPN-01','candidate-20261228-01','--','python3','-I','-B',G+'/work/tooling/vpn/reset-lab.py','active'])
elif action in ['prepare-reboot','post-reboot','supplement']:
 filename='supplement.py' if action=='supplement' else 'reboot-check.py'
 guest(['sudo','sh','-c','umask 077; cat > '+G+'/work/tooling/vpn/'+filename],input=(R/'inputs'/filename).read_bytes())
 try:
  output=guest(['sudo','python3',G+'/work/tooling/artifacts.py','exec','infra-layer','INFRA-VPN-01','candidate-20261228-01','--','python3','-I','-B',G+'/work/tooling/vpn/'+filename,'prepare' if action=='prepare-reboot' else 'post']);(R/'evidence'/(action+'.stdout')).write_bytes(output)
 finally:
  data=guest(['sudo','tar','-C',G,'-czf','-','artifact-manifest.json','checksums.json','events.jsonl','evidence']);mirror=R/'evidence'/(action+'-guest.tar.gz');mirror.write_bytes(data);assert hashlib.sha256(mirror.read_bytes()).digest()==hashlib.sha256(data).digest()
 if action=='prepare-reboot':
  # The mirrored tar is openable on persistent testbox storage BEFORE reboot.
  with tarfile.open(mirror) as t:assert 'evidence/pre-reboot.json' in t.getnames()
  (R/'evidence/pre-reboot-mirror.json').write_text(json.dumps({'file':mirror.name,'sha256':hashlib.sha256(data).hexdigest(),'private_keys_exported':False,'verified_before_reboot':True}))
  subprocess.run(prefix+[shlex.join(['sudo','systemctl','reboot'])],capture_output=True,timeout=30)
elif action=='close':
 guest(['sudo','python3',G+'/work/tooling/artifacts.py','update','infra-layer','INFRA-VPN-01','candidate-20261228-01','--state','completed','--pinned','yes'])
 guest(['sudo','python3',G+'/work/tooling/artifacts.py','verify','infra-layer','INFRA-VPN-01','candidate-20261228-01'])
 data=guest(['sudo','tar','-C',G,'-czf','-','artifact-manifest.json','checksums.json','events.jsonl','evidence']);mirror=R/'evidence/guest-completed.tar.gz';mirror.write_bytes(data)
 with tarfile.open(mirror) as t:
  assert all('/keys/' not in m.name and 'private.key' not in m.name for m in t.getmembers());assert json.load(t.extractfile('artifact-manifest.json'))['state']=='completed'
 (R/'evidence/completed-mirror.json').write_text(json.dumps({'sha256':hashlib.sha256(data).hexdigest(),'private_keys_exported':False,'verified_before_poweroff':True}))
 subprocess.run(prefix+[shlex.join(['sudo','systemctl','poweroff'])],capture_output=True,timeout=30)
elif action=='qualify':
 guest(['sudo','sh','-c','umask 077; cat > '+G+'/work/tooling/vpn/qualify.py'],input=(R/'inputs/qualify.py').read_bytes())
 guest(['sudo','sh','-c','umask 077; cat > '+G+'/work/deployment/vpn/vpn.py'],input=(R/'inputs/vpn.py').read_bytes())
 if state['NetworkSettings']['Networks']:
  assert set(state['NetworkSettings']['Networks'])=={'infra-vpn-01-bootstrap'};run(['docker','network','disconnect','infra-vpn-01-bootstrap','infra-vpn-01-vm'])
 assert json.loads(run(['docker','inspect','infra-vpn-01-vm']))[0]['NetworkSettings']['Networks']=={}
 try:
  result=guest(['sudo','python3',G+'/work/tooling/artifacts.py','exec','infra-layer','INFRA-VPN-01','candidate-20261228-01','--','python3','-I','-B',G+'/work/tooling/vpn/qualify.py']);(R/'evidence/lab-command.stdout').write_bytes(result)
 finally:
  data=guest(['sudo','tar','-C',G,'-czf','-','artifact-manifest.json','checksums.json','events.jsonl','evidence']);p=R/'evidence'/('guest-evidence-'+__import__('uuid').uuid4().hex+'.tar.gz');p.write_bytes(data)
else:raise RuntimeError('INVALID_LAB_ACTION')
print(json.dumps({'action':action,'owned_vm':True,'production_modified':False}))
