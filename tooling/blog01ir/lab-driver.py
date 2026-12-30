#!/usr/bin/env python3
"""Only a pre-existing, owned isolated VM; no production SSH target accepted."""
import datetime,hashlib,json,os,pathlib,shlex,subprocess,sys,tarfile
os.umask(0o077)
R=pathlib.Path.home()/'artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01'
assert R.is_dir() and os.uname().nodename=='testbox'
G='/home/lab/artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01'
D=['sudo','-n','docker'];vm='mail07cr-identity-vm'
def run(a,**kw):return subprocess.run(a,capture_output=True,check=True,timeout=900,**kw).stdout
state=json.loads(run(D+['inspect',vm]))[0]
assert state['Config']['Labels']['org.drumee.qualification']=='mail07cr' and not state['HostConfig'].get('PortBindings')
prefix=D+['exec','-i','-u','0',vm,'ssh','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-p','2222','lab@127.0.0.1']
def guest(a,**kw):return run(prefix+[shlex.join(list(map(str,a)))],**kw)
assert guest(['cat','/var/lib/cloud/data/instance-id']).strip()==b'mail07cr-isolated-20261228'
action=sys.argv[1]
def put(name,data):guest(['sh','-c','umask 077; cat > '+shlex.quote(G+'/'+name)],input=data)
if action=='stage':
 guest(['mkdir','-p','-m','0700',G+'/inputs',G+'/evidence',G+'/work'])
 for name in ['source.tar.gz','wireguard-tools.deb','nodemailer-10.6.7-full.tar.gz']:put('inputs/'+name,(R/'inputs'/name).read_bytes())
 assert guest(['sha256sum',G+'/inputs/wireguard-tools.deb']).decode().split()[0]=='4fc58e193786a86465596c83ebfc10bfcb5241b918e9a4b60113f62e98046fe1'
 guest(['sudo','-n','dpkg','-i',G+'/inputs/wireguard-tools.deb'])
 guest(['mkdir','-m','0700',G+'/work/src'])
 guest(['tar','-xzf',G+'/inputs/source.tar.gz','-C',G+'/work/src'])
 guest(['mkdir','-m','0700',G+'/work/nodemailer'])
 guest(['tar','-xzf',G+'/inputs/nodemailer-10.6.7-full.tar.gz','-C',G+'/work/nodemailer'])
elif action in ['bootstrap','network','protocol','close']:
 name={'bootstrap':'lab-bootstrap.py','network':'lab-network.py','protocol':'lab-protocol.py','close':'lab-close.py'}[action]
 try:
  cmd=['python3','-B',G+'/work/src/tooling/blog01ir/'+name]
  if action in ['network','close']:cmd=['sudo','-n',*cmd]
  output=guest(cmd);(R/'evidence'/(action+'.stdout')).write_bytes(output)
 except subprocess.CalledProcessError as e:
  (R/'evidence'/(action+'-failure-'+datetime.datetime.now().strftime('%H%M%S')+'.log')).write_bytes(e.stdout+e.stderr);raise
 finally:
  data=guest(['tar','-czf','-','-C',G,'evidence']);p=R/'evidence'/(action+'-guest-evidence.tar.gz');p.write_bytes(data)
else:raise ValueError('action')
print(json.dumps({'action':action,'production_modified':False,'old_vm_preserved':True}))
