"""Private laboratory helpers; never accept a production target/configuration."""
import datetime,hashlib,json,os,pathlib,re,subprocess,time,uuid
os.umask(0o077)
R=pathlib.Path.home()/'artifacts/infra-layer/MAIL-08/candidate-20261230-01';B=R/'work/native';G=R/'work/harness';INFRA=R/'work/infra'
assert os.getuid()==1000 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
active=json.loads((R/'inputs/producer-active.json').read_text());assert re.fullmatch('producer-release-[0-9]{2}',active['directory'])
P=R/'work'/active['directory'];L=R/'work/legacy-producer-release';C=B/'config.json';PRIVATE=R/'work/private';PRIVATE.mkdir(mode=0o700,exist_ok=True)
assert json.loads(C.read_text())['service']['deployment']['project']=='mail08-authority'
events=[]
def run(args,input=None,ok=True,pass_fds=(),timeout=180):
 p=subprocess.run(list(map(str,args)),input=input,capture_output=True,pass_fds=pass_fds,timeout=timeout)
 events.append({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'argv':list(map(str,args)),'exit':p.returncode,'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(p.stderr).hexdigest()})
 if ok and p.returncode:
  (R/'evidence'/('child-failure-'+str(time.time_ns())+'.log')).write_bytes(p.stdout+p.stderr);raise RuntimeError('OWNED_LAB_COMMAND_FAILED '+str(list(args)[:3]))
 return p
def prepared():
 root=B/'service';revision=(root/'durable/operator-state/runtime-revision').read_text().strip();return json.loads((root/'candidates'/revision/'prepared.json').read_text())
def cli(family,verb=None,selector=None,opts=(),password=None,old=False,mutate=False,revision=None,request=None,expected='OK'):
 program=L if old else P;args=['bash',program/'bin/drumee-ctl','--profile','mail','mail',family]+([verb] if verb else [])+([selector] if selector else [])+list(opts)+['--config',C,'--json'];fd=None
 if mutate:
  if revision is None:revision=status(old=old)['applied_revision']
  args+=['--execute','--if-revision',str(revision),'--request-id',request or str(uuid.uuid4())]
 if password is not None:
  f=PRIVATE/'password-input';f.write_text(password);f.chmod(0o600);fd=os.open(f,os.O_RDONLY);args+=['--password-fd',str(fd)]
 try:p=run(args,ok=False,pass_fds=(() if fd is None else (fd,)))
 finally:
  if fd is not None:os.close(fd)
 value=json.loads(p.stdout)
 if value.get('code')!=expected or (p.returncode==0)!=(expected=='OK'):
  (R/'evidence'/('cli-failure-'+str(time.time_ns())+'.json')).write_text(json.dumps(value));raise RuntimeError('CLI_UNEXPECTED_RESULT '+str(value.get('code')))
 return value
def status(old=False):return cli('status',old=old)
def probe(request):
 p=run(['docker','run','--rm','-i','--network','mail08-authority-edge','--user','1000:1000','--cap-drop','ALL','--security-opt','no-new-privileges:true','--memory','128m','--pids-limit','32','--mount','type=bind,source='+str(G)+',target=/lab,readonly','--mount','type=bind,source='+str(B/'keys')+',target=/keys,readonly','--mount','type=bind,source='+str(PRIVATE)+',target=/private'+('' if request.get('save_ghost') else ',readonly'),'--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','/lab/mail08-probe.py'],input=json.dumps(request).encode())
 return json.loads(p.stdout)
def save(name,report):
 report['commands']=events;report['production_modified']=False;report['internet_messages_sent']=0;(R/'evidence'/name).write_text(json.dumps(report,indent=2))
