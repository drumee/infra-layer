#!/usr/bin/env python3
"""Destructive scenarios confined to the owned guest and mail08 fixtures."""
import datetime,hashlib,json,os,pathlib,subprocess,time
os.umask(0o077)
G=pathlib.Path('/home/lab/artifacts/infra-layer/MAIL-08/candidate-20261230-01');S=G/'work/infra';R=pathlib.Path('/var/lib/mail08-lab')
assert os.geteuid()==0 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
report={'checks':[],'production_modified':False,'internet_messages':0}
prior=G/'evidence/isolation.json'
if prior.exists():prior.rename(G/'evidence'/('isolation-attempt-'+str(time.time_ns())+'.json'))
def run(a,ok=True):
 p=subprocess.run(list(map(str,a)),capture_output=True,timeout=60)
 if ok and p.returncode:
  f=G/'evidence'/('isolation-child-'+str(time.time_ns())+'.log');f.write_bytes(p.stdout+p.stderr);os.chown(f,1000,1000);raise RuntimeError('LAB_CHILD_FAILED '+str(a[:3]))
 return p
def check(n,v):
 report['checks'].append({'name':n,'pass':bool(v)});p=G/'evidence/isolation.json';p.write_text(json.dumps(report,indent=2));os.chown(p,1000,1000);print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
bp=['ip','netns','exec','mail08-b'];runtime=S/'deployment/blog01ir/vpn.py'
def vpn(role,action,legacy=False):
 return run((bp if role=='b' else [])+['python3','-B',S/'deployment/vpn/vpn.py' if legacy else runtime,'--config',R/role/('legacy.json' if legacy else 'peer.json'),action])
def node():
 code="const fs=require('fs'),n=require('/var/lib/ghost/current/node_modules/nodemailer');const c=JSON.parse(fs.readFileSync('/var/lib/ghost/config.production.json')).mail.options;c.auth.pass=fs.readFileSync('/run/secrets/smtp-password','utf8');n.createTransport(c).verify().then(()=>console.log(JSON.stringify({ok:true}))).catch(e=>console.log(JSON.stringify({ok:false,code:e.code})));"
 return json.loads(run(['docker','exec','mail08-ghost-ghost-1','node','-e',code]).stdout)
def ready():
 for _ in range(8):
  if node().get('ok'):return True
  time.sleep(.5)
 return False
def tcp(host,port,uid=23201,b=True):
 code="import socket,json; s=socket.socket();s.settimeout(1.2)\ntry:\n s.connect((%r,%d));print(json.dumps({'connected':True,'smtp':s.recv(256).startswith(b'220')}))\nexcept OSError:print(json.dumps({'connected':False}))\nfinally:s.close()"%(host,port)
 return json.loads(run((bp if b else [])+['setpriv','--reuid='+str(uid),'--regid='+str(uid),'--clear-groups','python3','-c',code]).stdout)
before=json.loads(run(['docker','inspect',*run(['docker','ps','-aq']).stdout.decode().split()]).stdout)
neighbors={x['Id']:(x['State']['StartedAt'],x['Image']) for x in before if not x['Name'].startswith('/mail08-')}
defaults=run(['ip','-j','route','show','default']).stdout;forward=run(['sysctl','net.ipv4.ip_forward','net.ipv6.conf.all.forwarding']).stdout
keyhash={r:hashlib.sha256(pathlib.Path('/etc/mail08-lab',r,'private.key').read_bytes()).hexdigest() for r in ['a','b']}
check('designated-host-uid-reaches-private-smtp',tcp('10.200.0.1',1588).get('smtp'))
check('root-not-designated-cannot-initiate-tunnel-smtp',not tcp('10.200.0.1',1588,uid=0).get('connected'))
for p in [22,25,587,3306]:check('unapproved-tunnel-port-'+str(p)+'-denied',not tcp('10.200.0.1',p).get('connected'))
check('reverse-application-initiation-denied',not tcp('10.200.0.2',1588,b=False).get('connected'))
check('server-exact-static-docker-backend-allowed',tcp('10.248.80.254',587,b=False).get('smtp'))
check('server-other-docker-port-denied',not tcp('10.248.80.254',25,b=False).get('connected'))
check('server-public-smtp-egress-denied',not tcp('192.0.2.6',587,b=False).get('connected'))
code="import socket; s=socket.socket(socket.AF_UNIX);s.settimeout(2);s.connect('/run/mail08-smtp/upstream.sock');print('REJECTED' if not s.recv(64) else 'ACCEPTED')"
check('even-root-rejected-by-unix-peer-credentials',run(['python3','-c',code]).stdout.strip()==b'REJECTED')
check('full-client-still-valid-after-negative-probes',node().get('ok'))
vpn('b','down');check('tunnel-down-fails-closed-without-public-fallback',node().get('ok') is False)
vpn('b','up');check('reconnect-after-tunnel-interruption',node().get('ok'))
run(['systemctl','restart','mail08-lab-client.service','mail08-lab-server.service'])
check('host-connectors-restart-without-stale-uds-mount',ready())
run(['docker','restart','mail08-smtp-link']);check('sidecar-restarts-independently',ready())
# Roll back only the independently owned VPN policy, using the accepted original runtime.
for role in ['a','b']:
 c=json.loads((R/role/'peer.json').read_text());c.pop('smtp_flow');p=R/role/'legacy.json';p.write_text(json.dumps(c));p.chmod(0o600)
for role in ['b','a']:vpn(role,'down');vpn(role,'firewall-down')
for role in ['a','b']:vpn(role,'firewall-up',True);vpn(role,'up',True)
check('rollback-original-runtime-diagnostics-work',json.loads(vpn('b','health',True).stdout).get('ok'))
check('rollback-original-policy-denies-smtp',node().get('ok') is False)
for role in ['b','a']:vpn(role,'down',True);vpn(role,'firewall-down',True)
for role in ['a','b']:vpn(role,'firewall-up');vpn(role,'up')
check('reapply-reviewed-flow-after-rollback',node().get('ok'))
check('vpn-key-identities-never-changed',all(hashlib.sha256(pathlib.Path('/etc/mail08-lab',r,'private.key').read_bytes()).hexdigest()==v for r,v in keyhash.items()))
check('host-default-route-unchanged',run(['ip','-j','route','show','default']).stdout==defaults)
check('host-forwarding-settings-unchanged',run(['sysctl','net.ipv4.ip_forward','net.ipv6.conf.all.forwarding']).stdout==forward)
after=json.loads(run(['docker','inspect',*neighbors]).stdout)
check('preexisting-neighbor-container-identities-and-start-times-preserved',all((x['State']['StartedAt'],x['Image'])==neighbors[x['Id']] for x in after))
check('no-debug-firewall-table-remains',run(['nft','list','table','inet','ir_debug'],False).returncode!=0)
report['status']='PASS_ISOLATION';check('completed',True)
