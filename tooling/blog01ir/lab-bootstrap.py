#!/usr/bin/env python3
"""Fresh acceptance-only mail project; leaves previous qualification projects intact."""
import hashlib,json,os,pathlib,shutil,subprocess,tarfile
os.umask(0o077)
R=pathlib.Path.home()/'artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01'
assert os.getuid()==1000 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
SRC=R/'work/src';H=R/'work/harness';H.mkdir(mode=0o700)
shutil.copytree(SRC/'test/mail-service',H/'test/mail-service');shutil.copytree(SRC/'docs/mail-01',H/'docs/mail-01')
consumer=R/'work/consumer';module=consumer/'node_modules/@drumee/infra-layer';module.mkdir(parents=True,mode=0o700)
for n in ['package.json','capabilities','internal','lib','adapters','lifecycle']:
 p=SRC/n
 if p.is_dir():shutil.copytree(p,module/n)
 else:shutil.copyfile(p,module/n)
(consumer/'package.json').write_text('{}');(consumer/'mail02-receipt.json').write_text(json.dumps({'source_sha256':hashlib.sha256((R/'inputs/source.tar.gz').read_bytes()).hexdigest()}))
P=H/'test/mail-service/prepare.cjs';s=P.read_text().replace('10.243.47.','10.247.68.')
marker='const registry = '
s=s.replace(marker,'''spec.networks.private_submission.allowed_sources=['10.247.68.10/32'];
spec.sender_domains=['somanos.test'];
spec.domain_states=[...spec.domains,...spec.sender_domains].map(domain=>({domain,enabled:true,deleted:false}));
spec.dkim.push({domain:'somanos.test',selector:'journal',key_ref:'secret:mail-dkim/journal'});
spec.security={auth_attempts:8,auth_window_seconds:60};
'''+marker)
s=s.replace('const sources = ','''registry.accounts.push({id:'ghost-somanos',enabled:true,credential_generation:1,envelope_from:['contact@somanos.test'],header_from:['contact@somanos.test'],submission_limits:{per_minute:10,per_day:100,max_recipients:5}});
registry.accounts.push({id:'ghost-quota',enabled:true,credential_generation:1,envelope_from:['contact@somanos.test'],header_from:['contact@somanos.test'],submission_limits:{per_minute:1,per_day:2,max_recipients:1}});
const sources = ''')
s=s.replace('const plan = ',"sources.push({ref:'secret:mail-dkim/journal',file:i.keys+'/journal.pem'});\nconst plan = ")
P.write_text(s)
P=H/'test/mail-service/run.py';s=P.read_text().split('    # First real submission')[0]
s=s.replace('10.243.47.','10.247.68.').replace('sha256:ab41ba434fa20afd54f71f43fc31ad2aaa94260193a4e9b56cc0e5c971fb1a56','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d').replace('sha256:36afa984f1187ff7fef17356fa7ead13af9a756681ac4a0c234a58fdc38f47e8','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b')
s=s.replace("base=pathlib.Path(tempfile.mkdtemp(prefix='mail02-native-'));project='mail02-'+uuid.uuid4().hex[:8]", "base=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])/'work/native';base.mkdir(mode=0o700);project='blog01ir-native-20261230'")
s=s.replace("['ghost','oxymotion','contact','second']", "['ghost','oxymotion','contact','second','ghost-somanos','ghost-quota']")
s=s.replace("'days','2'", "'days','30'").replace("'-days','2'", "'-days','30'")
s=s.replace("    public=run(","    run(['openssl','genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:2048','-out',str(keys/'journal.pem')])\n    public=run(",1)
s=s.replace("    write(base/'control/mode','accept')", "    journal=run(['openssl','pkey','-in',str(keys/'journal.pem'),'-pubout','-outform','DER']).stdout\n    write(base/'control/journal-txt','v=DKIM1; k=rsa; p='+base64.b64encode(journal).decode())\n    write(base/'control/mode','accept')")
s=s.replace("'/lab/dns.cjs'", "'/lab/receiving-dns.cjs'")
s=s.replace("    d('compose','-p',project,'-f',str(file),'up','-d')",'''    write(base/'control/dns.json',{'mx.dest.invalid':{'a':['10.247.68.54']},'dest.invalid':{'mx':['mx.dest.invalid']},'mail2026a._domainkey.oxymot.fr':{'txt':[(base/'control/dkim-txt').read_text()]},'journal._domainkey.somanos.test':{'txt':[(base/'control/journal-txt').read_text()]},'somanos.test':{'mx':['mx.dest.invalid'],'txt':['v=spf1 ip4:10.247.68.254 -all']},'_dmarc.somanos.test':{'txt':['v=DMARC1; p=reject; adkim=s; aspf=s']}})
    d('compose','-p',project,'-f',str(file),'up','-d')''')
s+='''    write(base/'state.json',{'project':project,'root':str(base),'consumer':str(consumer),'harness':str(HERE)})
    report['status']='PASS_BOOTSTRAP'
    write(pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])/'evidence/native-bootstrap.json',report)
except Exception as e:
    report['status']='FAIL_BOOTSTRAP';report['error']=type(e).__name__
    write(pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])/'evidence/native-bootstrap.json',report)
    raise
'''
P.write_text(s)
env={**os.environ,'DRUMEE_ARTIFACT_RUN':str(R),'MAIL02_CONSUMER':str(consumer),'MAIL02_NODE_IMAGE':'sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36','MAIL02_RETAIN_RUNTIME':'1'}
subprocess.run(['python3','-B',str(P)],env=env,check=True)
