#!/usr/bin/env python3
"""Reproduce the producer integration barrier without changing its code or journal."""
import importlib.util,json,os,pathlib,subprocess,shutil
os.umask(0o077)
G=pathlib.Path.home()/'artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01';S=G/'work/src';P=pathlib.Path('/home/lab/debian/profiles/mail')
assert os.getuid()==1000 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
R=G/'work/managed-compatibility';R.mkdir(mode=0o700)
lock=json.loads((P/'infra-source-lock.json').read_text());old=P/'.cache/consumer/node_modules/@drumee/infra-layer';copy=R/'sdk';copy.mkdir(mode=0o700)
for name in lock['files']:
 f=copy/name;f.parent.mkdir(parents=True,exist_ok=True,mode=0o700);shutil.copyfile(old/name,f);f.chmod(0o600)
script="const fs=require('node:fs');const v=require(process.argv[1]+'/consumer.cjs').verify;const receipt=JSON.parse(fs.readFileSync(process.argv[1]+'/infra-source-lock.json'));try{v(process.argv[2],receipt);console.log('VERIFIED')}catch(e){console.log(e.message);process.exitCode=2}"
def verify():return subprocess.run(['node','-e',script,str(P),str(copy)],capture_output=True,timeout=30)
report={'checks':[],'production_modified':False,'original_lock_modified':False}
def check(n,v):
 report['checks'].append({'name':n,'pass':bool(v)});(G/'evidence/managed-compatibility.json').write_text(json.dumps(report,indent=2));print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
check('exact-58-file-frozen-sdk-verifies',len(lock['files'])==58 and verify().returncode==0)
changed=[]
for name in lock['files']:
 src=S/name
 if src.is_file() and src.read_bytes()!=(old/name).read_bytes():shutil.copyfile(src,copy/name);changed.append(name)
p=verify();check('unaltered-producer-refuses-replaced-sdk',p.returncode==2 and b'MAIL_INSTALLED_MEMBER_MISMATCH' in p.stdout)
report['changed_frozen_members']=changed
loader=importlib.util.spec_from_file_location('frozen_model',P/'admin/model.py');model=importlib.util.module_from_spec(loader);loader.loader.exec_module(model)
registry=json.loads((G/'work/native/service/durable/registry/public/current.json').read_text());state=model.initial(registry);projected=model.projection(state,registry['generation'])
original=next(a for a in registry['accounts'] if a['id']=='ghost-somanos');after=next(a for a in projected['accounts'] if a['id']=='ghost-somanos')
check('frozen-administration-does-not-project-submission-limits','submission_limits' in original and 'submission_limits' not in after)
try:model.mutate(state,'account','create','future-sender',{'envelope_from':['contact@somanos.test'],'header_from':['contact@somanos.test']},['oxymot.fr'],1048576)
except model.Refusal as e:check('frozen-administration-refuses-foreign-sender-domain',e.code=='MAIL_VALIDATION')
else:check('frozen-administration-refuses-foreign-sender-domain',False)
check('managed-state-does-not-match-native-quota-account',projected['accounts']!=registry['accounts'])
# The candidate itself refuses a managed target before a native projection.
guard=R/'service/durable/operator-state/admin';guard.mkdir(parents=True,mode=0o700)
p=subprocess.run(['node','-e',"try{require(process.argv[1])(process.argv[2]);process.exit(3)}catch(e){console.log(e.code);process.exit(e.code==='MANAGED_PROVIDER_ADAPTER_REQUIRED'?0:4)}",str(S/'deployment/blog01ir/provider-guard.cjs'),str(R/'service')],capture_output=True)
check('prototype-fails-closed-on-managed-provider',p.returncode==0)
report['status']='INTEGRATION_BLOCK_CONFIRMED';check('completed',True)
