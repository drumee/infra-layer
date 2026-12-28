#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Final health/source/isolation/resource receipt for the owned bench."""
import datetime,hashlib,json,os,pathlib,shlex,subprocess
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert r==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01'
s=json.loads(subprocess.check_output(['docker','inspect','mail07cr-identity-vm']))[0];assert s['Config']['Labels']['org.drumee.qualification']=='mail07cr' and s['NetworkSettings']['Networks']=={} and not s['HostConfig']['PortBindings']
code=r'''import hashlib,json,os,pathlib,subprocess,sys
sys.dont_write_bytecode=True
sys.path.insert(0,'/opt/mail07cr-src/capabilities/host-identity');import engine as E
producer=pathlib.Path('/home/lab/debian/profiles/mail');lock=json.loads((producer/'infra-source-lock.json').read_text());sdk=producer/'.cache/consumer/node_modules/@drumee/infra-layer';members={str(p.relative_to(sdk)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sdk.rglob('*') if p.is_file()};assert members==lock['files']
r=pathlib.Path('/home/lab/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01/work/native-identity');cfg=json.loads((r/'config.json').read_text());prepared=json.loads((r/'service/durable/operator-state/prepared.json').read_text());receipt=json.loads(pathlib.Path(cfg['professional_activation']['file']).read_text());assert os.uname().nodename==pathlib.Path('/etc/hostname').read_text().strip()==receipt['target_hostname']=='mail-renamed-qualification'
health=json.loads(subprocess.check_output(['/usr/local/sbin/infra-mail-pilot-monitor']));assert health['critical']==health['warnings']==[]
E.System().preflight(E.profile_read('/etc/drumee-host-identity-lab.json'),'closeout-check')
mem=dict(x.split(':',1) for x in pathlib.Path('/proc/meminfo').read_text().splitlines());stat=os.statvfs(r)
print(json.dumps({'at':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'hostname_consistent':True,'legacy_preflight':True,'capsule_sha256':E.capsule_hash(),'legacy_sdk_revision':lock['revision'],'legacy_sdk_version':json.loads((sdk/'package.json').read_text())['version'],'legacy_members_checked':len(members),'legacy_source_mismatches':[],'node':subprocess.check_output(['node','--version']).decode().strip(),'docker':subprocess.check_output(['docker','version','--format','{{.Server.Version}}']).decode().strip(),'python':sys.version.split()[0],'guest_cpu_count':os.cpu_count(),'guest_mem_total_bytes':int(mem['MemTotal'].split()[0])*1024,'guest_mem_available_bytes':int(mem['MemAvailable'].split()[0])*1024,'guest_disk_available_bytes':stat.f_bavail*stat.f_frsize,'monitor':health,'provider_roles':len(prepared['compose']['services'])}))'''
a=['docker','exec','-u','0','mail07cr-identity-vm','ssh','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-p','2222','lab@127.0.0.1','sudo python3 -I -B -c '+shlex.quote(code)]
value=json.loads(subprocess.check_output(a));value['outer_vm_memory_limit_bytes']=s['HostConfig']['Memory'];value['outer_vm_cpu_limit']=s['HostConfig']['NanoCpus']/1e9;value['outer_networks']={};value['outer_public_ports']=False
created=datetime.datetime.fromisoformat(json.loads((r/'artifact-manifest.json').read_text())['created_at']);ids=subprocess.check_output(['docker','ps','-q']).decode().split();neighbors=[]
for n in json.loads(subprocess.check_output(['docker','inspect',*ids])):
 if n['Id']==s['Id']:continue
 started=datetime.datetime.fromisoformat(n['State']['StartedAt'].replace('Z','+00:00'));neighbors.append({'name':n['Name'].lstrip('/'),'running':n['State']['Running'],'started_before_run':started<created})
value['bench_neighbors']=neighbors;value['all_current_bench_neighbors_started_before_run']=all(n['started_before_run'] for n in neighbors)
(r/'evidence/final-health.json').write_text(json.dumps(value,indent=2));print(json.dumps(value,indent=2))
