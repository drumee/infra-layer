'use strict';
// Isolated fresh provider fixture ONLY. Not a production rollback command.
const fs=require('node:fs'),cp=require('node:child_process'),path=require('node:path'),os=require('node:os');
if(process.getuid()!==1000||!/^mail.*qualification$/.test(os.hostname()))throw Error('LAB_ONLY');
const G=path.join(os.homedir(),'artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01'),P=G+'/work/provider',B=G+'/work/native';
const api=require(G+'/work/consumer/node_modules/@drumee/infra-layer/capabilities/mail-service'),old=require('/home/lab/debian/profiles/mail/.cache/consumer/node_modules/@drumee/infra-layer/capabilities/mail-service');
const ctx={authorized:true,acceptance:true},report={checks:[],production_modified:false};
const reportFile=G+'/evidence/provider-rollback.json';if(fs.existsSync(reportFile))report.checks=JSON.parse(fs.readFileSync(reportFile)).checks;
function save(){fs.writeFileSync(G+'/evidence/provider-rollback.json',JSON.stringify(report,null,2),{mode:0o600});}
function check(n,v){report.checks.push({name:n,pass:!!v});save();console.log((v?'PASS ':'FAIL ')+n);if(!v)throw Error(n);}
function run(a,input){let p=cp.spawnSync(a[0],a.slice(1),{encoding:'utf8',input});if(p.status){fs.writeFileSync(G+'/evidence/provider-rollback-child-'+Date.now()+'.log',p.stdout+p.stderr,{mode:0o600});throw Error('LAB_CHILD_FAILED');}return p.stdout;}
const read=p=>JSON.parse(fs.readFileSync(p)),state=P+'/service/durable/operator-state/';
let current=read(P+'/service/candidates/'+fs.readFileSync(state+'runtime-revision','utf8').trim()+'/prepared.json');
const cfg=read(P+'/config.json'),pre=read(P+'/config.json.before-blog01ir');
let registry=read(P+'/service/durable/registry/public/current.json');
const resume=process.argv.includes('--resume-domain');
const finish=process.argv.includes('--resume-final');let oldPlan;
if(!finish){
if(!resume){
if(!registry.accounts.find(a=>a.id==='ghost-somanos'&&!a.enabled))throw Error('REVOKED_FIXTURE_REQUIRED');
run(['docker','compose','-p',current.project,'-f',current.compose_file,'up','-d']);
// A native SMTP AUTH probe never submits a message or prints a password.
const probe=`import smtplib,ssl,socket,json,time,pathlib
pw=json.loads(pathlib.Path('/keys/client.json').read_text());ctx=ssl.create_default_context(cafile='/keys/ca.pem')
for i in range(50):
 try:s=smtplib.SMTP('postfix',587,timeout=3);break
 except OSError:time.sleep(.2)
s.ehlo();s._host='mail.oxymot.fr';s.starttls(context=ctx);s.ehlo()
try:s.login('ghost-somanos',pw['ghost-somanos']);raise AssertionError('revoked account accepted')
except smtplib.SMTPAuthenticationError:pass
s.quit();s=smtplib.SMTP('postfix',587,timeout=3);s.ehlo();s._host='mail.oxymot.fr';s.starttls(context=ctx);s.ehlo();s.login('ghost',pw['ghost']);s.quit();print('REVOKED_REJECTED_OLD_ACCOUNT_VALID')`;
check('revoked-credential-rejected-and-old-auth-still-valid',run(['docker','run','--rm','--network','blog01ir-provider-edge','--user','1000:1000','--mount','type=bind,source='+B+'/keys,target=/keys,readonly','--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','-c',probe]).includes('REVOKED_REJECTED'));
const snapshot=api.snapshotMailRegistry(current,ctx);registry.accounts=registry.accounts.filter(a=>a.id!=='ghost-somanos');registry.generation++;delete snapshot.verifiers['ghost-somanos'];
let next=api.planMailService(cfg.service,{registry,secret_sources:cfg.secret_sources});
let prepared=api.prepareMailService(next,{...ctx,verifiers:snapshot.verifiers});api.activateMailRegistry(prepared,{...ctx,expected_generation:registry.generation-1});
}
current=read(P+'/service/candidates/'+fs.readFileSync(state+'runtime-revision','utf8').trim()+'/prepared.json');registry=read(P+'/service/durable/registry/public/current.json');
if(registry.accounts.some(a=>a.id==='ghost-somanos'))throw Error('ACCOUNT_REMOVAL_REQUIRED');
let previous=api.planMailService(cfg.service,{registry,secret_sources:cfg.secret_sources});
const legacyRegistry=structuredClone(registry);delete legacyRegistry.domains;delete legacyRegistry.sender_domains;delete legacyRegistry.domain_states;
let next=api.planMailService(pre.service,{registry:legacyRegistry,secret_sources:pre.secret_sources});
run(['docker','compose','-p',current.project,'-f',current.compose_file,'stop']);
current=api.changeMailDomains(current,previous,next,ctx);
oldPlan=old.planMailService(pre.service,{registry:read(P+'/service/durable/registry/public/current.json'),secret_sources:pre.secret_sources});
current=old.upgradeMailService(current,oldPlan,ctx);
}
oldPlan=old.planMailService(pre.service,{registry:read(P+'/service/durable/registry/public/current.json'),secret_sources:pre.secret_sources});
const digest=require('/home/lab/debian/profiles/mail/.cache/consumer/node_modules/@drumee/infra-layer/capabilities/mail-service/validation').digest;
check('legacy-runtime-code-and-transport-restored',current.transport_digest===digest(oldPlan.spec)&&current.files['policy.js']===digest(fs.readFileSync('/home/lab/debian/profiles/mail/.cache/consumer/node_modules/@drumee/infra-layer/capabilities/mail-service/policy.js','utf8')));
const initial=read(B+'/prepared.json').plan.registry;
check('mailbox-and-alias-identities-preserved',JSON.stringify(oldPlan.registry.mailboxes)===JSON.stringify(initial.mailboxes)&&JSON.stringify(oldPlan.registry.aliases)===JSON.stringify(initial.aliases));
check('original-provider-config-retained-verbatim',fs.readFileSync(P+'/config.json.before-blog01ir').equals(Buffer.from(JSON.stringify(pre))));
run(['/bin/cp','--preserve=all',P+'/config.json.before-blog01ir',P+'/config.restored']);fs.renameSync(P+'/config.restored',P+'/config.json');
check('operator-config-restored-to-original',fs.readFileSync(P+'/config.json').equals(fs.readFileSync(P+'/config.json.before-blog01ir')));
run(['docker','compose','-p',current.project,'-f',current.compose_file,'up','-d']);
old.operateMailService(current,'status',ctx);check('restored-runtime-passes-native-guards',true);
run(['docker','compose','-p',current.project,'-f',current.compose_file,'stop']);
report.status='PASS_PROVIDER_ROLLBACK';save();
