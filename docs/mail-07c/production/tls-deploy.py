#!/usr/bin/python3
import pathlib,subprocess,hashlib,os,json,uuid
out=pathlib.Path('/etc/infra-mail-production/acme-output');cfgpath=pathlib.Path('/srv/infra-mail-pilot/config.json')
hostname=json.loads(cfgpath.read_text())['service']['hostname']
def call(args,**kw):
 x=subprocess.run(args,capture_output=True,**kw)
 if x.returncode:raise RuntimeError('TLS validation/rotation failed: '+str(args[0:3])+' '+x.stderr.decode(errors='replace')[-1000:])
 return x.stdout
call(['openssl','verify','-purpose','sslserver','-verify_hostname',hostname,'-CAfile','/etc/ssl/certs/ca-certificates.crt','-untrusted',str(out/'issuer.pem'),str(out/'leaf.pem')])
call(['openssl','x509','-in',str(out/'leaf.pem'),'-checkend','2592000','-noout'])
a=call(['openssl','x509','-in',str(out/'leaf.pem'),'-pubkey','-noout'])
b=call(['openssl','pkey','-in',str(out/'key.pem'),'-pubout']);assert a==b,'TLS key mismatch'
sha=hashlib.sha256((out/'fullchain.pem').read_bytes()).hexdigest()
d=pathlib.Path('/srv/infra-mail-pilot/secrets')/('tls-'+sha)
d.mkdir(mode=0o700,exist_ok=True);os.chown(d,1000,1000)
contents={'fullchain.pem':(out/'fullchain.pem').read_bytes(),'tls-key.pem':(out/'key.pem').read_bytes(),'ca.pem':pathlib.Path('/etc/ssl/certs/ca-certificates.crt').read_bytes()+b'\n'+(out/'issuer.pem').read_bytes()}
for name,data in contents.items():
 p=d/name
 if p.exists():assert p.read_bytes()==data,'Immutable TLS generation mismatch'
 else:
  fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  with os.fdopen(fd,'wb') as f:f.write(data)
  os.chown(p,1000,1000)
state=pathlib.Path('/srv/infra-mail-pilot/service/durable/operator-state/prepared.json')
if state.exists():
 revision=json.loads(state.read_text())['revision']
 args=['runuser','-u','debian','--','node','/opt/infra-mail-pilot/debian/profiles/mail/operator.js','mail','tls','rotate',hostname,'--certificate-file',str(d/'fullchain.pem'),'--key-file',str(d/'tls-key.pem'),'--ca-file',str(d/'ca.pem'),'--if-revision',revision,'--request-id',str(uuid.uuid4()),'--execute','--config',str(cfgpath),'--json']
 result=call(args);print(result.decode())
else:
 cfg=json.loads(cfgpath.read_text())
 paths={'secret:mail-tls/certificate':'fullchain.pem','secret:mail-tls/key':'tls-key.pem','secret:mail-tls/ca':'ca.pem'}
 for s in cfg['secret_sources']:
  if s['ref'] in paths:s['file']=str(d/paths[s['ref']])
 temp=cfgpath.with_name('config.tls-'+str(uuid.uuid4())+'.json')
 fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'w') as f:json.dump(cfg,f,indent=2);f.write('\n')
 os.chown(temp,1000,1000);os.replace(temp,cfgpath)
 print(json.dumps({'tls_bootstrap':True,'generation':sha,'public_chain_verified':True}))

# HTTPS identity probes use the same validated, atomically selected generation.
if pathlib.Path('/etc/nginx/sites-enabled/zz-infra-mail-production-tls.conf').exists():
 call(['/usr/sbin/nginx','-t'])
 call(['/usr/bin/systemctl','reload','nginx'])
