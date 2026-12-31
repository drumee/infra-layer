#!/usr/bin/env python3
"""Owned lab namespace + real WireGuard + unprivileged byte connectors."""
import datetime,hashlib,json,os,pathlib,pwd,shutil,subprocess,time
os.umask(0o077)
G=pathlib.Path('/home/lab/artifacts/infra-layer/MAIL-08/candidate-20261230-01');S=G/'work/infra'
assert os.geteuid()==0 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
R=pathlib.Path('/var/lib/mail08-lab');E=G/'evidence';checks=[]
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
 bp=['ip','netns','exec','mail08-b'];runtime=S/'deployment/blog01ir/vpn.py';configs={}
 for role in ['a','b']:
  f=R/role/'peer.json';c=json.loads(f.read_text());assert c['interface']=='wg-m08' and c['smtp_flow']['owner_uid']==23201
  configs[role]=(c,f,None)
 if '--resume-firewall' in __import__('sys').argv:
  for role in ['b','a']:
   pre=bp if role=='b' else []
   for action in ['down','firewall-down']:call(pre+['python3',runtime,'--config',configs[role][1],action])
  for role in ['a','b']:
   c,f,_=configs[role];c['public_interface']='m8-'+role;put(f,c)
  call(['nft','delete','table','inet','m08_guard'])
else:
 assert not R.exists(),'OWNED_NETWORK_ALREADY_EXISTS: close/review before a fresh attempt'
 R.mkdir(mode=0o700)
 ids=call(['docker','ps','-aq']).split();before=json.loads(call(['docker','inspect',*ids]))
 put(R/'neighbours.json',[{'id':x['Id'],'image':x['Image'],'started':x['State']['StartedAt'],'name':x['Name']} for x in before])
 put(R/'defaults.json',json.loads(call(['ip','-j','route','show','default'])))
 put(R/'forwarding.txt',call(['sysctl','net.ipv4.ip_forward','net.ipv6.conf.all.forwarding']))
 for uid,name in [(23200,'mail08-link'),(23201,'mail08-host')]:
  try:pwd.getpwuid(uid);raise RuntimeError('UID_COLLISION')
  except KeyError:pass
  call(['groupadd','--gid',str(uid),name]);call(['useradd','--system','--uid',str(uid),'--gid',str(uid),'--no-create-home','--shell','/usr/sbin/nologin',name])
 for p,mode in [('/etc/mail08-lab',0o700),('/etc/mail08-smtp',0o755),('/usr/local/lib/mail08-smtp',0o755)]:pathlib.Path(p).mkdir(mode=mode);pathlib.Path(p).chmod(mode)
 shutil.copyfile(S/'deployment/blog01ir/connector.py','/usr/local/lib/mail08-smtp/connector.py');pathlib.Path('/usr/local/lib/mail08-smtp/connector.py').chmod(0o755)
 call(['ip','netns','add','mail08-b']);call(['ip','link','add','m8-a','type','veth','peer','name','m8-b']);call(['ip','link','set','m8-b','netns','mail08-b'])
 call(['ip','address','add','192.0.2.5/32','dev','m8-a']);call(['ip','link','set','m8-a','up']);call(['ip','route','add','192.0.2.6/32','dev','m8-a'])
 bp=['ip','netns','exec','mail08-b']
 for a in [['ip','link','set','lo','up'],['ip','address','add','192.0.2.6/32','dev','m8-b'],['ip','link','set','m8-b','up'],['ip','route','add','192.0.2.5/32','dev','m8-b'],['ip','route','add','default','via','192.0.2.5','dev','m8-b']]:call(bp+a)
 runtime=S/'deployment/blog01ir/vpn.py';configs={}
 for role in ['a','b']:
  d=R/role;d.mkdir(mode=0o700);k=pathlib.Path('/etc/mail08-lab')/role;k.mkdir(mode=0o700)
  c={'contract':'infra-vpn/1','interface':'wg-m08','role':'listener' if role=='a' else 'initiator','address':'10.200.0.1/32' if role=='a' else '10.200.0.2/32','peer_address':'10.200.0.2/32' if role=='a' else '10.200.0.1/32','public_interface':'m8-'+role,'public_address':'192.0.2.5' if role=='a' else '192.0.2.6','peer_public_address':'192.0.2.6' if role=='a' else '192.0.2.5','listen_port':51820 if role=='a' else 51821,'peer_port':51821 if role=='a' else 51820,'endpoint':None if role=='a' else '192.0.2.5:51820','peer_public_key':None,'private_key_file':str(k/'private.key'),'state_directory':str(d),'ingress_anchor':{'family':'inet','table':'m08_guard','chain':'input'} if role=='a' else None,'keepalive':0 if role=='a' else 25,'smtp_flow':{'contract':'infra-vpn.smtp-flow/1','owner_uid':23201,'port':1588}}
  if role=='a':
   backend=json.loads(call(['docker','inspect','mail08-authority-postfix-1']))[0]['NetworkSettings']['Networks']['mail08-authority-edge']['IPAddress'];dev=json.loads(call(['ip','-j','route','get',backend]))[0]['dev'];c['smtp_flow'].update(backend_address=backend,backend_interface=dev)
  f=d/'peer.json';put(f,c);v=json.loads(call(['python3',runtime,'--config',f,'keygen']));configs[role]=(c,f,v)
 for role,other in [('a','b'),('b','a')]:
  c,f,_=configs[role];c['peer_public_key']=configs[other][2]['public_key'];put(f,c)
if '--resume-connectors' not in __import__('sys').argv:
 rules='table inet m08_guard {\n chain input {\n type filter hook input priority -50; policy accept;\n ip protocol icmp accept\n iifname \"wg-m08\" counter drop\n }\n}\n'
 subprocess.run(['nft','-f','-'],input=rules.encode(),check=True)
 for role in ['a','b']:
  pre=[] if role=='a' else bp
  for action in ['firewall-up','up']:call(pre+['python3',runtime,'--config',configs[role][1],action])
check('wireguard-real-handshake',json.loads(call(bp+['python3',runtime,'--config',configs['b'][1],'health']))['ok'])
check('diagnostic-both-directions',json.loads(call(['python3',runtime,'--config',configs['a'][1],'health']))['ok'])
for p in ['/etc/mail08-smtp','/usr/local/lib/mail08-smtp']:pathlib.Path(p).chmod(0o755)
control=json.loads(call(['docker','inspect','mail08-authority-postfix-1']))[0]['NetworkSettings']['Networks']['mail08-authority-edge']['IPAddress']
client={'contract':'infra-smtp-connector/1','role':'client','uid':23201,'link_uid':23200,'local_ip':'10.200.0.2','peer_ip':'10.200.0.1','upstream_ip':'10.200.0.1','upstream_port':1588}
server={**client,'role':'server','local_ip':'10.200.0.1','peer_ip':'10.200.0.2','upstream_ip':control,'upstream_port':587}
put('/etc/mail08-smtp/client.json',client,0o644);put('/etc/mail08-smtp/server.json',server,0o644)
for role in ['client','server']:
 s=(S/('deployment/blog01ir/ghost-smtp-'+role+'.service')).read_text()
 s=s.replace('23101','23201').replace('23100','23200').replace('/etc/ghost-smtp','/etc/mail08-smtp').replace('/usr/local/lib/ghost-smtp','/usr/local/lib/mail08-smtp').replace('RuntimeDirectory=ghost-smtp','RuntimeDirectory=mail08-smtp').replace('ReadWritePaths=/run/ghost-smtp','ReadWritePaths=/run/mail08-smtp')
 if role=='client':s=s.replace('[Service]','[Service]\nNetworkNamespacePath=/run/netns/mail08-b\nBindPaths=/run/mail08-smtp:/run/ghost-smtp')
 put('/etc/systemd/system/mail08-lab-'+role+'.service',s,0o644)
call(['systemd-analyze','verify','/etc/systemd/system/mail08-lab-client.service','/etc/systemd/system/mail08-lab-server.service'])
call(['systemctl','daemon-reload']);call(['systemctl','start','mail08-lab-server.service','mail08-lab-client.service'])
for _ in range(40):
 if pathlib.Path('/run/mail08-smtp/upstream.sock').exists():break
 time.sleep(.1)
check('owned-uds-mode-and-owner',pathlib.Path('/run/mail08-smtp/upstream.sock').stat().st_uid==23201 and pathlib.Path('/run/mail08-smtp/upstream.sock').stat().st_mode&0o777==0o660)
print(json.dumps({'status':'PASS_MAIL08_NETWORK_SETUP','production_modified':False}))
