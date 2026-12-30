'use strict';
// Dedicated fresh legacy fixture; existing projects are never selected.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),crypto=require('node:crypto'),os=require('node:os');
if(process.getuid()!==1000||!/^mail.*qualification$/.test(os.hostname()))throw Error('LAB_ONLY');
const G=path.join(os.homedir(),'artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01'),B=G+'/work/native',P=G+'/work/provider';const resume=process.argv.includes('--resume');if(!resume)fs.mkdirSync(P,{mode:0o700});
const oldRoot='/home/lab/debian/profiles/mail/.cache/consumer/node_modules/@drumee/infra-layer',newRoot=G+'/work/consumer/node_modules/@drumee/infra-layer';
const old=require(oldRoot+'/capabilities/mail-service'),api=require(newRoot+'/capabilities/mail-service');
const base=JSON.parse(fs.readFileSync(B+'/prepared.json')),input=JSON.parse(fs.readFileSync(B+'/input.json'));const spec=structuredClone(base.plan.spec),registry=structuredClone(base.plan.registry);
delete spec.sender_domains;spec.domain_states=spec.domain_states.filter(x=>spec.domains.includes(x.domain));spec.dkim=spec.dkim.filter(x=>spec.domains.includes(x.domain));
registry.accounts=registry.accounts.filter(x=>['ghost','oxymotion'].includes(x.id));delete registry.sender_domains;
spec.deployment={...spec.deployment,id:'blog01ir-provider',project:'blog01ir-provider',root:P+'/service',backup_root:P+'/backups'};
spec.networks={...spec.networks,edge_subnet:'10.247.71.0/24',edge_gateway:'10.247.71.1',dns_servers:['10.247.68.53'],private_submission:{address:'10.247.71.1',port:1587,allowed_sources:['10.247.71.10/32']}};
const sources=base.plan.secret_sources.filter(x=>x.ref!=='secret:mail-dkim/journal');
const legacy=old.planMailService(spec,{registry,secret_sources:sources});if(!legacy.applicable)throw Error('LEGACY_PLAN_INVALID');
const prepared=resume?(fs.existsSync(P+'/legacy-prepared.json')?JSON.parse(fs.readFileSync(P+'/legacy-prepared.json')):old.prepareMailService(legacy,{authorized:true,acceptance:true,verifiers:input.verifiers})):old.prepareMailService(legacy,{authorized:true,acceptance:true,verifiers:input.verifiers});if(!resume)fs.writeFileSync(P+'/legacy-prepared.json',JSON.stringify(prepared),{mode:0o600});
const config={service:legacy.spec,secret_sources:sources,acceptance:true};const cfg=P+'/config.json';if(!resume)fs.writeFileSync(cfg,JSON.stringify(config),{mode:0o400});
const report={checks:[],production_modified:false};
function save(){fs.writeFileSync(G+'/evidence/provider-life.json',JSON.stringify(report,null,2),{mode:0o600});}
function check(name,v){report.checks.push({name,pass:!!v});save();if(!v)throw Error(name);console.log('PASS '+name);}
function run(a){const p=cp.spawnSync(a[0],a.slice(1),{encoding:'utf8'});if(p.status){fs.writeFileSync(G+'/evidence/provider-child-'+Date.now()+'.log',p.stdout+p.stderr,{mode:0o600});throw Error('PROVIDER_CHILD_FAILED');}return p.stdout;}
if(!resume)run(['docker','compose','-p',prepared.project,'-f',prepared.compose_file,'up','-d']);
const before=JSON.parse(run(['docker','inspect',...run(['docker','ps','-aq','--filter','label=com.docker.compose.project=blog01ir-provider']).trim().split('\n')]));
check('legacy-smtp-provider-starts',before.length===4);
run(['docker','compose','-p',prepared.project,'-f',prepared.compose_file,'stop']);
const cli=G+'/work/src/deployment/blog01ir/provider.cjs';
run(['node',cli,'enroll','--config',cfg,'--sdk-root',newRoot,'--account','ghost-somanos','--sender','contact@somanos.test','--selector','journal','--key-file',B+'/keys/journal.pem','--execute']);
let updated=JSON.parse(fs.readFileSync(cfg)),active=JSON.parse(fs.readFileSync(P+'/service/durable/operator-state/prepared.json'));
check('cold-sdk-upgrade-and-sender-domain-enrollment',updated.service.sender_domains.includes('somanos.test')&&updated.service.domains.join(',')==='oxymot.fr');
check('original-config-preimage-preserved',fs.existsSync(cfg+'.before-blog01ir')&&JSON.parse(fs.readFileSync(cfg+'.before-blog01ir')).service.sender_domains===undefined);
check('readonly-config-mode-preserved',(fs.statSync(cfg).mode&0o777)===0o400);
run(['docker','compose','-p',active.project,'-f',active.compose_file,'up','-d']);
for(let i=0;i<80;i++){
 const p=cp.spawnSync('docker',['inspect','--format','{{.State.Health.Status}}','blog01ir-provider-postfix-1'],{encoding:'utf8'});
 if(p.stdout.trim()==='healthy')break;Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,100);
}
const passwords=JSON.parse(fs.readFileSync(B+'/keys/client.json')),pw=P+'/password';fs.writeFileSync(pw,passwords['ghost-somanos'],{mode:0o600});
run(['node',cli,'account','--config',cfg,'--sdk-root',newRoot,'--account','ghost-somanos','--sender','contact@somanos.test','--password-file',pw,'--execute']);
let r=JSON.parse(fs.readFileSync(P+'/service/durable/registry/public/current.json'));
const a=r.accounts.find(x=>x.id==='ghost-somanos');check('dedicated-account-with-envelope-author-and-quota',a&&a.envelope_from.join(',')==='contact@somanos.test'&&a.header_from.join(',')==='contact@somanos.test'&&a.submission_limits.per_day===100);
check('other-identities-remain',r.mailboxes.length===2&&r.accounts.some(x=>x.id==='ghost'&&x.enabled)&&r.accounts.some(x=>x.id==='oxymotion'&&x.enabled));
run(['node',cli,'revoke','--config',cfg,'--sdk-root',newRoot,'--account','ghost-somanos','--sender','contact@somanos.test','--execute']);
r=JSON.parse(fs.readFileSync(P+'/service/durable/registry/public/current.json'));check('revocation-independent',!r.accounts.find(x=>x.id==='ghost-somanos').enabled&&r.accounts.find(x=>x.id==='ghost').enabled);
active=JSON.parse(fs.readFileSync(P+'/service/durable/operator-state/prepared.json'));run(['docker','compose','-p',active.project,'-f',active.compose_file,'stop']);
report.status='PASS_PROVIDER_LIFECYCLE';save();
