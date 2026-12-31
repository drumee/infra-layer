"use strict";
// Domain lifecycle uses sealed candidates and a cold, recoverable pointer commit.
const fs = require("node:fs"), path = require("node:path");
const F = require("../../lib/filesystem-safety"), V = require("./validation"), Professional = require("./professional");
function plan(api, previous, input) {
  api.checkedPlan(previous);
  if (!previous.spec.security) V.fail("MAIL_DOMAIN_SECURITY_REQUIRED");
  if (!input || Object.keys(input).some(k => !["domain","action","selector","key_ref","key_file"].includes(k)) || !V.hostname(input.domain) || !["create","create-sender","enable","disable","delete","rotate-dkim"].includes(input.action)) V.fail("MAIL_DOMAIN_OPERATION_INVALID");
  const spec = structuredClone(previous.spec), registry = structuredClone(previous.registry), sources = structuredClone(previous.secret_sources);
  spec.domain_states ||= [...spec.domains,...(spec.sender_domains || [])].map(domain => ({domain,enabled:true,deleted:false}));
  let state = spec.domain_states.find(x => x.domain === input.domain);
  if (["create","create-sender"].includes(input.action)) {
    if (state) V.fail("MAIL_DOMAIN_EXISTS");
    state = {domain:input.domain,enabled:true,deleted:false};spec.domain_states.push(state);if(input.action==="create-sender") (spec.sender_domains ||= []).push(input.domain);else spec.domains.push(input.domain);
  } else if (!state || state.deleted) V.fail("MAIL_DOMAIN_NOT_FOUND");
  if (["create","create-sender","rotate-dkim"].includes(input.action)) {
    if (!/^[a-z][a-z0-9-]{0,62}$/.test(input.selector || "") || !/^secret:[a-z][a-z0-9-]*\/[a-z][a-z0-9-]*$/.test(input.key_ref || "") || typeof input.key_file !== "string" || !path.isAbsolute(input.key_file) || path.normalize(input.key_file) !== input.key_file) V.fail("MAIL_DOMAIN_KEY_INVALID");
    if (spec.dkim.some(d => d.key_ref === input.key_ref)) V.fail("MAIL_DOMAIN_KEY_CONFLICT");
    F.read(input.key_file, true);
    spec.dkim = spec.dkim.filter(d => d.domain !== input.domain);
    spec.dkim.push({domain:input.domain,selector:input.selector,key_ref:input.key_ref});
    sources.push({ref:input.key_ref,file:input.key_file});
  }
  if (input.action === "disable") state.enabled = false;
  if (input.action === "enable") state.enabled = true;
  if (input.action === "delete") { state.enabled = false; state.deleted = true; }
  delete registry.domain_states;delete registry.domains;delete registry.sender_domains;
  return api.planMailService(spec,{registry,secret_sources:sources});
}
function identityPlan(api, previous, hostname) {
  api.checkedPlan(previous);
  if (!V.hostname(hostname)) V.fail("MAIL_IDENTITY_HOSTNAME_INVALID");
  const registry=structuredClone(previous.registry);
  delete registry.service_hostname;
  return api.planMailService({...previous.spec,hostname},{registry,secret_sources:previous.secret_sources});
}
function submissionSourcesPlan(api, previous, sources) {
  api.checkedPlan(previous);
  if (!Array.isArray(sources) || sources.length < 1 || sources.length > 8 || new Set(sources).size !== sources.length || sources.some(value=>typeof value!=="string" || !value.endsWith("/32"))) V.fail("MAIL_SUBMISSION_SOURCES_INVALID");
  const spec=structuredClone(previous.spec);spec.networks.private_submission.allowed_sources=[...sources];
  const next=api.planMailService(spec,{registry:previous.registry,secret_sources:previous.secret_sources});
  if (!next.applicable) V.fail("MAIL_SUBMISSION_SOURCES_INVALID");return next;
}
function senderCatalogPlan(api,previous,catalog) {
  api.checkedPlan(previous);
  if(!Array.isArray(catalog)||catalog.length>64)V.fail("MAIL_SENDER_CATALOG_INVALID");
  const names=new Set(),refs=new Set();
  for(const d of catalog){
    if(!d||typeof d!=="object"||![Object.prototype,null].includes(Object.getPrototypeOf(d))||Object.values(Object.getOwnPropertyDescriptors(d)).some(x=>!Object.hasOwn(x,"value")))V.fail("MAIL_SENDER_CATALOG_INVALID");
    if(!d||Object.keys(d).some(k=>!["domain","enabled","deleted","selector","key_ref","key_file"].includes(k))||!V.hostname(d.domain)||previous.spec.domains.includes(d.domain)||names.has(d.domain)||typeof d.enabled!=="boolean"||typeof d.deleted!=="boolean"||d.deleted&&d.enabled||!/^secret:mail-dkim\/[a-z][a-z0-9-]{0,62}$/.test(d.key_ref)||refs.has(d.key_ref)||!/^[a-z][a-z0-9-]{0,62}$/.test(d.selector)||typeof d.key_file!=="string"||!path.isAbsolute(d.key_file)||path.normalize(d.key_file)!==d.key_file)V.fail("MAIL_SENDER_CATALOG_INVALID");
    names.add(d.domain);refs.add(d.key_ref);
  }
  const live=catalog.filter(d=>d.deleted===false);
  if(live.length>8)V.fail("MAIL_SENDER_CATALOG_INVALID");
  const spec=structuredClone(previous.spec),old=new Set(spec.sender_domains||[]),registry=structuredClone(previous.registry);
  const removedRefs=new Set(spec.dkim.filter(k=>old.has(k.domain)).map(k=>k.key_ref));
  spec.dkim=spec.dkim.filter(k=>!old.has(k.domain));
  const states=(spec.domain_states||spec.domains.map(domain=>({domain,enabled:true,deleted:false}))).filter(d=>!old.has(d.domain));
  for(const d of live){F.read(d.key_file,true);spec.dkim.push({domain:d.domain,selector:d.selector,key_ref:d.key_ref});states.push({domain:d.domain,enabled:d.enabled,deleted:false});}
  spec.domain_states=states;
  if(live.length)spec.sender_domains=live.map(d=>d.domain).sort();else delete spec.sender_domains;
  const sources=previous.secret_sources.filter(x=>!removedRefs.has(x.ref));
  for(const d of live){if(sources.some(x=>x.ref===d.key_ref))V.fail("MAIL_DOMAIN_KEY_CONFLICT");sources.push({ref:d.key_ref,file:d.key_file});}
  for(const key of ["domains","sender_domains","domain_states"])delete registry[key];
  return api.planMailService(spec,{registry,secret_sources:sources});
}
function invariant(spec) { const result=structuredClone(spec);for(const field of ["domains","sender_domains","domain_states","dkim"])delete result[field];return result; }
function transitionScope(spec, identityChange, sourceChange = false) {
  if (sourceChange) { const result=structuredClone(spec);delete result.networks.private_submission.allowed_sources;return result; }
  if (!identityChange) return invariant(spec);
  const result = structuredClone(spec); delete result.hostname; return result;
}
function candidates(root, revision, api) {
  if (!/^[a-f0-9]{64}$/.test(revision)) V.fail("MAIL_DOMAIN_JOURNAL_INVALID");
  const p=JSON.parse(F.read(root+"/candidates/"+revision+"/prepared.json"));api.verifyPrepared(p);
  if(p.root!==root)V.fail("MAIL_DOMAIN_JOURNAL_INVALID");return p;
}
function commit(root, prepared, registry) {
  const state=root+"/durable/operator-state";
  F.atomic(root+"/durable/registry/private/active.conf",F.read(path.dirname(prepared.compose_file)+"/config/dovecot.conf",false));
  F.atomic(root+"/durable/registry/public/current.json",JSON.stringify(registry));
  F.atomic(state+"/transport-digest",prepared.transport_digest);
  F.atomic(state+"/runtime-revision",prepared.revision);
  F.atomic(state+"/prepared.json",JSON.stringify(prepared));
}
function assertReleasedRecovery(root,code="MAIL_RECOVERY_REQUIRED") {
  const file=root+"/recovery-fence.json";
  if(!fs.existsSync(file))return;
  const fence=JSON.parse(F.read(file)),stat=fs.statSync(root);
  if(fence.phase!=="released"||fence.device!==stat.dev||fence.inode!==stat.ino)V.fail(code);
}
function change(api, current, previous, next, context) {
  if (context?.identity_change === true && context?.submission_sources_change === true) V.fail("MAIL_DOMAIN_SCOPE_MISMATCH");
  if(context?.authorized!==true||(!current.professional_activation && context.acceptance!==true)||current.private_activation)V.fail("MAIL_DOMAIN_TARGET_QUALIFICATION_REQUIRED");
  if (current.professional_activation) Professional.prepared(current,context,api.nativeCommand);
  api.checkedPlan(previous);api.checkedPlan(next);api.verifyPrepared(current);api.verifyRuntime(current);
  if (current.transport_digest!==V.digest(previous.spec)||V.digest(transitionScope(previous.spec,context.identity_change === true,context.submission_sources_change === true))!==V.digest(transitionScope(next.spec,context.identity_change === true,context.submission_sources_change === true)))V.fail("MAIL_DOMAIN_SCOPE_MISMATCH");
  if (context.runtime_upgrade === true && V.digest(previous.spec) !== V.digest(next.spec)) V.fail("MAIL_DOMAIN_SCOPE_MISMATCH");
  if (context.runtime_upgrade !== true && current.files["policy.js"] !== V.digest(fs.readFileSync(__dirname + "/policy.js","utf8"))) V.fail("MAIL_DOMAIN_RUNTIME_UPGRADE_REQUIRED");
  if (context.runtime_upgrade !== true) for (const [name,content] of Object.entries(previous.artifacts)) if (current.files["config/"+name] !== V.digest(content)) V.fail("MAIL_DOMAIN_RUNTIME_UPGRADE_REQUIRED");

  const identities=r=>({mailboxes:r.mailboxes,aliases:r.aliases,accounts:r.accounts,generation:r.generation});
  if(V.digest(identities(previous.registry))!==V.digest(identities(next.registry)))V.fail("MAIL_DOMAIN_SCOPE_MISMATCH");
  return api.lock(current.root,()=>{
    const root=current.root,state=root+"/durable/operator-state",journal=state+"/domain-transition.json";
    assertReleasedRecovery(root);
    if(fs.existsSync(root+"/durable/registry/public/admission-closed")||fs.existsSync(journal)&&JSON.parse(F.read(journal)).phase!=="completed")V.fail("MAIL_RECOVERY_REQUIRED");
    if(api.docker(["ps","-q","--filter","label=com.docker.compose.project="+current.project]).trim())V.fail("MAIL_DOMAIN_STOP_REQUIRED");
    const registry=JSON.parse(F.read(root+"/durable/registry/public/current.json"));
    if(V.digest(registry)!==V.digest(previous.registry)||F.read(state+"/runtime-revision").toString()!==current.revision)V.fail("MAIL_DOMAIN_SCOPE_MISMATCH");
    const {active,verifiers}=api.snapshot(current,registry);
    const receipt={contract:"drumee.mail-domain-transition/1",from:current.revision,to:next.revision,phase:"preparing"};
    F.atomic(journal,JSON.stringify(receipt));
    const binding=(current.compose.services.postfix.ports||[]).some(p=>p.target===current.private_port);
    const nextApproval = current.professional_activation ? (context.next_professional || (context.runtime_upgrade === true ? current.professional_activation : {...current.professional_activation,transport_digest:V.digest(next.spec),approval_id:require("node:crypto").randomUUID()})) : null;
    const prepared=api.prepareMailService(next,{authorized:true,...(current.professional_activation?{professional:nextApproval}:{acceptance:true,private_bind:binding}),verifiers});
    if(V.digest(prepared.storage)!==V.digest(current.storage)||V.digest(prepared.mailbox_identities)!==V.digest(active.mailbox_identities)||V.digest(prepared.private_files)!==V.digest(active.private_files))V.fail("MAIL_DOMAIN_SCOPE_MISMATCH");
    if (context.runtime_upgrade === true) {
      const keys=p=>Object.fromEntries(Object.entries(p.files).filter(([name])=>name.startsWith("keys/")&&!name.startsWith("keys/tls/")));
      if (V.digest(keys(prepared))!==V.digest(keys(current))) V.fail("MAIL_DOMAIN_SCOPE_MISMATCH");
      const live=api.readTLS(root);
      for(const [name,hash] of Object.entries(live.seal.files))if(prepared.files["keys/tls/"+name]!==hash)V.fail("MAIL_DOMAIN_SCOPE_MISMATCH");
    }
    F.atomic(journal,JSON.stringify({...receipt,phase:"prepared"}));
    api.docker(["compose","-p",current.project,"-f",current.compose_file,"rm","-f"]);
    F.atomic(journal,JSON.stringify({...receipt,phase:"committing"}));commit(root,prepared,next.registry);
    F.atomic(journal,JSON.stringify({...receipt,phase:"completed"}));
    return {...prepared};
  });
}
function recover(api,current,decision,context) {
  if(context?.authorized!==true||(!current.professional_activation && context.acceptance!==true)||current.private_activation||!["rollback","commit"].includes(decision))V.fail("MAIL_DOMAIN_RECOVERY_UNAUTHORIZED");
  if (current.professional_activation) Professional.prepared(current,context,api.nativeCommand);
  api.verifyPrepared(current);api.verifyRuntime(current);
  return api.lock(current.root,()=>{
    if(api.docker(["ps","-q","--filter","label=com.docker.compose.project="+current.project]).trim())V.fail("MAIL_DOMAIN_STOP_REQUIRED");
    const file=current.root+"/durable/operator-state/domain-transition.json",j=JSON.parse(F.read(file));
    if(j.contract!=="drumee.mail-domain-transition/1"||!["preparing","prepared","committing"].includes(j.phase)||j.from!==current.revision)V.fail("MAIL_DOMAIN_JOURNAL_INVALID");
    const selected=candidates(current.root,decision==="commit"?j.to:j.from,api),registry=JSON.parse(F.read(path.dirname(selected.compose_file)+"/registry.json"));
    if (selected.professional_activation) Professional.prepared(selected,{professional:decision === "rollback" ? context.professional : (context.next_professional || selected.professional_activation)},api.nativeCommand);
    // Both sides retain the same credential generation and durable identities.
    if(selected.registry_generation!==current.registry_generation||V.digest(selected.storage)!==V.digest(current.storage))V.fail("MAIL_DOMAIN_SCOPE_MISMATCH");
    api.docker(["compose","-p",current.project,"-f",current.compose_file,"rm","-f"]);
    commit(current.root,selected,registry);F.atomic(file,JSON.stringify({...j,phase:"completed",recovery:decision}));return selected;
  });
}
module.exports={plan,identityPlan,submissionSourcesPlan,senderCatalogPlan,change,recover,transitionScope,assertReleasedRecovery};
