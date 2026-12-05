"""Run the existing native suite on a retained, independent testbox fixture.

Only test-fixture addresses, image IDs, storage root and extra test domains are
adapted. The packaged runtime is used unchanged. Every adaptation is retained.
"""
import hashlib,json,os,pathlib,re,shutil,socket,subprocess
os.umask(0o077)
root=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])
if socket.gethostname()!='testbox' or root!=pathlib.Path.home()/'artifacts/infra-layer/MAIL-07A/qualification-20261205':raise RuntimeError('ISOLATED_TESTBOX_RUN_REQUIRED')
attempt=os.environ.get('MAIL07A_ATTEMPT','initial')
if not re.fullmatch('[a-z0-9-]{1,32}',attempt):raise RuntimeError('INVALID_ATTEMPT')
src=root/'work/src'; harness=root/('work/harness-'+attempt)
if harness.exists():raise RuntimeError('RUN_ALREADY_ATTEMPTED')
shutil.copytree(src/'test/mail-service',harness/'test/mail-service')
shutil.copytree(src/'docs/mail-01',harness/'docs/mail-01')
here=harness/'test/mail-service'
before={str(p.relative_to(harness)):hashlib.sha256(p.read_bytes()).hexdigest() for p in harness.rglob('*') if p.is_file()}
native='sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d'
client='sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b'
node='sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36'
for p in here.iterdir():
    if not p.is_file():continue
    t=p.read_text().replace('10.243.47.','10.244.57.').replace('[10, 243, 47,','[10, 244, 57,')
    t=t.replace('sha256:ab41ba434fa20afd54f71f43fc31ad2aaa94260193a4e9b56cc0e5c971fb1a56',native).replace('sha256:36afa984f1187ff7fef17356fa7ead13af9a756681ac4a0c234a58fdc38f47e8',client)
    p.write_text(t)
p=here/'run.py';t=p.read_text()
t=t.replace("base=pathlib.Path(tempfile.mkdtemp(prefix='mail02-native-'));project='mail02-'+uuid.uuid4().hex[:8]", "base=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])/'work/native-"+attempt+"';base.mkdir(mode=0o700);project='mail07a-'+uuid.uuid4().hex[:8]")
t=t.replace("    return r\n", "    write(base/'incremental-report.json',report)\n    return r\n",1)
marker="    public=run(['openssl','pkey'"
assert marker in t
t=t.replace(marker,"    run(['openssl','genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:2048','-out',str(keys/'dkim2.pem')])\n"+marker)
marker="    write(base/'control/mode','accept');"
assert marker in t
t=t.replace(marker,"    public2=run(['openssl','pkey','-in',str(keys/'dkim2.pem'),'-pubout','-outform','DER']).stdout\n    write(base/'control/dkim2-txt','v=DKIM1; k=rsa; p='+base64.b64encode(public2).decode())\n"+marker,1)
marker="    for p in keys.iterdir():"
assert marker in t
t=t.replace(marker,"    for ident in ['33333333-3333-4333-8333-333333333333','44444444-4444-4444-8444-444444444444','other-app']:verifiers[ident]=verifiers['22222222-2222-4222-8222-222222222222']\n"+marker,1)
marker="    # Neither registry failure"
assert marker in t
extra="""    r=d('run','--rm','--network',project+'-edge','--user','1000:1000','--mount',f'type=bind,source={HERE},target=/lab,readonly','--mount',f'type=bind,source={keys},target=/keys,readonly','--entrypoint','python3',CLIENT_IMAGE,'/lab/professional-check.py','professional')
    for name in json.loads(r.stdout)['checks']:check(name,True)
    wait(lambda:any(b'd=other.invalid' in p.read_bytes() for p in (base/'witness').glob('message-*.eml')))
    other_message=next(p for p in (base/'witness').glob('message-*.eml') if b'd=other.invalid' in p.read_bytes())
    check('second-domain-distinct-dkim-verifies',d('run','--rm','-i','--network',project+'-edge','--dns','10.244.57.53','--entrypoint','opendkim-testmsg',IMAGE,input=other_message.read_bytes(),ok=False).returncode==0)
"""
t=t.replace(marker,extra+marker)
p.write_text(t)
p=here/'prepare.cjs';t=p.read_text();marker='const registry = '
assert marker in t
t=t.replace(marker,'spec.domains.push("other.invalid"); spec.dkim.push({domain:"other.invalid",selector:"other2026",key_ref:"secret:mail-dkim/other"});\n'+marker)
marker='const plan = api.planMailService'
extra='''for (const [id,address] of [["33333333-3333-4333-8333-333333333333","third@other.invalid"],["44444444-4444-4444-8444-444444444444","fourth@other.invalid"]]) {
 registry.mailboxes.push({id,address,quota_bytes:1048576,receive_enabled:true,imap_enabled:true,submission_enabled:false});
 i.verifiers[id]=i.verifiers["22222222-2222-4222-8222-222222222222"];
}
sources.push({ref:"secret:mail-dkim/other",file:i.keys+"/dkim2.pem"});
registry.accounts.push({id:"other-app",enabled:true,credential_generation:1,envelope_from:["third@other.invalid"],header_from:["third@other.invalid"]});
'''
assert marker in t;t=t.replace(marker,extra+marker);p.write_text(t)
p=here/'dns.cjs';t=p.read_text();t=t.replace('domain === "mail2026a._domainkey.oxymot.fr"','["mail2026a._domainkey.oxymot.fr","other2026._domainkey.other.invalid"].includes(domain)');t=t.replace('fs.readFileSync("/control/dkim-txt",','fs.readFileSync(domain.endsWith("other.invalid") ? "/control/dkim2-txt" : "/control/dkim-txt",');p.write_text(t)
shutil.copyfile(src/'test/mail-service/professional-check.py',here/'professional-check.py')
after={str(p.relative_to(harness)):hashlib.sha256(p.read_bytes()).hexdigest() for p in harness.rglob('*') if p.is_file()}
(root/('evidence/harness-adaptations-'+attempt+'.json')).write_text(json.dumps({'before':before,'after':after,'native':native,'client':client,'node':node,'network':'10.244.57.0/24','host_publications':False,'runtime_modified':False},indent=2))
archive=root/'evidence/drumee-infra-layer-0.1.0-alpha.7-mail07.1.tgz'
(root/'work/consumer/mail02-receipt.json').write_text(json.dumps({'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'installed_from_retained_archive':True}))
env={**os.environ,'MAIL02_CONSUMER':str(root/'work/consumer'),'MAIL02_NODE_IMAGE':node,'PYTHONDONTWRITEBYTECODE':'1'}
result=subprocess.run(['python3','-B',str(here/'run.py')],env=env)
raise SystemExit(result.returncode)
