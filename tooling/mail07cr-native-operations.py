#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Synthetic mailbox restore with the unchanged native professional API after rename."""
import ast,datetime,hashlib,json,os,pathlib,secrets,subprocess,sys,time,uuid
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert r==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01';assert os.getuid()==1000
base=r/'work/native-identity';deb=pathlib.Path.home()/'debian';project=json.loads((base/'professional-state.json').read_text())['project'];state={};HERE=pathlib.Path('/opt/mail07cr-src/test/mail-service');events=r/('evidence/restore-'+uuid.uuid4().hex+'.jsonl');events.parent.mkdir(exist_ok=True,mode=0o700)
def event(v):
 with events.open('a') as f:f.write(json.dumps(v)+'\n');f.flush();os.fsync(f.fileno())
def write(p,b):p=pathlib.Path(p);p.write_bytes(b if isinstance(b,bytes) else json.dumps(b).encode());p.chmod(0o600)
def save():write(r/'work/restore-state.json',state)
def run(args,input=None,ok=True,pass_fds=(),timeout=300):
 p=subprocess.run(list(map(str,args)),input=input,capture_output=True,timeout=timeout,pass_fds=pass_fds);event({'command':list(map(str,args))[:4],'exit':p.returncode,'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(p.stderr).hexdigest()})
 if ok and p.returncode:
  write(r/'evidence'/('restore-error-'+uuid.uuid4().hex+'.log'),p.stdout+p.stderr);raise RuntimeError('RESTORE_COMMAND_FAILED')
 return p
def check(name,condition,detail=None):
 event({'check':name,'pass':bool(condition),'detail':detail});print(('PASS ' if condition else 'FAIL ')+name,flush=True)
 if not condition:raise RuntimeError(name)
def ctl(*args,**kw):return json.loads(run(['node',deb/'profiles/mail/operator.js',*args,'--config',base/'config.json'],**kw).stdout)
def current():return json.loads((base/'service/durable/operator-state/prepared.json').read_text())
def admin(family,verb,selector=None,extra=(),password=None):
 status=ctl('mail','status','--json');args=['mail',family,verb]+([selector] if selector else [])+list(extra)
 if verb not in ['list','show']:args+=['--execute','--if-revision',str(status['applied_revision']),'--request-id',str(uuid.uuid4())]
 fd=None
 if password:fd=os.open(password,os.O_RDONLY|os.O_NOFOLLOW);args+=['--password-fd',str(fd)]
 try:return ctl(*args,'--json',pass_fds=() if fd is None else (fd,))
 finally:
  if fd is not None:os.close(fd)
def maintenance(family,selector,*args):return ctl('mail',family,selector,*args,'--if-revision',current()['revision'],'--request-id',str(uuid.uuid4()),'--execute','--json')
def probe(code):
 h=pathlib.Path(json.loads((base/'professional-state.json').read_text())['harness'])
 return run(['docker','run','--rm','--network',project+'-edge','--ip','10.246.57.12','--user','1000:1000','--mount',f'type=bind,source={h},target=/lab,readonly','--mount',f'type=bind,source={base}/keys,target=/keys,readonly','--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','-c',"import sys;sys.path.insert(0,'/lab');sys.argv=['probe','probe'];"+code])
# Reuse exactly the historical restore scenario, without importing its other
# operations or coupling the migration to application lifecycle functions.
p=pathlib.Path('/opt/mail07cr-src/tooling/mail07ar-operations-extra.py');tree=ast.parse(p.read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='backup');exec(compile(ast.Module(body=[node],type_ignores=[]),str(p),'exec'));backup()
record=json.loads((pathlib.Path(current()['backup_storage']['root'])/'metadata'/(state['backup_id']+'.json')).read_text())
check('internaldate-nanoseconds-sealed',sorted(int(v['internaldate_mtime_ns']) for v in record['files'].values() if 'internaldate_mtime_ns' in v)==[1600000000000000000,1610000000000000000])
check('snapshot-file-modes-and-owners-recorded',all({'mode','uid','gid','sha256','bytes'}<=set(v) for v in record['files'].values()))
