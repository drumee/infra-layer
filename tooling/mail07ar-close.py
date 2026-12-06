"""Stop only this execution's verified owned fixtures; retain all data and volumes."""
import hashlib,json,os,pathlib,socket,subprocess,sys,uuid
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])
if socket.gethostname()!='testbox' or r!=pathlib.Path.home()/'artifacts/infra-layer/MAIL-07AR/finalization-20261205' or sys.argv[1:]!=['--stop-owned-qualification']:raise RuntimeError('EXPLICIT_TESTBOX_CLOSE_REQUIRED')
out=r/'evidence'/('close-'+uuid.uuid4().hex);out.mkdir(mode=0o700);receipt={'projects':[],'deleted_data':False,'removed_volumes':False,'commands':[]}
def write(p,v):p.write_bytes(v if isinstance(v,bytes) else json.dumps(v,indent=2).encode());p.chmod(0o600)
def run(*args):
 p=subprocess.run(list(map(str,args)),capture_output=True,timeout=180);receipt['commands'].append({'argv':list(map(str,args)),'exit':p.returncode,'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(p.stderr).hexdigest()});write(out/'receipt.json',receipt)
 if p.returncode:write(out/('failure-'+uuid.uuid4().hex+'.log'),p.stdout+p.stderr);raise RuntimeError('CONTROLLED_CLOSE_FAILED')
 return p.stdout+p.stderr if args[:2]==('docker','logs') else p.stdout
ghost=r/'work/ghost-real/compose.json';run('docker','compose','-p','mail07ar-ghost-726ad8','-f',ghost,'stop','--timeout','30')
for folder in ['native-verification','native-professional3','native-public9']:
 base=r/'work'/folder;selected=base/'service/durable/operator-state/prepared.json';p=json.loads(selected.read_text()) if selected.exists() else json.loads((base/'prepared.json').read_text())['prepared'];owner=json.loads((base/'service/owner.json').read_text());project=p['project']
 if p['root']!=str(base/'service') or project!=owner['project']:raise RuntimeError('CLOSE_OWNER_MISMATCH')
 running_roles={}
 for role in p['compose']['services']:
  item=json.loads(run('docker','inspect',project+'-'+role+'-1'))[0];labels=item['Config']['Labels']
  if labels.get('org.drumee.mail.owner')!=owner['id'] or labels.get('com.docker.compose.project')!=project or labels.get('org.drumee.mail.role')!=role:raise RuntimeError('CLOSE_OWNER_MISMATCH')
  running_roles[role]=item['State']['Running']
  write(out/(project+'-'+role+'.log'),run('docker','logs',project+'-'+role+'-1'))
 queue=run('docker','exec',project+'-postfix-1','postqueue','-c','/config','-j') if running_roles['postfix'] else None;write(out/(project+'-queue.jsonl'),queue or b'')
 run('docker','compose','-p',project,'-f',p['compose_file'],'stop','--timeout','30')
 run('docker','compose','-p',project+'-fixtures','-f',base/'fixtures.json','stop','--timeout','30')
 code="const fs=require('node:fs'),crypto=require('node:crypto'),out={};function walk(p){for(const n of fs.readdirSync(p).sort()){const f=p+'/'+n,s=fs.lstatSync(f);if(s.isDirectory())walk(f);else if(s.isSymbolicLink())out[f]={link:fs.readlinkSync(f)};else if(s.isFile())out[f]={bytes:s.size,uid:s.uid,gid:s.gid,mode:s.mode&4095,sha256:crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')};else out[f]={type:s.isSocket()?'socket':s.isFIFO()?'fifo':'special',mode:s.mode&4095};}}walk('/service');console.log(JSON.stringify(out));"
 digest=run('docker','run','--rm','--network','none','--read-only','--memory','268435456','--cpus','1','--pids-limit','32','--user','0:0','--cap-drop','ALL','--cap-add','DAC_OVERRIDE','--mount',f'type=bind,source={p["root"]}/durable,target=/service,readonly','--entrypoint','node',p['compose']['services']['policy']['image'],'-e',code);write(out/(project+'-cold-state.json'),digest)
 receipt['projects'].append({'project':project,'root':p['root'],'stopped':True,'queue_items':len(queue.splitlines()) if queue is not None else None,'queue_observed':queue is not None,'cold_state_sha256':hashlib.sha256(digest).hexdigest()})
for name in ['professional-operations.json','public9-operations.json']:write(out/name,(r/'work'/name).read_bytes())
write(out/'receipt.json',receipt);print(json.dumps({'closed':receipt['projects'],'evidence':str(out),'deleted_data':False}))
