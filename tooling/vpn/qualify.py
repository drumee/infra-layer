#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Real WireGuard/netfilter/Docker qualification in the single owned VM."""
import base64,datetime,hashlib,importlib.util,json,os,pathlib,subprocess,sys,time,uuid
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert str(R)=='/root/artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01';assert os.getuid()==0 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='infra-vpn-01-isolated-20261228'
S=R/'work';BASE=S/('fixture-'+uuid.uuid4().hex);BASE.mkdir(mode=0o700);code=S/'deployment/vpn/vpn.py';checks=[];attempt=uuid.uuid4().hex;procs=[]
def save():
 p=R/'evidence'/('qualification-'+attempt+'.json');p.write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks},indent=2)+'\n')
def check(n,v,detail=None):
 checks.append({'name':n,'pass':bool(v),'detail':detail});save();print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
def run(a,ok=True,input=None):
 p=subprocess.run(list(map(str,a)),input=input,capture_output=True,timeout=60)
 if ok and p.returncode:
  (R/'evidence'/('child-'+uuid.uuid4().hex+'.log')).write_bytes(p.stdout+p.stderr);raise RuntimeError('LAB_CHILD_FAILED '+str(a[:3]))
 return p
def ns(n,a,**kw):return run((['ip','netns','exec','vpn01-'+n] if n!='a' else [])+list(a),**kw)
def ctl(n,action,ok=True):return ns(n,['python3','-I','-B',code,'--config',BASE/(n+'.json'),action],ok=ok)
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n');p.chmod(0o600)
def routes(n):return ns(n,['ip','-j','route','show','default']).stdout
def rules(n):return ns(n,['ip','-j','rule','show']).stdout
def ping(n,target):return ns(n,['ping','-n','-c','1','-W','1',target],ok=False).returncode==0
def docker_state():
 ids=run(['docker','ps','-aq']).stdout.decode().split();return {x['Id']:(x['Image'],x['State']['StartedAt'],x['State']['Running']) for x in json.loads(run(['docker','inspect',*ids]).stdout)} if ids else {}
def profile(n):
 d=BASE/n;d.mkdir(mode=0o700);(d/'keys').mkdir(mode=0o700);(d/'state').mkdir(mode=0o700)
 return {'contract':'infra-vpn/1','interface':'wg-infra','role':'listener' if n=='a' else 'initiator','address':'10.200.0.'+('1' if n=='a' else '2')+'/32','peer_address':'10.200.0.'+('2' if n=='a' else '1')+'/32','public_interface':'vpn01-pub' if n=='a' else 'public0','public_address':'198.18.0.'+('1' if n=='a' else '2'),'peer_public_address':'198.18.0.'+('2' if n=='a' else '1'),'listen_port':51820 if n=='a' else 51821,'peer_port':51821 if n=='a' else 51820,'endpoint':None if n=='a' else '198.18.0.1:51820','peer_public_key':None,'private_key_file':str(d/'keys/private.key'),'state_directory':str(d/'state'),'ingress_anchor':{'family':'inet','table':'vpn01_legacy','chain':'input'} if n=='a' else None,'keepalive':0 if n=='a' else 25}
run(['python3',S/'tooling/vpn/fixture.py','up'])
run(['docker','network','create','--subnet','172.30.210.0/24','--label','org.drumee.qualification=infra-vpn-01','vpn01-docker'])
run(['docker','run','-d','--name','vpn01-sentinel','--restart','unless-stopped','--network','vpn01-docker','-p','18081:8080','debian:trixie-slim','sleep','infinity'])
WWW=BASE/'www';WWW.mkdir();(WWW/'sentinel').write_text('isolated infrastructure fixture\n')
pid=json.loads(run(['docker','inspect','vpn01-sentinel']).stdout)[0]['State']['Pid'];procs.append(subprocess.Popen(['nsenter','-t',str(pid),'-n','python3','-m','http.server','8080','--bind','0.0.0.0','--directory',str(WWW)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
time.sleep(1);before=docker_state();networks=run(['docker','network','ls','--no-trunc']).stdout;default={n:routes(n) for n in ['a','b']};policy={n:rules(n) for n in ['a','b']};forward=run(['sysctl','net.ipv4.ip_forward','net.ipv6.conf.all.forwarding']).stdout
configs={n:profile(n) for n in ['a','b']}
pub={}
for n,c in configs.items():
 write(BASE/(n+'.json'),c);pub[n]=json.loads(ctl(n,'keygen').stdout)['public_key']
for n,c in configs.items():c['peer_public_key']=pub['b' if n=='a' else 'a'];write(BASE/(n+'.json'),c)
check('locally-generated-independent-keys',pub['a']!=pub['b'] and all((BASE/n/'keys/private.key').stat().st_mode&0o777==0o600 for n in ['a','b']))
bad=dict(configs['b']);bad['peer_address']='0.0.0.0/0';write(BASE/'b.json',bad)
check('default-allowed-ip-schema-refused',ctl('b','rules',ok=False).returncode!=0);write(BASE/'b.json',configs['b'])
ns('b',['nft','add','table','inet','infra_vpn'])
check('unowned-firewall-table-refused',ctl('b','firewall-up',ok=False).returncode!=0);ns('b',['nft','delete','table','inet','infra_vpn'])
check('key-generation-does-not-overwrite',ctl('b','keygen',ok=False).returncode!=0)
for n in ['a','b']:ctl(n,'firewall-up')
f=BASE/'b/keys/private.key';f.chmod(0o644);check('unsafe-private-key-mode-refused',ctl('b','up',ok=False).returncode!=0);f.chmod(0o600)
for n in ['a','b']:ctl(n,'up')
check('b-initiates-and-bidirectional-ping',ping('b','10.200.0.1') and ping('a','10.200.0.2'))
for n in ['a','b']:check('health-'+n,ctl(n,'health').returncode==0)
check('exact-peer-routes',all(json.loads(ns(n,['ip','-j','route','get',configs[n]['peer_address'].split('/')[0]]).stdout)[0]['dev']=='wg-infra' for n in ['a','b']))
check('default-routes-and-rules-unchanged',all(routes(n)==default[n] and rules(n)==policy[n] for n in ['a','b']))
check('forwarding-not-modified',run(['sysctl','net.ipv4.ip_forward','net.ipv6.conf.all.forwarding']).stdout==forward)
check('docker-public-path-preserved',ns('b',['curl','--noproxy','*','--max-time','3','-fsS','http://198.18.0.1:18081/sentinel']).stdout==b'isolated infrastructure fixture\n')
ns('b',['nft','flush','chain','inet','infra_vpn','output']);check('firewall-drift-detected',ctl('b','health',ok=False).returncode!=0)
check('docker-dnat-private-path-blocked',ns('b',['curl','--noproxy','*','--max-time','2','-fsS','http://10.200.0.1:18081/sentinel'],ok=False).returncode!=0)
for port in [22,25,465,587,993,2368,3306,6379,18081]:
 check('application-port-blocked-'+str(port),ns('b',['python3','-c',f'import socket;s=socket.socket();s.settimeout(.2);raise SystemExit(0 if s.connect_ex(("10.200.0.1",{port}))==0 else 1)'],ok=False).returncode!=0)
ctl('b','firewall-up')
# Capture the outer data path: a known ICMP pattern must not appear in the UDP
# capture. This is interoperability evidence, not cryptographic security research.
pcap=R/'evidence'/('outer-wireguard-'+attempt+'.pcap');cap=subprocess.Popen(['tcpdump','-Z','root','--immediate-mode','-U','-i','vpn01-pub','-w',str(pcap),'udp','and','(','port','51820','or','port','51821',')'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.4)
ns('b',['ping','-n','-c','3','-i','.2','-W','2','-p','5155414c494649434154494f4e','10.200.0.1']);time.sleep(1.2);cap.terminate();cap.wait(timeout=10)
check('outer-wireguard-capture-no-plaintext-marker',pcap.stat().st_size>100 and bytes.fromhex('5155414c494649434154494f4e') not in pcap.read_bytes())
# The unapproved public source cannot elicit a handshake, even with its own
# normally generated WireGuard key. No attack on protocol cryptography is used.
xkey=BASE/'rogue.key';xkey.write_bytes(run(['wg','genkey']).stdout);xkey.chmod(0o600);ns('x',['ip','link','add','wg-rogue','type','wireguard']);ns('x',['ip','addr','add','10.200.0.3/32','dev','wg-rogue']);ns('x',['wg','set','wg-rogue','private-key',xkey,'peer',pub['a'],'endpoint','198.18.0.1:51820','allowed-ips','10.200.0.1/32']);ns('x',['ip','link','set','wg-rogue','up']);ns('x',['ip','route','add','10.200.0.1/32','dev','wg-rogue']);ping('x','10.200.0.1');check('unapproved-source-peer-rejected',ns('x',['wg','show','wg-rogue','latest-handshakes']).stdout.decode().split()[1]=='0')
# Valid source address with the wrong key must also fail cryptographic admission.
ctl('b','down');original=BASE/'b/keys/private.key';saved=original.read_bytes();original.write_bytes(xkey.read_bytes());ctl('b','up');check('unapproved-key-at-approved-source-rejected',not ping('b','10.200.0.1'));ctl('b','down');original.write_bytes(saved);ctl('b','up');check('authorized-key-recovery',ping('b','10.200.0.1'))
# Deliberately expand the LAB sender's routing to exercise receiver transit
# filtering. This is never accepted by the delivered configuration schema.
ns('b',['nft','flush','chain','inet','infra_vpn','output']);ns('b',['wg','set','wg-infra','peer',pub['a'],'allowed-ips','10.200.0.1/32,172.30.210.0/24,203.0.113.1/32']);ns('b',['ip','route','add','172.30.210.0/24','dev','wg-infra']);ns('b',['ip','route','add','203.0.113.1/32','dev','wg-infra']);check('third-network-and-internet-transit-blocked',not ping('b','172.30.210.1') and not ping('b','203.0.113.1'));ns('b',['wg','set','wg-infra','peer',pub['a'],'allowed-ips','10.200.0.1/32']);ns('b',['ip','route','del','172.30.210.0/24']);ns('b',['ip','route','del','203.0.113.1/32'])
ctl('b','firewall-up')
check('ipv6-not-in-allowed-ips',b'::' not in ns('b',['wg','show','wg-infra','allowed-ips']).stdout)
timeouts=['net.netfilter.nf_conntrack_udp_timeout','net.netfilter.nf_conntrack_udp_timeout_stream']
root_timeouts=run(['sysctl',*timeouts]).stdout
old_timeouts=[ns('b',['sysctl','-n',k]).stdout.strip().decode() for k in timeouts]
for k in timeouts:ns('b',['sysctl','-w',k+'=3'])
check('idle-test-timeouts-are-namespace-local',run(['sysctl',*timeouts]).stdout==root_timeouts)
ns('b',['wg','set','wg-infra','peer',pub['a'],'persistent-keepalive','0']);ping('b','10.200.0.1');time.sleep(6)
check('idle-established-only-client-needs-refresh',not ping('a','10.200.0.2'))
ping('b','10.200.0.1');ns('b',['wg','set','wg-infra','peer',pub['a'],'persistent-keepalive','1']);time.sleep(6)
check('keepalive-preserves-stateful-return-path',ping('a','10.200.0.2'))
for k,v in zip(timeouts,old_timeouts):ns('b',['sysctl','-w',k+'='+v])
ns('b',['wg','set','wg-infra','peer',pub['a'],'persistent-keepalive','25'])
ctl('b','down');check('down-killswitch-no-public-fallback',not ping('b','10.200.0.1'));ctl('b','up');check('independent-restart-reconnects',ping('b','10.200.0.1'))
old_public=pub['b'];ctl('b','down');old=original.read_bytes();newkey=run(['wg','genkey']).stdout;newpub=run(['wg','pubkey'],input=newkey).stdout.decode().strip();original.write_bytes(newkey);configs['a']['peer_public_key']=newpub;write(BASE/'a.json',configs['a']);ns('a',['wg','set','wg-infra','peer',old_public,'remove']);check('revoked-key-not-listed',old_public.encode() not in ns('a',['wg','show','wg-infra','peers']).stdout);ns('a',['wg','set','wg-infra','peer',newpub,'allowed-ips','10.200.0.2/32']);ctl('b','up');check('rotated-key-admitted',ping('b','10.200.0.1'))
check('docker-containers-and-networks-unchanged',docker_state()==before and run(['docker','network','ls','--no-trunc']).stdout==networks)
for n in ['b','a']:ctl(n,'down');ctl(n,'firewall-down')
check('rollback-removes-only-owned-networking',all(ns(n,['ip','link','show','wg-infra'],ok=False).returncode!=0 and ns(n,['nft','list','table','inet','infra_vpn'],ok=False).returncode!=0 for n in ['a','b']) and docker_state()==before)
check('rollback-default-routes-and-rules',all(routes(n)==default[n] and rules(n)==policy[n] for n in ['a','b']))
# Reinstall exact candidate and actual systemd units for persistence/independence.
for n in ['a','b']:ctl(n,'firewall-up')
for path in (S/'deployment/vpn').glob('*.service'):
 text=path.read_text().replace('/var/lib/infra-vpn',str(BASE/'a/state')).replace('/usr/local/lib/infra-vpn/vpn.py',str(code)+' --config '+str(BASE/'a.json'));(pathlib.Path('/etc/systemd/system')/path.name).write_text(text)
path=S/'deployment/vpn/infra-vpn-health.timer';(pathlib.Path('/etc/systemd/system')/path.name).write_bytes(path.read_bytes());run(['chmod','+x',code]);run(['systemd-analyze','verify',*map(str,pathlib.Path('/etc/systemd/system').glob('infra-vpn*.service'))]);run(['systemctl','daemon-reload']);run(['systemctl','enable','--now','infra-vpn.service','infra-vpn-health.timer']);ctl('b','up');check('actual-systemd-health',run(['systemctl','start','infra-vpn-health.service']).returncode==0)
run(['systemctl','restart','infra-vpn.service']);restart_at=time.monotonic();reconnected=False
for _ in range(90):
 if ping('b','10.200.0.1'):reconnected=True;break
 time.sleep(1)
check('systemd-restart-keeps-docker',reconnected and docker_state()==before,{'reconnect_seconds':time.monotonic()-restart_at})
for p in procs:p.terminate();p.wait(timeout=10)
write(R/'evidence/lab-result.json',{'checks':checks,'fixture':str(BASE),'candidate_sha256':hashlib.sha256(code.read_bytes()).hexdigest(),'production_modified':False,'real_vm_reboot_observed':False,'wireguard_version':run(['wg','--version']).stdout.decode().strip(),'docker_version':run(['docker','version','--format','{{.Server.Version}}']).stdout.decode().strip()})
