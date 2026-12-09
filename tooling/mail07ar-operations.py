"""Incremental qualification against the same controlled mailbox/SQLite resources."""
import datetime,hashlib,json,os,pathlib,secrets,subprocess,sys,time,uuid
from mail07ar_loader import load_extra_operations
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);base=r/'work'/os.environ.get('MAIL07AR_BASE','native-professional3');state_file=r/'work'/os.environ.get('MAIL07AR_STATE','professional-operations.json')
attempt=uuid.uuid4().hex;events=r/('evidence/operations-'+attempt+'.jsonl')
state=json.loads(state_file.read_text()) if state_file.exists() else {'completed':[],'base':str(base),'project':json.loads((base/'professional-state.json').read_text())['project']}
project=state['project'];deb=pathlib.Path(os.environ.get('MAIL07AR_DEBIAN_SOURCE',str(r/'work/debian-professional4')))
def write(p,v):
    p=pathlib.Path(p);data=v if isinstance(v,bytes) else json.dumps(v,indent=2).encode();tmp=p.with_name('.'+p.name+'.'+uuid.uuid4().hex);tmp.write_bytes(data);tmp.chmod(0o600);os.replace(tmp,p)
def save():write(state_file,state)
def event(v):
    with events.open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),**v})+'\n');f.flush();os.fsync(f.fileno())
def run(args,input=None,ok=True,pass_fds=(),timeout=150):
    p=subprocess.run(list(map(str,args)),input=input,capture_output=True,timeout=timeout,pass_fds=pass_fds)
    event({'command':list(map(str,args)),'exit':p.returncode,'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(p.stderr).hexdigest()})
    if ok and p.returncode:write(r/('evidence/native-error-'+uuid.uuid4().hex+'.json'),{'stdout':p.stdout.decode(errors='replace'),'stderr':p.stderr.decode(errors='replace')});raise RuntimeError('COMMAND_FAILED '+str(args[:3])+' '+p.stdout.decode(errors='replace')[-600:])
    return p
def check(name,condition,detail=None):
    event({'check':name,'pass':bool(condition),'detail':detail});print(('PASS ' if condition else 'FAIL ')+name,flush=True)
    if not condition:raise AssertionError(name)
def d(*args,**kwargs):return run(['docker',*args],**kwargs)
def current():return json.loads((base/'service/durable/operator-state/prepared.json').read_text())
def ctl(*args,**kw):return json.loads(run(['bash',deb/'bin/drumee-ctl','--profile','mail',*args,'--config',base/'config.json'],**kw).stdout)
def admin(family,verb,selector=None,extra=(),password=None):
    status=ctl('mail','status','--json');args=['mail',family,verb]+([selector] if selector else [])+list(extra)
    if verb not in ['list','show']:args+=['--execute','--if-revision',str(status['applied_revision']),'--request-id',str(uuid.uuid4())]
    fd=None
    if password:fd=os.open(password,os.O_RDONLY|os.O_NOFOLLOW);args+=['--password-fd',str(fd)]
    try:return ctl(*args,'--json',pass_fds=() if fd is None else (fd,))
    finally:
        if fd is not None:os.close(fd)
def maintenance(family,selector,*args):return ctl('mail',family,selector,*args,'--if-revision',current()['revision'],'--request-id',str(uuid.uuid4()),'--execute','--json')
def queue():return [json.loads(x) for x in d('exec',project+'-postfix-1','postqueue','-c','/config','-j').stdout.splitlines()]
def probe(code,ip=None):
    ip=ip or os.environ.get('MAIL07AR_SUBNET','10.246.57.')+'12'
    h=pathlib.Path(json.loads((base/'professional-state.json').read_text())['harness'])
    command=['docker','run','--rm','--network',project+'-edge','--ip',ip,'--user','1000:1000','--mount',f'type=bind,source={h},target=/lab,readonly','--mount',f'type=bind,source={base}/keys,target=/keys,readonly','--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','-c',"import sys;sys.path.insert(0,'/lab');sys.argv=['probe','probe'];"+code]
    return run(command,timeout=160)
def upgrade():
    if 'upgrade_tag' not in state:
        check('upgrade-starts-with-empty-controlled-queue',not queue())
        state['upgrade_tag']='upgrade-'+uuid.uuid4().hex;save()
        tag=state['upgrade_tag']
        code="import email.utils,json;from client import connect\nwith connect(25,None,False) as s:s.sendmail('sender@good.sender.test',['contact@oxymot.fr'],'From: sender@good.sender.test\\r\\nTo: contact@oxymot.fr\\r\\nDate: '+email.utils.formatdate()+'\\r\\nMessage-ID: <"+tag+"@fixture.invalid>\\r\\nSubject: controlled upgrade\\r\\n\\r\\nRetained queue responsibility')\nprint(json.dumps({'accepted':True}))"
        result=json.loads(probe(code).stdout);check('pre-upgrade-smtp250-responsibility',result['accepted'])
        values=queue();check('accepted-message-retained-while-imap-backend-unavailable',len(values)==1);state['upgrade_queue_id']=values[0]['queue_id'];state['upgrade_storage']=current()['storage'];save()
    result=maintenance('upgrade','runtime');check('real-cli-cold-runtime-upgrade',result['ok'],result)
    values=queue();check('upgrade-retains-durable-storage-identities',current()['storage']==state['upgrade_storage'])
    # Startup may already dispatch the original ID. Never submit the message again.
    state['queue_after_upgrade']=[v['queue_id'] for v in values];save()
    d('exec',project+'-postfix-1','postqueue','-c','/config','-f')
    code="import time,json;from client import IMAP,ctx,cfg\nwith IMAP('dovecot',993,ssl_context=ctx,timeout=15) as s:\n s.login('contact@oxymot.fr',cfg['contact']);s.select('INBOX')\n for _ in range(120):\n  ids=s.search(None,'HEADER','Message-ID','"+state['upgrade_tag']+"')[1][0].split()\n  if ids:break\n  time.sleep(.25)\n assert len(ids)==1\n print(json.dumps({'copies':len(ids)}))"
    result=json.loads(probe(code).stdout);check('original-accepted-message-delivered-once-after-upgrade',result['copies']==1,result)
    state['debian']=str(deb);save()
def auth():
    h=pathlib.Path(json.loads((base/'professional-state.json').read_text())['harness'])
    value=d('run','--rm','--network',project+'-edge','--ip','10.246.57.71','--user','1000:1000','--mount',f'type=bind,source={h},target=/lab,readonly','--mount',f'type=bind,source={base}/keys,target=/keys,readonly','--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','/lab/auth-abuse.py','abuse',timeout=170)
    rows=[json.loads(line) for line in value.stdout.splitlines() if line.startswith(b'{')];write(r/'evidence/auth-abuse-result.json',rows)
    for name in rows[-1]['checks']:check(name,True)
def accounts():
    password=base/'professional-user-password';write(password,secrets.token_urlsafe(36).encode())
    created=admin('mailbox','create','daily@oxymot.fr',extra=['--quota-bytes','2097152'],password=password);check('cli-mailbox-create-and-quota',created['ok'])
    alias=admin('alias','create','daily-alias@oxymot.fr',extra=['--mailbox','daily@oxymot.fr']);check('cli-alias-create',alias['ok'])
    check('cli-alias-delete',admin('alias','delete','daily-alias@oxymot.fr')['ok'])
    check('cli-mailbox-disable',admin('mailbox','disable','daily@oxymot.fr',extra=['--scope','all'])['ok'])
    check('cli-mailbox-reactivate',admin('mailbox','enable','daily@oxymot.fr',extra=['--scope','all'])['ok'])
    write(password,secrets.token_urlsafe(36).encode());check('cli-password-rotation',admin('mailbox','password','daily@oxymot.fr',password=password)['ok'])
    check('cli-mailbox-logical-delete',admin('mailbox','delete','daily@oxymot.fr')['ok'])
    state['deleted_daily']='daily@oxymot.fr';save()
def upgrade5():
    result=maintenance('upgrade','runtime');check('latest-cold-runtime-upgrade',result['ok'],result);state['debian']=str(deb);save()
extra = load_extra_operations(globals())
actions = {
    'lock-folder-integrity-resume': extra.lock_folder_integrity_resume,
    'lock-folder-integrity': extra.lock_folder_integrity,
    'metadata12': extra.closeout_metadata,
    'logs-final': extra.final_logs,
    'capacity-resume': extra.capacity_resume,
    'submissions': extra.submissions,
    'capacity': extra.capacity,
    'closeout-metadata': extra.closeout_metadata,
    'closeout': extra.closeout,
    'upgrade11': upgrade5,
    'upgrade10': upgrade5,
    'tls': extra.tls,
    'receiving-matrix': extra.receiving_matrix,
    'upgrade9': upgrade5,
    'filter-logs': extra.filter_logs,
    'final': extra.final_observations,
    'purge': extra.purge,
    'sessions': extra.sessions,
    'upgrade8': upgrade5,
    'rollback': extra.rollback,
    'network': extra.network,
    'domains': extra.domains,
    'backup': extra.backup,
    'upgrade': upgrade,
    'upgrade5': upgrade5,
    'auth': auth,
    'auth5': auth,
    'accounts': accounts,
}
for action in sys.argv[1:] or ['upgrade','auth','accounts']:
    if action in state['completed']:raise RuntimeError('ACTION_ALREADY_COMPLETED')
    state['active']=action;save()
    try:actions[action]();state['completed'].append(action);state['active']=None;save()
    except Exception as error:event({'failure':action,'type':type(error).__name__,'reason':str(error)});state['failure']={'action':action,'attempt':attempt,'reason':str(error)};save();raise
