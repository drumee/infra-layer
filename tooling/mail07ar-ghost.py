"""Fresh Ghost workflow using the retained MAIL-04 API observer, on testbox only."""
import os,pathlib,json,subprocess,secrets,time,uuid,hashlib,socket
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])
if socket.gethostname()!='testbox' or r!=pathlib.Path.home()/'artifacts/infra-layer/MAIL-07AR/finalization-20261205':raise RuntimeError('TESTBOX_RUN_REQUIRED')
b=r/'work/native-professional3';g=r/'work/ghost-real';g.mkdir(mode=0o700,exist_ok=True);name='mail07ar-ghost-726ad8'
def write(p,v):p.write_text(json.dumps(v) if not isinstance(v,str) else v);p.chmod(0o600)
def run(a,input=None):
 p=subprocess.run(a,input=input,capture_output=True,timeout=240)
 if p.returncode:raise RuntimeError('COMMAND_FAILED '+str(a[:4])+' '+p.stderr.decode()[-300:])
 return p.stdout
passwords=json.loads((b/'keys/client.json').read_text())
if not (g/'owner.json').exists():
 write(g/'owner.json',{'username':'second@oxymot.fr','password':secrets.token_urlsafe(36)});write(g/'smtp-password',passwords['ghost']);write(g/'db-password',secrets.token_urlsafe(36));write(g/'db-root-password',secrets.token_urlsafe(36))
 config={'mail':{'transport':'SMTP','from':'Qualification <contact@oxymot.fr>','options':{'host':'postfix','port':1587,'secure':False,'requireTLS':True,'auth':{'user':'ghost'},'tls':{'servername':'mail.oxymot.fr','rejectUnauthorized':True,'ca':(b/'keys/ca.pem').read_text()},'connectionTimeout':5000,'socketTimeout':10000}}};write(g/'config.json',config)
 env={'NODE_ENV':'production','url':'https://ghost.mail04.invalid/blog/','server__host':'0.0.0.0','server__port':'2368','database__client':'mysql','database__connection__host':'db','database__connection__user':'ghost','database__connection__database':'ghost','database__connection__password_FILE':'/run/secrets/db-password','mail__options__auth__pass_FILE':'/run/secrets/smtp-password','privacy__useGravatar':'false','privacy__useUpdateCheck':'false','privacy__useRpcPing':'false','privacy__useIndexNow':'false','logging__level':'warn'}
 spec={'services':{'db':{'image':'sha256:0ddba19632e40f3bbde85625181aae543d529caccd8f0c0281a0ebac1fbe08f6','environment':{'MYSQL_DATABASE':'ghost','MYSQL_USER':'ghost','MYSQL_ROOT_HOST':'localhost','MYSQL_PASSWORD_FILE':'/run/secrets/db-password','MYSQL_ROOT_PASSWORD_FILE':'/run/secrets/db-root-password'},'volumes':['db:/var/lib/mysql',str(g/'db-password')+':/run/secrets/db-password:ro',str(g/'db-root-password')+':/run/secrets/db-root-password:ro'],'networks':['backend'],'command':['--innodb-buffer-pool-size=134217728','--max-connections=40','--mysqlx=OFF'],'healthcheck':{'test':['CMD-SHELL','MYSQL_PWD=$$(cat /run/secrets/db-password) mysql -h127.0.0.1 -ughost ghost -Nse "SELECT 1" >/dev/null 2>&1'],'interval':'3s','timeout':'5s','retries':40}},'ghost':{'image':'sha256:354ae0723b9e19b3e9262ae06bc717ae24faa84ef5ee80c088d4430ebfc84f8a','environment':env,'volumes':['content:/var/lib/ghost/content',str(g/'config.json')+':/var/lib/ghost/config.production.json:ro',str(g/'db-password')+':/run/secrets/db-password:ro',str(g/'smtp-password')+':/run/secrets/smtp-password:ro'],'networks':{'backend':{},'mail':{'ipv4_address':'10.246.57.10'}},'depends_on':{'db':{'condition':'service_healthy'}}}},'volumes':{'db':{},'content':{}},'networks':{'backend':{'name':name+'-backend','internal':True,'ipam':{'config':[{'subnet':'10.247.57.0/24'}]}},'mail':{'external':True,'name':'mail07ar-prof-f91c9ddb-edge'}}}
 for s in spec['services'].values():s.update(mem_limit='1g',cpus=1.0,pids_limit=256,restart='no',logging={'driver':'json-file','options':{'max-size':'2m','max-file':'2'}})
 write(g/'compose.json',spec)
run(['docker','compose','-p',name,'-f',str(g/'compose.json'),'up','-d'])
def api(action):return json.loads(run(['docker','run','--rm','-i','--network',name+'-backend','--user','1000:1000','--mount',f'type=bind,source={r}/evidence/ghost-api.cjs,target=/lab/ghost-api.cjs,readonly','--mount',f'type=bind,source={g},target=/private','--entrypoint','node','sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36','/lab/ghost-api.cjs'],json.dumps({'action':action}).encode()))
for _ in range(90):
 try:
  result=api('roles')
  if result['status'] in [200,401,403]:break
 except Exception:pass
 time.sleep(2)
if not (g/'setup-ok').exists():
 result=api('setup');assert result['status'] in [200,201],result;write(g/'setup-ok','yes')
result=api('reset');assert result['status'] in [200,201],result
print(json.dumps({'actual_ghost_password_reset':result,'project':name,'Internet_egress':False}),flush=True)
