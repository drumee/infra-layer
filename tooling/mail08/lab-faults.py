#!/usr/bin/env python3
"""One actual cold native/config commit interruption and concurrent owner requests."""
import importlib.util,pathlib,sys
s=importlib.util.spec_from_file_location('common',pathlib.Path(__file__).with_name('lab-common.py'));m=importlib.util.module_from_spec(s);sys.modules['common']=m;s.loader.exec_module(m)
from common import *
report={'checks':[]}
def check(n,v):
 report['checks'].append({'name':n,'pass':bool(v)});save('faults.json',report);print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
if '--concurrency-only' not in sys.argv:
 hook=G/'catalog-cut.cjs';hook.write_text("const p=process.argv[2],config=process.argv[3];require(p+'/profiles/mail/admin/sender-catalog.cjs').phase=n=>{if(n==='catalog-native-committed')process.kill(process.pid,'SIGKILL');};process.argv=[process.execPath,p+'/profiles/mail/admin/bridge.cjs','sender-catalog',config];require(process.argv[1]);");hook.chmod(0o600)
 loader=G/'authority-cut.py';loader.write_text("import json,os,pathlib,subprocess,sys\np=sys.argv.pop(1);hook=sys.argv.pop(1);sys.path.insert(0,p+'/profiles/mail/admin');import main\noriginal=main.bridge\ndef bridge(action,cfg,input=None,lock_fd=None):\n if action!='sender-catalog':return original(action,cfg,input,lock_fd)\n r=subprocess.run(['/usr/bin/node',hook,p,cfg],input=json.dumps(input).encode(),capture_output=True,pass_fds=(lock_fd,),timeout=180)\n assert r.returncode==-9,'fault did not trigger'\n raise main.Refusal('MAIL_DEPENDENCY_UNAVAILABLE')\nmain.bridge=bridge;os.umask(0o077);sys.exit(main.main(sys.argv[1:]))\n");loader.chmod(0o600)
 key=B/'keys/application.pem';run(['openssl','genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:2048','-out',key]);key.chmod(0o600)
 base=status()['applied_revision'];request=str(uuid.uuid4());options=['--dkim-selector','mail08','--key-ref','secret:mail-dkim/application','--key-file',str(key)]
 args=['python3','-B',loader,P,hook,'sender-domain','create','application.test',*options,'--config',C,'--execute','--if-revision',str(base),'--request-id',request,'--json']
 out=run(args,ok=False,timeout=240);value=json.loads(out.stdout);check('real-interruption-between-native-and-configuration-commit',not value['ok'] and value['code']=='MAIL_DEPENDENCY_UNAVAILABLE')
 before_config=hashlib.sha256(C.read_bytes()).hexdigest();before_revision=(B/'service/durable/operator-state/runtime-revision').read_bytes()
 observer=run(['bash',P/'bin/drumee-ctl','--profile','mail','mail','status','--config',C,'--json'],ok=False);check('observer-refuses-incoherent-commit-gap',not json.loads(observer.stdout)['ok'])
 check('observer-does-not-repair-config-or-native-state',hashlib.sha256(C.read_bytes()).hexdigest()==before_config and (B/'service/durable/operator-state/runtime-revision').read_bytes()==before_revision)
 cli('reconcile',opts=['--execute']);check('explicit-reconciliation-recovers-exact-journal',status()['data']['pending_operation'] is None)
 replayed=cli('sender-domain','create','application.test',opts=options,mutate=True,revision=base,request=request);check('exact-request-replay-reuses-result',replayed['operation_id']==request)
 cli('sender-domain','create','application.test',opts=[*options[:1],'different',*options[2:]],mutate=True,revision=base,request=request,expected='MAIL_REQUEST_CONFLICT');check('changed-intent-under-same-request-id-refused',True)
base=status()['applied_revision'];commands=[]
for minute in [3,4]:commands.append(['bash',P/'bin/drumee-ctl','--profile','mail','mail','account','update','quota-app','--per-minute',str(minute),'--per-day','100','--max-recipients','1','--config',C,'--execute','--if-revision',str(base),'--request-id',str(uuid.uuid4()),'--json'])
children=[subprocess.Popen(list(map(str,a)),stdout=subprocess.PIPE,stderr=subprocess.PIPE) for a in commands];results=[]
for child in children:
 stdout,stderr=child.communicate(timeout=240);results.append(json.loads(stdout)['code'])
report['concurrent_result_codes']=results
if 'MAIL_LOCK_BUSY' in results:
 retry=run(commands[results.index('MAIL_LOCK_BUSY')],ok=False,timeout=240);results[results.index('MAIL_LOCK_BUSY')]=json.loads(retry.stdout)['code']
check('concurrent-administration-has-one-CAS-winner',sorted(results)==['MAIL_REVISION_CONFLICT','OK'])
check('actual-registry-revision-advances-exactly-once',status()['applied_revision']==base+1)
report['status']='PASS_NATIVE_INTERRUPTION_AND_CONCURRENCY';save('faults.json',report)
