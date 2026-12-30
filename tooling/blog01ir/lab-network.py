#!/usr/bin/env python3
"""Owned lab namespace + real WireGuard + unprivileged byte connectors."""
import datetime,hashlib,json,os,pathlib,pwd,shutil,subprocess,time
os.umask(0o077)
G=pathlib.Path('/home/lab/artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01');S=G/'work/src'
assert os.geteuid()==0 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
R=pathlib.Path('/var/lib/blog01ir-lab');E=G/'evidence';checks=[]
def call(a,ok=True):
 p=subprocess.run(list(map(str,a)),capture_output=True,timeout=60)
 if ok and p.returncode:
  f=E/('network-failure-'+str(time.time_ns())+'.log');f.write_bytes(p.stdout+p.stderr);os.chown(f,1000,1000);raise RuntimeError('LAB_COMMAND_FAILED '+str(a[:3]))
 return p.stdout.decode()
def save():
 p=E/'network.json';p.write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'production_modified':False},indent=2));os.chown(p,1000,1000)
def check(n,v):
 checks.append({'name':n,'pass':bool(v)});save();print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
def put(p,b,mode=0o600):
 p=pathlib.Path(p);p.write_text(b if isinstance(b,str) else json.dumps(b,indent=2));p.chmod(mode)
if any(x in __import__('sys').argv for x in ['--resume-firewall','--resume-connectors']):
 assert R.is_dir() and (R/'neighbours.json').is_file()
 bp=['ip','netns','exec','blog01ir-b'];runtime=S/'deployment/blog01ir/vpn.py';configs={}
 for role in ['a','b']:
  f=R/role/'peer.json';c=json.loads(f.read_text());assert c['interface']=='wg-ir' and c['smtp_flow']['owner_uid']==23101
  configs[role]=(c,f,None)
else:
 assert not R.exists(),'OWNED_NETWORK_ALREADY_EXISTS: close/review before a fresh attempt'
 R.mkdir(mode=0o700)
 ids=call(['docker','ps','-aq']).split();before=json.loads(call(['docker','inspect',*ids]))
 put(R/'neighbours.json',[{'id':x['Id'],'image':x['Image'],'started':x['State']['StartedAt'],'name':x['Name']} for x in before])
 put(R/'defaults.json',json.loads(call(['ip','-j','route','show','default'])))
 put(R/'forwarding.txt',call(['sysctl','net.ipv4.ip_forward','net.ipv6.conf.all.forwarding']))
 for uid,name in [(23100,'blog01ir-link'),(23101,'blog01ir-host')]:
  try:pwd.getpwuid(uid);raise RuntimeError('UID_COLLISION')
  except KeyError:pass
  call(['groupadd','--gid',str(uid),name]);call(['useradd','--system','--uid',str(uid),'--gid',str(uid),'--no-create-home','--shell','/usr/sbin/nologin',name])
 for p,mode in [('/etc/blog01ir-lab',0o700),('/etc/ghost-smtp',0o755),('/usr/local/lib/ghost-smtp',0o755)]:pathlib.Path(p).mkdir(mode=mode);pathlib.Path(p).chmod(mode)
 shutil.copyfile(S/'deployment/blog01ir/connector.py','/usr/local/lib/ghost-smtp/connector.py');pathlib.Path('/usr/local/lib/ghost-smtp/connector.py').chmod(0o755)
 call(['ip','netns','add','blog01ir-b']);call(['ip','link','add','ir-a','type','veth','peer','name','ir-b']);call(['ip','link','set','ir-b','netns','blog01ir-b'])
 call(['ip','address','add','192.0.2.1/32','dev','ir-a']);call(['ip','link','set','ir-a','up']);call(['ip','route','add','192.0.2.2/32','dev','ir-a'])
 bp=['ip','netns','exec','blog01ir-b']
 for a in [['ip','link','set','lo','up'],['ip','address','add','192.0.2.2/32','dev','ir-b'],['ip','link','set','ir-b','up'],['ip','route','add','192.0.2.1/32','dev','ir-b'],['ip','route','add','default','via','192.0.2.1','dev','ir-b']]:call(bp+a)
 runtime=S/'deployment/blog01ir/vpn.py';configs={}
 for role in ['a','b']:
  d=R/role;d.mkdir(mode=0o700);k=pathlib.Path('/etc/blog01ir-lab')/role;k.mkdir(mode=0o700)
  c={'contract':'infra-vpn/1','interface':'wg-ir','role':'listener' if role=='a' else 'initiator','address':'10.200.0.1/32' if role=='a' else '10.200.0.2/32','peer_address':'10.200.0.2/32' if role=='a' else '10.200.0.1/32','public_interface':'ir-'+role,'public_address':'192.0.2.1' if role=='a' else '192.0.2.2','peer_public_address':'192.0.2.2' if role=='a' else '192.0.2.1','listen_port':51820 if role=='a' else 51821,'peer_port':51821 if role=='a' else 51820,'endpoint':None if role=='a' else '192.0.2.1:51820','peer_public_key':None,'private_key_file':str(k/'private.key'),'state_directory':str(d),'ingress_anchor':{'family':'inet','table':'ir_guard','chain':'input'} if role=='a' else None,'keepalive':0 if role=='a' else 25,'smtp_flow':{'contract':'infra-vpn.smtp-flow/1','owner_uid':23101,'port':1588}}
  if role=='a':
   backend=json.loads(call(['docker','inspect','blog01ir-native-20261230-postfix-1']))[0]['NetworkSettings']['Networks']['blog01ir-native-20261230-edge']['IPAddress'];dev=json.loads(call(['ip','-j','route','get',backend]))[0]['dev'];c['smtp_flow'].update(backend_address=backend,backend_interface=dev)
  f=d/'peer.json';put(f,c);v=json.loads(call(['python3',runtime,'--config',f,'keygen']));configs[role]=(c,f,v)
 for role,other in [('a','b'),('b','a')]:
  c,f,_=configs[role];c['peer_public_key']=configs[other][2]['public_key'];put(f,c)
if '--resume-connectors' not in __import__('sys').argv:
 rules='table inet ir_guard {\n chain input {\n type filter hook input priority -50; policy accept;\n ip protocol icmp accept\n iifname \"wg-ir\" counter drop\n }\n}\n'
 subprocess.run(['nft','-f','-'],input=rules.encode(),check=True)
 for role in ['a','b']:
  pre=[] if role=='a' else bp
  for action in ['firewall-up','up']:call(pre+['python3',runtime,'--config',configs[role][1],action])
check('wireguard-real-handshake',json.loads(call(bp+['python3',runtime,'--config',configs['b'][1],'health']))['ok'])
check('diagnostic-both-directions',json.loads(call(['python3',runtime,'--config',configs['a'][1],'health']))['ok'])
for p in ['/etc/ghost-smtp','/usr/local/lib/ghost-smtp']:pathlib.Path(p).chmod(0o755)
control=json.loads(call(['docker','inspect','blog01ir-native-20261230-postfix-1']))[0]['NetworkSettings']['Networks']['blog01ir-native-20261230-edge']['IPAddress']
client={'contract':'infra-smtp-connector/1','role':'client','uid':23101,'link_uid':23100,'local_ip':'10.200.0.2','peer_ip':'10.200.0.1','upstream_ip':'10.200.0.1','upstream_port':1588}
server={**client,'role':'server','local_ip':'10.200.0.1','peer_ip':'10.200.0.2','upstream_ip':control,'upstream_port':587}
put('/etc/ghost-smtp/client.json',client,0o644);put('/etc/ghost-smtp/server.json',server,0o644)
for role in ['client','server']:
 s=(S/('deployment/blog01ir/ghost-smtp-'+role+'.service')).read_text()
 if role=='client':s=s.replace('[Service]','[Service]\nNetworkNamespacePath=/run/netns/blog01ir-b')
 put('/etc/systemd/system/blog01ir-lab-'+role+'.service',s,0o644)
call(['systemd-analyze','verify','/etc/systemd/system/blog01ir-lab-client.service','/etc/systemd/system/blog01ir-lab-server.service'])
call(['systemctl','daemon-reload']);call(['systemctl','start','blog01ir-lab-server.service','blog01ir-lab-client.service'])
for _ in range(40):
 if pathlib.Path('/run/ghost-smtp/upstream.sock').exists():break
 time.sleep(.1)
check('owned-uds-mode-and-owner',pathlib.Path('/run/ghost-smtp/upstream.sock').stat().st_uid==23101 and pathlib.Path('/run/ghost-smtp/upstream.sock').stat().st_mode&0o777==0o660)
node='sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36'
call(['docker','run','-d','--name','blog01ir-ghost-sim','--label','org.drumee.qualification=blog01ir','--network','none','--user','1000:1000','--cap-drop','ALL','--security-opt','no-new-privileges','--memory','128m','--pids-limit','32','--mount','type=bind,source='+str(G/'work/nodemailer')+',target=/modules,readonly','--mount','type=bind,source='+str(G/'work/native/keys')+',target=/keys,readonly','--mount','type=bind,source='+str(S/'tooling/blog01ir')+',target=/lab,readonly','--entrypoint','node',node,'-e','setInterval(()=>{},1000)'])
call(['docker','run','-d','--name','blog01ir-smtp-link','--label','org.drumee.qualification=blog01ir','--network','container:blog01ir-ghost-sim','--user','23100:23100','--cap-drop','ALL','--security-opt','no-new-privileges','--read-only','--memory','64m','--pids-limit','32','--mount','type=bind,source=/run/ghost-smtp,target=/run/ghost-smtp,readonly','--mount','type=bind,source='+str(S/'deployment/blog01ir/loopback.cjs')+',target=/loopback.cjs,readonly','--entrypoint','node',node,'/loopback.cjs'])
time.sleep(.4)
check('sidecar-running-without-publications',json.loads(call(['docker','inspect','blog01ir-smtp-link']))[0]['State']['Running'])
check('defaults-preserved',json.loads(call(['ip','-j','route','show','default']))==json.loads((R/'defaults.json').read_text()))
check('forwarding-not-changed',call(['sysctl','net.ipv4.ip_forward','net.ipv6.conf.all.forwarding'])==(R/'forwarding.txt').read_text())
put(R/'context.json',{'g':str(G),'runtime':str(runtime),'config_a':str(configs['a'][1]),'config_b':str(configs['b'][1]),'server_upstream':control})
print(json.dumps({'status':'PASS_NETWORK_SETUP','production_modified':False}))
