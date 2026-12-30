#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Create only a new, owned qualification VM on testbox; never adopt a live disk."""
import os,pathlib,json,subprocess,hashlib,time,sys
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert r==pathlib.Path.home()/'artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01'
assert subprocess.check_output(['hostname'],text=True).strip()=='testbox'
name='infra-vpn-01-vm';image='sha256:a594e38e7304ac6553154ac2228f9b2e2c8e60fc96066cfb6f97c6546d798d8f';net='infra-vpn-01-bootstrap'
vm=r/'work/vm';vm.mkdir(parents=True,mode=0o700,exist_ok=True)
base=pathlib.Path('/home/somanos/artifacts/oxymot/mail-06/private-docker29-20261115/work/vm/base.qcow2')
def run(a,**kw):return subprocess.run(a,check=True,**kw)

if not (vm/'base.qcow2').exists():run(['cp','--reflink=auto',str(base),str(vm/'base.qcow2')])
assert hashlib.sha256((vm/'base.qcow2').read_bytes()).digest()==hashlib.sha256(base.read_bytes()).digest()
if not (vm/'id_ed25519').exists():run(['ssh-keygen','-q','-t','ed25519','-N','','-f',str(vm/'id_ed25519')])
pub=(vm/'id_ed25519.pub').read_text().strip()
user='''#cloud-config
hostname: vpn-qualification
manage_etc_hosts: true
users:
 - name: lab
   uid: 1000
   groups: [sudo]
   shell: /bin/bash
   sudo: ALL=(ALL) NOPASSWD:ALL
   ssh_authorized_keys:
    - PUBLICKEY
ssh_pwauth: false
runcmd:
 - [sh, -c, 'mkdir -p /root/bootstrap; apt-get update > /root/bootstrap/apt.log 2>&1; apt-get install -y --no-install-recommends wireguard-tools=1.0.20210914-3 nftables iproute2 iputils-ping tcpdump kmod python3 curl >> /root/bootstrap/apt.log 2>&1 && touch /root/bootstrap/finished']
'''.replace('PUBLICKEY',pub)
(vm/'user-data').write_text(user);(vm/'meta-data').write_text('instance-id: infra-vpn-01-isolated-20261228\nlocal-hostname: vpn-qualification\n')
run(['docker','run','--rm','--network','none','--mount','type=bind,source='+str(vm)+',target=/vm','--entrypoint','/bin/sh',image,'-c','test -f /vm/guest.qcow2 || qemu-img create -f qcow2 -F qcow2 -b /vm/base.qcow2 /vm/guest.qcow2 24G; genisoimage -quiet -output /vm/seed.iso -volid cidata -joliet -rock /vm/user-data /vm/meta-data'])
run(['docker','network','create','--label','org.drumee.qualification=infra-vpn-01',net])
cmd=['docker','run','-d','--name',name,'--label','org.drumee.qualification=infra-vpn-01','--network',net,'--device','/dev/kvm','--memory','1g','--cpus','1','--mount','type=bind,source='+str(vm)+',target=/vm','--entrypoint','/usr/bin/qemu-system-x86_64',image,'-enable-kvm','-m','768','-smp','1','-nographic','-drive','file=/vm/guest.qcow2,if=virtio,format=qcow2','-drive','file=/vm/seed.iso,format=raw,if=virtio,readonly=on','-netdev','user,id=n1,hostfwd=tcp:127.0.0.1:2222-:22','-device','virtio-net-pci,netdev=n1','-qmp','unix:/vm/qmp.sock,server=on,wait=off']
run(cmd)
(r/'evidence/vm-bootstrap.json').write_text(json.dumps({'container':name,'image':image,'base_sha256':hashlib.sha256((vm/'base.qcow2').read_bytes()).hexdigest(),'network':net,'publicPorts':False,'state':'bootstrap-only'},indent=2)+'\n')
