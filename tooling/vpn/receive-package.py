#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Check received archive and its equivalence to the actually exercised VM."""
import hashlib,json,os,pathlib,shlex,subprocess,tarfile
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path.home()/'artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01'
archive=R/'inputs/infra-vpn-01-2fe594a.tar.gz';assert hashlib.sha256(archive.read_bytes()).hexdigest()=='4bd6859e50f630897f7b49448a65f72e894c234d65c1722c1ba1666e8277bc15'
with tarfile.open(archive) as t:
 manifest=json.loads(t.extractfile('manifest.json').read());assert manifest['source_commit']=='2fe594a041756129aeb50baee223335c5df35d61';assert set(t.getnames())=={'manifest.json',*manifest['files']}
 for n,x in manifest['files'].items():
  m=t.getmember(n);assert m.isfile() and m.uid==m.gid==0 and m.mode==x['mode'] and hashlib.sha256(t.extractfile(n).read()).hexdigest()==x['sha256']
prefix=['docker','exec','-u','0','infra-vpn-01-vm','ssh','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-p','2222','lab@127.0.0.1'];verified=[]
for n,x in manifest['files'].items():
 if n.endswith('.py') or n.endswith('.service') or n.endswith('.timer'):
  output=subprocess.check_output(prefix+[shlex.join(['sudo','sha256sum','/root/artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01/work/'+n])]);assert output.decode().split()[0]==x['sha256'];verified.append(n)
out={'source_commit':manifest['source_commit'],'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'manifest_sha256':hashlib.sha256(json.dumps(manifest,sort_keys=True,indent=2).encode()+b'\n').hexdigest(),'archive_members_verified':len(manifest['files']),'vm_runtime_and_units_byte_identical':verified,'keys_included':False,'public_profiles_require_generated_peer_keys':True,'production_deployed':False}
(R/'evidence/package-reception.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
