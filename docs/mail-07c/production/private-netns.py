#!/usr/bin/python3
"""Own one stateless, unprivileged network holder for systemd's TCP proxy."""
import json,os,pathlib,subprocess,sys
NAME='infra-mail-private-client';IMAGE='sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36';OWNER='infra-mail-private-client';ROOT=pathlib.Path('/run/infra-mail-private-client');NS=ROOT/'netns';STATE=ROOT/'state.json'
def call(args,check=True):return subprocess.run(args,capture_output=True,text=True,timeout=30,check=check)
def inspect():
 p=call(['docker','inspect',NAME],False)
 if p.returncode:return None
 v=json.loads(p.stdout)[0]
 assert v['Config']['Labels'].get('org.drumee.private-client.owner')==OWNER and v['Image']==IMAGE
 assert not v['Mounts'] and not v['HostConfig'].get('PortBindings') and v['HostConfig']['ReadonlyRootfs'] and v['HostConfig']['CapDrop']==['ALL']
 assert set(v['NetworkSettings']['Networks'])=={'infra-mail-pilot-edge'}
 return v
mode=sys.argv[1]
if mode=='start':
 ROOT.mkdir(mode=0o700,exist_ok=True)
 c=inspect()
 if c is None:
  call(['docker','run','-d','--name',NAME,'--restart=no','--network','infra-mail-pilot-edge','--ip','10.77.7.10','--read-only','--cap-drop','ALL','--security-opt','no-new-privileges:true','--memory','64m','--cpus','0.1','--pids-limit','32','--user','1000:1000','--label','org.drumee.private-client.owner='+OWNER,'--entrypoint','node',IMAGE,'-e','setInterval(()=>{},3600000)']);c=inspect()
 if not c['State']['Running']:call(['docker','start',NAME]);c=inspect()
 assert c['State']['Running'] and c['NetworkSettings']['Networks']['infra-mail-pilot-edge']['IPAddress']=='10.77.7.10'
 source=pathlib.Path('/proc')/str(c['State']['Pid'])/'ns/net'
 assert not NS.is_symlink()
 if not NS.exists():NS.touch(mode=0o600,exist_ok=False)
 if not os.path.ismount(NS):call(['mount','--bind',str(source),str(NS)])
 assert (NS.stat().st_dev,NS.stat().st_ino)==(source.stat().st_dev,source.stat().st_ino)
 STATE.write_text(json.dumps({'container_id':c['Id'],'namespace_dev':NS.stat().st_dev,'namespace_ino':NS.stat().st_ino,'source_address':'10.77.7.10'}));STATE.chmod(0o600)
 print(json.dumps({'network_holder_ready':True,'source_address':'10.77.7.10','new_image':False,'mail_data_mounted':False}))
elif mode=='stop':
 c=inspect()
 if os.path.ismount(NS):
  old=json.loads(STATE.read_text());assert (NS.stat().st_dev,NS.stat().st_ino)==(old['namespace_dev'],old['namespace_ino']);call(['umount',str(NS)])
 if c:
  if c['State']['Running']:call(['docker','stop','--time','5',NAME])
  call(['docker','rm',NAME])
else:raise SystemExit(2)
