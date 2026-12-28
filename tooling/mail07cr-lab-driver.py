#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Owned-VM runner and evidence-first reboot gate; no production targets/options."""
import argparse,hashlib,json,os,pathlib,subprocess,time,tarfile
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert r==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01'
assert subprocess.check_output(['hostname'],text=True).strip()=='testbox'
outer=['docker','exec','-u','0','mail07cr-identity-vm'];ssh=outer+['ssh','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-o','ConnectTimeout=3','-o','BatchMode=yes','-p','2222','lab@127.0.0.1']
def run(a,**kw):return subprocess.run(a,check=True,**kw)
def identity():
 s=json.loads(subprocess.check_output(['docker','inspect','mail07cr-identity-vm']))[0]
 assert s['Config']['Labels']['org.drumee.qualification']=='mail07cr' and s['NetworkSettings']['Networks']=={} and not s['HostConfig']['PortBindings']
 mounts=[x for x in s['Mounts'] if x['Destination']=='/vm'];assert len(mounts)==1 and mounts[0]['Source']==str(r/'work/vm')
 return {'container':s['Id'],'disk_inode':(r/'work/vm/guest.qcow2').stat().st_ino,'image':s['Image'],'public_ports':False,'network':{}}
def mirror(tag):
 # Read-only export, including private transaction/OS snapshots and test logs.
 before=identity();p=r/'evidence'/('guest-'+tag+'.tar.gz')
 with p.open('xb') as f:run(ssh+['sudo tar --numeric-owner --acls --xattrs -czf - /home/lab/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01 /root/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01 /var/lib/drumee-host-identity-lab /etc/drumee-host-identity-lab.json /etc/hostname /etc/hosts /etc/cloud/cloud.cfg /etc/cloud/cloud.cfg.d /var/lib/cloud/data'],stdout=f)
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h
 with tarfile.open(p) as t:
  names=t.getnames()
  assert 'etc/drumee-host-identity-lab.json' in names and any(n.startswith('var/lib/drumee-host-identity-lab/operations/') and n.endswith('/journal.json') for n in names)
  assert any(n.endswith('/active-plan.json') for n in names)
 run(['tar','-tzf',str(p)],stdout=subprocess.DEVNULL)
 assert identity()==before
 receipt={**before,'file':p.name,'sha256':h,'bytes':p.stat().st_size,'host_verified':True}
 (r/'evidence'/('mirror-'+tag+'.json')).write_text(json.dumps(receipt,indent=2));return receipt
p=argparse.ArgumentParser();p.add_argument('action',choices=['setup','qualification','post-reboot','rollback','reapply','mirror','reboot','restore-test','ops-setup','boot-unit','qualification-crash','resume-after-reboot','verify-rollback-reboot','seed-queue','drain-queue','timers','sealed-restore','cli-negatives','events-proof','fixture-renew-and-rearm']);p.add_argument('--tag');a=p.parse_args();identity()
if a.action in ['mirror','reboot']:
 assert a.tag and a.tag.replace('-','').isalnum();receipt=mirror(a.tag)
 if a.action=='reboot':
  # This is the only reboot path: verified testbox export precedes the request.
  before=subprocess.check_output(ssh+['cat /proc/sys/kernel/random/boot_id']).decode().strip()
  run(ssh+['sudo systemctl reboot --no-block'])
  for _ in range(60):
   time.sleep(1)
   try:z=subprocess.run(ssh+['cat /proc/sys/kernel/random/boot_id'],capture_output=True,timeout=10)
   except subprocess.TimeoutExpired:continue
   if z.returncode==0 and z.stdout.decode().strip()!=before:break
  else:raise RuntimeError('OWNED_VM_REBOOT_TIMEOUT')
  assert identity()=={k:receipt[k] for k in ['container','disk_inode','image','public_ports','network']}
 print(json.dumps(receipt))
else:
 script={'setup':'mail07cr-native-setup.py','restore-test':'mail07cr-native-operations.py','ops-setup':'mail07cr-ops-setup.py','timers':'mail07cr-ops-check.py','sealed-restore':'mail07cr-ops-check.py'}.get(a.action,'mail07cr-native-qualification.py')
 prefix='' if a.action in ['setup','restore-test'] else 'sudo '
 home='/home/lab' if a.action in ['setup','restore-test'] else '/root'
 run(ssh+[prefix+'env DRUMEE_ARTIFACT_RUN='+home+'/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01 python3 -I -B /opt/mail07cr-src/tooling/'+script+('' if a.action in ['setup','restore-test','ops-setup'] else ' '+('restore' if a.action=='sealed-restore' else a.action))])
