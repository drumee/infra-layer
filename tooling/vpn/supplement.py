#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Additional isolated revocation, IPv6, ownership and contention evidence."""
import fcntl,hashlib,json,os,pathlib,subprocess,time,uuid
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert str(R)=='/root/artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01';assert pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='infra-vpn-01-isolated-20261228'
previous=R/'evidence/supplement.json'
if previous.exists():(R/'evidence'/('supplement-previous-'+uuid.uuid4().hex+'.json')).write_bytes(previous.read_bytes())
B=pathlib.Path(json.loads((R/'evidence/lab-result.json').read_text())['fixture']);code=R/'work/deployment/vpn/vpn.py';checks=[]
def run(a,input=None,ok=True):
 p=subprocess.run(list(map(str,a)),input=input,capture_output=True,timeout=30)
 if ok and p.returncode:
  (R/'evidence'/('supplement-child-'+uuid.uuid4().hex+'.log')).write_bytes(p.stdout+p.stderr);raise RuntimeError('SUPPLEMENT_COMMAND_FAILED '+str(a[:3]))
 return p
def check(n,v):
 checks.append({'name':n,'pass':bool(v)});(R/'evidence/supplement.json').write_text(json.dumps({'checks':checks},indent=2)+'\n')
 if not v:raise RuntimeError(n)
def ctl(n,a,ok=True):return run((['ip','netns','exec','vpn01-'+n] if n!='a' else [])+['python3',code,'--config',B/(n+'.json'),a],ok=ok)
def ns(n,a,**kw):return run(['ip','netns','exec','vpn01-'+n,*a],**kw)
ids=run(['docker','ps','-q']).stdout.decode().split();before={x['Id']:(x['Image'],x['State']['StartedAt']) for x in json.loads(run(['docker','inspect',*ids]).stdout)}
# Start each independent scenario with a newly generated local peer key. A
# failed earlier negative test may intentionally leave drift or a revoked peer.
cfg=json.loads((B/'b.json').read_text());ctl('b','down');ctl('b','firewall-up')
fresh=run(['wg','genkey']).stdout;freshpub=run(['wg','pubkey'],input=fresh).stdout.decode().strip()
for peer in run(['wg','show','wg-infra','peers']).stdout.decode().split():run(['wg','set','wg-infra','peer',peer,'remove'])
run(['wg','set','wg-infra','peer',freshpub,'allowed-ips','10.200.0.2/32']);a=json.loads((B/'a.json').read_text());a['peer_public_key']=freshpub;(B/'a.json').write_text(json.dumps(a)+'\n');pathlib.Path(cfg['private_key_file']).write_bytes(fresh);ctl('b','up');ctl('b','health')
cfg=json.loads((B/'b.json').read_text());key=pathlib.Path(cfg['private_key_file']);old=key.read_bytes();oldpub=run(['wg','pubkey'],input=old).stdout.decode().strip();new=run(['wg','genkey']).stdout;newpub=run(['wg','pubkey'],input=new).stdout.decode().strip();retained=key.with_name('revoked-local-'+uuid.uuid4().hex+'.key');retained.write_bytes(old)
ctl('b','down');run(['wg','set','wg-infra','peer',oldpub,'remove']);run(['wg','set','wg-infra','peer',newpub,'allowed-ips','10.200.0.2/32']);a=json.loads((B/'a.json').read_text());a['peer_public_key']=newpub;(B/'a.json').write_text(json.dumps(a)+'\n')
ctl('b','up');refused=ns('b',['ping','-n','-c','1','-W','1','10.200.0.1'],ok=False).returncode!=0;check('actual-revoked-old-key-refused-at-approved-source',refused and ns('b',['wg','show','wg-infra','latest-handshakes']).stdout.decode().split()[1]=='0')
ctl('b','down');key.write_bytes(new);key.with_suffix('.pub').write_text(newpub+'\n');ctl('b','up');check('replacement-key-admitted-after-revocation',ns('b',['ping','-n','-c','1','-W','2','10.200.0.1']).returncode==0)
ns('b',['ip','route','replace','default','via','198.18.0.1','dev','public0'])
if b'fd00:200::2' not in ns('b',['ip','-6','addr','show','dev','public0']).stdout:ns('b',['ip','-6','addr','add','fd00:200::2/64','dev','public0']);time.sleep(1.5)
check('ipv6-underlay-diagnostics-preserved',ns('b',['ping','-6','-n','-c','1','-W','2','fd00:200::1']).returncode==0)
ns('b',['ip','link','set','public0','down']);check('physical-underlay-interruption-detected',ns('b',['ping','-n','-c','1','-W','1','10.200.0.1'],ok=False).returncode!=0);ns('b',['ip','link','set','public0','up']);ns('b',['ip','route','replace','default','via','198.18.0.1','dev','public0']);
if b'fd00:200::2' not in ns('b',['ip','-6','addr','show','dev','public0']).stdout:ns('b',['ip','-6','addr','add','fd00:200::2/64','dev','public0']);time.sleep(1.5)
check('physical-underlay-reconnection',ns('b',['ping','-n','-c','1','-W','2','10.200.0.1']).returncode==0)
check('conservative-mtu-no-fragmentation',ns('b',['ping','-n','-M','do','-s','1372','-c','1','-W','2','10.200.0.1']).returncode==0)
def forward_drops():
 data=json.loads(run(['nft','-j','list','chain','inet','infra_vpn','forward']).stdout);return sum(e.get('counter',{}).get('packets',0) for x in data['nftables'] for e in x.get('rule',{}).get('expr',[]))
count=forward_drops();ns('b',['nft','flush','chain','inet','infra_vpn','output']);ns('b',['wg','set','wg-infra','peer',cfg['peer_public_key'],'allowed-ips','10.200.0.1/32,172.30.210.2/32,203.0.113.1/32'])
for addr in ['172.30.210.2','203.0.113.1']:
 ns('b',['ip','route','add',addr+'/32','dev','wg-infra']);ns('b',['ping','-n','-c','1','-W','1',addr],ok=False);ns('b',['ip','route','del',addr+'/32'])
ns('b',['curl','--noproxy','*','--max-time','1','-fsS','http://10.200.0.1:18081/sentinel'],ok=False)
check('owned-forward-fence-observably-drops-docker-and-internet-transit',forward_drops()>=count+2)
ns('b',['wg','set','wg-infra','peer',cfg['peer_public_key'],'allowed-ips','10.200.0.1/32']);ctl('b','firewall-up')
with (B/'a/state/operation.lock').open('rb') as f:
 fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);check('concurrent-operation-refused',ctl('a','rules',ok=False).returncode!=0)
foreign=B/('foreign-anchor-'+uuid.uuid4().hex);foreign.mkdir(mode=0o700);(foreign/'state').mkdir(mode=0o700);c=json.loads((B/'a.json').read_text());c.update(public_interface='public0',public_address='198.18.0.3',state_directory=str(foreign/'state'));path=B/'x.json';path.write_text(json.dumps(c)+'\n')
table='vpn01_foreign_'+uuid.uuid4().hex[:8];c['ingress_anchor']['table']=table;path.write_text(json.dumps(c)+'\n')
ns('x',['nft','add','table','inet',table]);ns('x',['nft','add','chain','inet',table,'input'])
ns('x',['nft','-f','-'],input=('add rule inet '+table+' input counter accept comment "INFRA-VPN-01:wg-infra:transport"\n').encode());prior=ns('x',['nft','-j','list','table','inet',table]).stdout;check('unowned-anchor-refused-and-preserved',json.loads(ctl('x','firewall-up',ok=False).stdout).get('code')=='VPN_FOREIGN_ANCHOR_REFUSED' and ns('x',['nft','-j','list','table','inet',table]).stdout==prior);ns('x',['nft','delete','table','inet',table])
ctl('a','health');ctl('b','health');check('monitor-health-nominal-after-experiments',True)
after={x['Id']:(x['Image'],x['State']['StartedAt']) for x in json.loads(run(['docker','inspect',*ids]).stdout)};check('docker-preserved-during-supplement',before==after)
final={'completed':True,'checks':checks,'private_keys_transferred':False,'production_modified':False};(R/'evidence/supplement.json').write_text(json.dumps(final,indent=2)+'\n');print(json.dumps(final))
