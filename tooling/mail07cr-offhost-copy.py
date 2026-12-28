#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Qualified-lab ciphertext copy, verify and return; never touches production."""
import hashlib,json,os,pathlib,subprocess
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert r==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01'
s=json.loads(subprocess.check_output(['docker','inspect','mail07cr-identity-vm']))[0];assert s['Config']['Labels']['org.drumee.qualification']=='mail07cr' and s['NetworkSettings']['Networks']=={}
outer=['docker','exec','-u','0','mail07cr-identity-vm'];ssh=outer+['ssh','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-p','2222','lab@127.0.0.1'];lab='/home/lab/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01/work/native-identity/service-backups/production-exports/'
receipt=json.loads(subprocess.check_output(ssh+['cat '+lab+'latest.json']));assert pathlib.Path(receipt['file']).name==receipt['file'] and receipt['file'].endswith('.gpg')
subprocess.run(outer+['scp','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-P','2222','lab@127.0.0.1:'+lab+receipt['file'],'/vm/offhost-return.gpg'],check=True)
subprocess.run(outer+['chown','--no-dereference',str(os.getuid())+':'+str(os.getgid()),'/vm/offhost-return.gpg'],check=True)
b=(r/'work/vm/offhost-return.gpg').read_bytes();assert hashlib.sha256(b).hexdigest()==receipt['sha256'] and len(b)==receipt['bytes']
p=r/'evidence'/receipt['file'];assert not p.exists();p.write_bytes(b);p.chmod(0o600)
subprocess.run(outer+['scp','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-P','2222','/vm/offhost-return.gpg','lab@127.0.0.1:/home/lab/offhost-return.gpg'],check=True)
(r/'evidence/offhost-copy.json').write_text(json.dumps({'contract':'drumee.mail07cr-offhost-copy/1','receipt':receipt,'host_verified':True,'returned_for_isolated_restore':True},indent=2));print('PASS off-host ciphertext hash/size and isolated round trip')
