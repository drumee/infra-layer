"""Prepare one controlled professional candidate and use the real Debian CLI.

No old fixture is moved, no production approval is created, and no Internet SMTP
route exists. Public-service bindings are restricted to testbox loopback.
"""
import hashlib,json,os,pathlib,re,shutil,socket,subprocess
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])
if socket.gethostname()!='testbox' or r!=pathlib.Path.home()/'artifacts/infra-layer/MAIL-07AR/finalization-20261205':raise RuntimeError('TESTBOX_RUN_REQUIRED')
attempt=os.environ.get('MAIL07AR_ATTEMPT','professional')
if not re.fullmatch('[a-z0-9-]{1,32}',attempt):raise RuntimeError('ATTEMPT_INVALID')
src=r/'work/src';h=r/('work/harness-'+attempt);here=h/'test/mail-service'
if h.exists():raise RuntimeError('ATTEMPT_ALREADY_EXISTS')
shutil.copytree(src/'test/mail-service',here);shutil.copytree(src/'docs/mail-01',h/'docs/mail-01')
for p in here.iterdir():
    if p.is_file():p.write_text(p.read_text().replace('10.243.47.','10.246.57.').replace('[10, 243, 47,','[10, 246, 57,').replace('sha256:ab41ba434fa20afd54f71f43fc31ad2aaa94260193a4e9b56cc0e5c971fb1a56','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d').replace('sha256:36afa984f1187ff7fef17356fa7ead13af9a756681ac4a0c234a58fdc38f47e8','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b'))
deb=pathlib.Path(os.environ.get('MAIL07AR_DEBIAN_SOURCE',str(r/'work/debian')));consumer=deb/'profiles/mail/.cache/consumer';module=consumer/'node_modules/@drumee/infra-layer'
archive=pathlib.Path(os.environ.get('MAIL07AR_PROFESSIONAL_ARCHIVE',str(r/'evidence/drumee-infra-layer-0.1.0-alpha.7-mail07ar.1.tgz')))
module.mkdir(parents=True,mode=0o700,exist_ok=True)
subprocess.run(['tar','-xzf',str(archive),'-C',str(module),'--strip-components=1'],check=True)
(consumer/'package.json').write_text('{}');(consumer/'mail02-receipt.json').write_text(json.dumps({'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest()}))
p=here/'prepare.cjs';t=p.read_text();marker='const registry = '
configure='''spec.filtering = {engine:"rspamd",rspamd_image:"local/filter@sha256:6e42aca6db6336a43b3241925d7e9e680ffd8e76cefa3f6ebbf4c3ba3007411c",redis_image:"local/redis@sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf",dns_servers:["10.246.57.53"]};
spec.security = {auth_attempts:8,auth_window_seconds:60}; spec.mailbox_backup="doveadm-dsync";
spec.domain_states=spec.domains.map(domain=>({domain,enabled:true,deleted:false}));
spec.networks.private_submission.allowed_sources=["10.246.57.10/32","10.246.57.11/32","10.246.57.12/32"];
for(const listener of Object.values(spec.listeners)){listener.enabled=true;listener.address="127.0.0.1";}
'''
assert marker in t;t=t.replace(marker,configure+marker,1)
marker='const prepared = api.prepareMailService(plan, { authorized: true, acceptance: true, verifiers: i.verifiers });'
approval='''fs.mkdirSync(i.root,{mode:0o700});
const stat=fs.statSync(i.root),cp=require("node:child_process"),crypto=require("node:crypto");
const professional={contract:"drumee.mail-professional-activation/1",environment:"controlled",approval_id:crypto.randomUUID(),target_hostname:require("node:os").hostname(),machine_id:fs.readFileSync("/etc/machine-id","utf8").trim(),docker_version:cp.execFileSync("/usr/bin/docker",["version","--format","{{.Server.Version}}"],{encoding:"utf8"}).trim(),transport_digest:crypto.createHash("sha256").update(JSON.stringify((function canon(v){return Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;})(plan.spec))).digest("hex"),root_dev:stat.dev,root_ino:stat.ino};
fs.writeFileSync(i.root+"-approval.json",JSON.stringify(professional),{mode:0o400,flag:"wx"});
const prepared=api.prepareMailService(plan,{authorized:true,professional,verifiers:i.verifiers});
'''
assert marker in t;t=t.replace(marker,approval,1);p.write_text(t)
p=here/'run.py';whole=p.read_text();prefix=whole.split('    # First real submission')[0];suffix='except Exception as e:'+whole.split('except Exception as e:',1)[1]
prefix=prefix.replace("base=pathlib.Path(tempfile.mkdtemp(prefix='mail02-native-'));project='mail02-'+uuid.uuid4().hex[:8]", "base=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])/'work/native-"+attempt+"';base.mkdir(mode=0o700);project='mail07ar-prof-'+uuid.uuid4().hex[:8]")
prefix=prefix.replace("    return r\n", "    write(base/'incremental-report.json',report)\n    return r\n",1)
prefix=prefix.replace("'/lab/dns.cjs'","'/lab/receiving-dns.cjs'")
marker="    d('compose','-p',project,'-f',str(file),'up','-d')"
setup="""    dns={'mx.dest.invalid':{'a':['10.246.57.54']},'dest.invalid':{'mx':['mx.dest.invalid']},'good.sender.test':{'txt':['v=spf1 ip4:10.246.57.0/24 -all']},'_dmarc.good.sender.test':{'txt':['v=DMARC1; p=reject']},'_dmarc.oxymot.fr':{'txt':['v=DMARC1; p=reject']},'mail2026a._domainkey.oxymot.fr':{'txt':[(base/'control/dkim-txt').read_text()]}}
    write(base/'control/dns.json',dns)
    approval_file=str(base/'service-approval.json');approval_bytes=pathlib.Path(approval_file).read_bytes()
    write(base/'registry.json',saved['plan']['registry']);write(base/'verifiers.json',verifiers)
    cfg={'distribution':{'profile':'mail'},'service':saved['plan']['spec'],'secret_sources':saved['plan']['secret_sources'],'registry_file':str(base/'registry.json'),'verifiers_file':str(base/'verifiers.json'),'acceptance':False,'professional_activation':{'file':approval_file,'sha256':hashlib.sha256(approval_bytes).hexdigest()}}
    write(base/'config.json',cfg)
    run(['bash',str(pathlib.Path(os.environ['MAIL07AR_DEBIAN'])/'bin/drumee-ctl'),'--profile','mail','install','--config',str(base/'config.json'),'--execute'])
"""
assert marker in prefix;prefix=prefix.replace(marker,setup,1)
old="    check('internal-networks-no-host-publications',all(json.loads(d('network','inspect',project+'-'+n).stdout)[0]['Internal'] for n in ['edge','control']) and all(not x.get('ports') for x in compose['services'].values()))"
new="    check('controlled-professional-bindings-and-internal-networks',all(json.loads(d('network','inspect',project+'-'+n).stdout)[0]['Internal'] for n in ['edge','control']) and len([p for v in compose['services'].values() for p in v.get('ports',[]) if p['host_ip']=='127.0.0.1'])==4)"
assert old in prefix;prefix=prefix.replace(old,new,1)
body="""    wait(lambda:json.loads(d('inspect',project+'-rspamd-1').stdout)[0]['State'].get('Health',{}).get('Status')=='healthy')
    code=run(['bash',str(pathlib.Path(os.environ['MAIL07AR_DEBIAN'])/'bin/drumee-ctl'),'--profile','mail','mail','status','--config',str(base/'config.json'),'--json'])
    check('real-distribution-and-sqlite-authority-active',json.loads(code.stdout)['ok'])
    write(base/'professional-state.json',{'project':project,'root':str(base),'debian':os.environ['MAIL07AR_DEBIAN'],'harness':str(HERE)})
    report['status']='PASS_PROFESSIONAL_BOOTSTRAP'
"""
p.write_text((prefix+body+suffix).replace("['postfix','dovecot','opendkim','policy','mx','dns']","['postfix','dovecot','opendkim','policy','rspamd','filter-cache','mx','dns']"))
env={**os.environ,'MAIL02_CONSUMER':str(consumer),'MAIL02_NODE_IMAGE':'sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36','MAIL02_RETAIN_RUNTIME':'1','MAIL07AR_DEBIAN':str(deb)}
result=subprocess.run(['python3','-B',str(p)],env=env);raise SystemExit(result.returncode)
