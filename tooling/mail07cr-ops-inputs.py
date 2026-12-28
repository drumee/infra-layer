#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Copy only non-secret archived operational scripts into the owned isolated VM."""
import hashlib,json,os,pathlib,subprocess
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert r==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01'
s=json.loads(subprocess.check_output(['docker','inspect','mail07cr-identity-vm']))[0];assert s['Config']['Labels']['org.drumee.qualification']=='mail07cr' and s['NetworkSettings']['Networks']=={}
ref=pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C/production-20261208/dossier/production';rows={}
for name in ['backup','monitor']:
 b=(ref/(name+'.py')).read_bytes();p=r/'inputs'/(name+'.original.py');p.write_bytes(b);p.chmod(0o600);rows[name]=hashlib.sha256(b).hexdigest();(r/'work/vm'/(name+'.original.py')).write_bytes(b)
 subprocess.run(['docker','exec','-u','0','mail07cr-identity-vm','scp','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-P','2222','/vm/'+name+'.original.py','lab@127.0.0.1:/home/lab/'+name+'.original.py'],check=True)
assert rows['backup']=='0a89947ae8e51857911f45ac6507f79db37a5d236d59d0cabc2020e3cd7a9073'
(r/'evidence/operational-reference-sources.json').write_text(json.dumps(rows,indent=2));print(json.dumps(rows))
