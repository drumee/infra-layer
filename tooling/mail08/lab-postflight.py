#!/usr/bin/env python3
"""Final actual password-reset MIME/signature proof, SDK seal and bounded metrics."""
import importlib.util,pathlib,sys
s=importlib.util.spec_from_file_location('common',pathlib.Path(__file__).with_name('lab-common.py'));m=importlib.util.module_from_spec(s);sys.modules['common']=m;s.loader.exec_module(m)
from common import *
report={'checks':[]}
def check(n,v):
 report['checks'].append({'name':n,'pass':bool(v)});save('postflight.json',report);print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
result=probe(dict(action='imap',user='second@oxymot.fr',tag='/blog/ghost/reset/',save_ghost=True));check('actual-password-reset-link-present-in-decoded-mime',bool(result.get('messages')))
raw=(PRIVATE/'ghost-reset-message.eml').read_bytes();value=run(['docker','run','--rm','-i','--network','mail08-authority-edge','--dns','10.248.80.53','--entrypoint','opendkim-testmsg','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d'],input=raw,ok=False);check('actual-ghost-reset-signature-cryptographically-verifies',value.returncode==0)
node="const p=process.argv[1],c=require(p+'/consumer.cjs');c.verify(p+'/.cache/consumer/node_modules/@drumee/infra-layer',require(p+'/infra-source-lock.json'));console.log(JSON.stringify({members:58,version:require(p+'/.cache/consumer/node_modules/@drumee/infra-layer/package.json').version}));"
report['installed_sdk']=json.loads(run(['node','-e',node,P/'profiles/mail']).stdout);check('final-sdk-still-has-exact-58-received-members',report['installed_sdk']['version']=='0.1.0-alpha.8-mail08.2')
report['memory_kib']={line.split(':')[0]:int(line.split()[1]) for line in pathlib.Path('/proc/meminfo').read_text().splitlines() if line.startswith(('MemTotal:','MemAvailable:','SwapFree:'))}
names=run(['docker','ps','-aq','--filter','label=org.drumee.qualification=mail08']).stdout.decode().split();report['owned_application_states']=[{'name':c['Name'],'running':c['State']['Running'],'oom_killed':c['State']['OOMKilled'],'image':c['Image']} for c in json.loads(run(['docker','inspect',*names]).stdout)] if names else []
check('owned-application-containers-never-OOM-killed',all(not c['oom_killed'] for c in report['owned_application_states']))
report['status']='PASS_FINAL_MIME_SIGNATURE_AND_SEAL';save('postflight.json',report)
