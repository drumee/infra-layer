'use strict';
// Explicit SMTP-provider maintenance only. Never called by Ghost or its lifecycle.
// This tool never stops/starts a service, creates keys, changes DNS or sends mail.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),os=require('node:os');
const {spawnSync}=require('node:child_process');
const args=process.argv.slice(2),action=args.shift(),execute=args.includes('--execute');
const value=k=>{const i=args.indexOf(k);return i<0?undefined:args[i+1];};
if(!['enroll','account','revoke'].includes(action))throw Error('ACTION_INVALID');
function safe(file){const p=path.resolve(file);for(let n=p;;n=path.dirname(n)){const s=fs.lstatSync(n);if(s.isSymbolicLink()||![0,process.getuid()].includes(s.uid)||s.mode&0o022)throw Error('UNSAFE_PATH');if(path.dirname(n)===n)break;}return p;}
function read(p){p=safe(p);const s=fs.statSync(p);if(!s.isFile()||s.nlink!==1)throw Error('UNSAFE_FILE');return fs.readFileSync(p);}
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const configFile=safe(value('--config')),cfg=JSON.parse(read(configFile)),sdk=safe(value('--sdk-root'));
const api=require(path.join(sdk,'capabilities/mail-service'));
const root=cfg.service.deployment.root;
require('./provider-guard.cjs')(root); // no direct native projection on managed production
const revision=read(root+'/durable/operator-state/runtime-revision').toString().trim();if(!/^[a-f0-9]{64}$/.test(revision))throw Error('RUNTIME_REVISION_INVALID');
let current=JSON.parse(read(root+'/candidates/'+revision+'/prepared.json'));
function context(){
 if(cfg.professional_activation){const b=read(cfg.professional_activation.file);if(hash(b)!==cfg.professional_activation.sha256)throw Error('APPROVAL_FINGERPRINT_MISMATCH');return {authorized:true,professional:JSON.parse(b)};}
 if(cfg.acceptance===true&&/^mail[a-z0-9-]*qualification$/.test(os.hostname()))return {authorized:true,acceptance:true};
 throw Error('QUALIFIED_PROVIDER_TARGET_REQUIRED');
}
const ctx=context();
api.operateMailService(current,'status',ctx); // unchanged native target, storage and TLS guards
let registry=JSON.parse(read(root+'/durable/registry/public/current.json'));
let previous=api.planMailService(cfg.service,{registry,secret_sources:cfg.secret_sources});
if(!previous.applicable)throw Error('CURRENT_PLAN_INVALID');
const sender=value('--sender'),domain=sender?.split('@')[1],account=value('--account');
if(!/^[a-z][a-z0-9-]{0,62}$/.test(account||'')||!/^[-a-z0-9._]+@[-a-z0-9.]+$/.test(sender||''))throw Error('IDENTITY_REQUIRED');
const summary={action,account,sender,targetChanges:false,requiresColdProviderWindow:action==='enroll',ghostLifecycleCalled:false,dnsChanged:false,messagesSent:0};
if(!execute){console.log(JSON.stringify({...summary,execute:false,fromRevision:current.revision,fromRegistryGeneration:registry.generation}));process.exit(0);}
function atomic(file,bytes,mode=0o600){
 const tmp=file+'.blog01ir-'+crypto.randomUUID();fs.writeFileSync(tmp,bytes,{mode,flag:'wx'});const fd=fs.openSync(tmp,'r');fs.fsyncSync(fd);fs.closeSync(fd);fs.renameSync(tmp,file);const d=fs.openSync(path.dirname(file),'r');fs.fsyncSync(d);fs.closeSync(d);
}
function saveConfig(next,receipt){
 const backup=configFile+'.before-blog01ir';if(!fs.existsSync(backup))fs.copyFileSync(configFile,backup,fs.constants.COPYFILE_EXCL);
 const nextCfg={...cfg,service:next.spec,secret_sources:next.secret_sources};
 if(receipt){const p=root+'/durable/operator-state/blog01ir-provider-approval.json';const b=Buffer.from(JSON.stringify(receipt));atomic(p,b,0o400);nextCfg.professional_activation={file:p,sha256:hash(b)};}
 // Preserve original owner/group/mode and xattrs via a private sibling copy.
 const tmp=configFile+'.blog01ir-'+crypto.randomUUID();const copy=spawnSync('/bin/cp',['--preserve=all','--no-dereference',configFile,tmp]);if(copy.status)throw Error('CONFIG_PREIMAGE_COPY_FAILED');
 const st=fs.statSync(configFile);fs.chmodSync(tmp,(st.mode&0o7777)|0o200);fs.writeFileSync(tmp,JSON.stringify(nextCfg,null,2));fs.chmodSync(tmp,st.mode&0o7777);fs.chownSync(tmp,st.uid,st.gid);const fd=fs.openSync(tmp,'r');fs.fsyncSync(fd);fs.closeSync(fd);fs.renameSync(tmp,configFile);
}
if(action==='enroll'){
 if((cfg.service.domains||[]).includes(domain))throw Error('RECEIVING_DOMAIN_ROLE_CONFLICT');
 if((cfg.service.sender_domains||[]).includes(domain))throw Error('SENDER_ALREADY_ENROLLED: inspect rather than reapply');
 const running=spawnSync('/usr/bin/docker',['ps','-q','--filter','label=com.docker.compose.project='+current.project],{encoding:'utf8'});if(running.status||running.stdout.trim())throw Error('EXPLICIT_PROVIDER_COLD_WINDOW_REQUIRED');
 // First install the targeted SDK runtime projection without a transport change.
 current=api.upgradeMailService(current,previous,ctx);
 const next=api.planMailDomainChange(previous,{domain,action:'create-sender',selector:value('--selector'),key_ref:'secret:mail-dkim/'+account,key_file:safe(value('--key-file'))});
 current=api.changeMailDomains(current,previous,next,{...ctx,...(current.professional_activation?{professional:current.professional_activation}:{})});
 saveConfig(next,current.professional_activation);
}else{
 const snapshot=api.snapshotMailRegistry(current,ctx);registry=JSON.parse(read(root+'/durable/registry/public/current.json'));const nextRegistry=structuredClone(registry);nextRegistry.generation++;
 if(action==='account'){
  if(registry.accounts.some(x=>x.id===account))throw Error('ACCOUNT_EXISTS');
  const file=safe(value('--password-file'));if(fs.statSync(file).mode&0o077)throw Error('PASSWORD_MODE_UNSAFE');
  const secret=read(file).toString().trim();if(secret.length<32||/[\r\n\0]/.test(secret))throw Error('PASSWORD_INVALID');
  const image=cfg.service.deployment.images.dovecot.split('@').at(-1);
  const p=spawnSync('/usr/bin/docker',['run','--rm','-i','--network','none','--entrypoint','doveadm',image,'pw','-s','ARGON2ID'],{input:secret+'\n'+secret+'\n',encoding:'utf8'});if(p.status||!p.stdout.trim().startsWith('{ARGON2ID}'))throw Error('VERIFIER_GENERATION_FAILED');
  snapshot.verifiers[account]=p.stdout.trim();
  nextRegistry.accounts.push({id:account,enabled:true,credential_generation:1,envelope_from:[sender],header_from:[sender],submission_limits:{per_minute:10,per_day:100,max_recipients:5}});
 }else{
  const a=nextRegistry.accounts.find(x=>x.id===account);if(!a||a.envelope_from.length!==1||a.envelope_from[0]!==sender)throw Error('ACCOUNT_SCOPE_MISMATCH');a.enabled=false;a.credential_generation++;
 }
 const next=api.planMailService(cfg.service,{registry:nextRegistry,secret_sources:cfg.secret_sources});
 const prepared=api.prepareMailService(next,{...ctx,verifiers:snapshot.verifiers});api.activateMailRegistry(prepared,{...ctx,expected_generation:registry.generation});
}
console.log(JSON.stringify({...summary,targetChanges:true,completed:true}));
