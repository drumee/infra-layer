"use strict";
const test=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),os=require("node:os"),path=require("node:path"),crypto=require("node:crypto");
const M=require("../../capabilities/mail-service"),example=require("../../docs/mail-01/examples/service.valid.json");
function specification(){const s=structuredClone(example);s.security={auth_attempts:8,auth_window_seconds:60};s.mailbox_backup="doveadm-dsync";s.filtering={engine:"rspamd",rspamd_image:"local/filter@sha256:"+"a".repeat(64),redis_image:"local/redis@sha256:"+"b".repeat(64),dns_servers:["10.245.57.53"]};s.networks.private_submission.allowed_sources=["172.30.250.12/32"];return s;}
test("domain tombstones preserve all domains and mailbox data while closing receipt",()=>{
 const p=M.planMailService(specification());const disabled=M.planMailDomainChange(p,{domain:"oxymot.fr",action:"disable"});
 assert.deepEqual(disabled.spec.domains,p.spec.domains);assert.deepEqual(disabled.registry.domains,[]);assert.deepEqual(disabled.registry.mailboxes,p.registry.mailboxes);
 const enabled=M.planMailDomainChange(disabled,{domain:"oxymot.fr",action:"enable"});assert.deepEqual(enabled.registry.domains,["oxymot.fr"]);
 const deleted=M.planMailDomainChange(enabled,{domain:"oxymot.fr",action:"delete"});assert.equal(deleted.spec.domain_states[0].deleted,true);
 assert.throws(()=>M.planMailDomainChange(deleted,{domain:"oxymot.fr",action:"enable"}),{code:"MAIL_DOMAIN_NOT_FOUND"});
});
test("adding a domain preserves images and identities and requires protected key input",()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),"mail-domain-"));fs.chmodSync(dir,0o700);
 try{
  const key=path.join(dir,"key.pem");fs.writeFileSync(key,crypto.generateKeyPairSync("rsa",{modulusLength:2048,privateKeyEncoding:{type:"pkcs8",format:"pem"},publicKeyEncoding:{type:"spki",format:"pem"}}).privateKey,{mode:0o600});
  const p=M.planMailService(specification()),next=M.planMailDomainChange(p,{domain:"other.invalid",action:"create",selector:"second",key_ref:"secret:other/key",key_file:key});
  assert.deepEqual(next.spec.deployment.images,p.spec.deployment.images);assert.equal(next.spec.domains.length,2);assert.equal(next.registry.generation,p.registry.generation);
  assert.throws(()=>M.planMailDomainChange(p,{domain:"bad.invalid",action:"create",selector:"second",key_ref:p.spec.dkim[0].key_ref,key_file:key}),{code:"MAIL_DOMAIN_KEY_CONFLICT"});
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
});
test("professional profiles require the complete security contract and exact source allocations",()=>{
 const s=specification();for(const x of Object.values(s.listeners)){x.enabled=true;x.address="127.0.0.1";}
 const p=M.planMailService(s),receipt={contract:"drumee.mail-professional-activation/1",environment:"controlled",approval_id:crypto.randomUUID(),target_hostname:"testbox",machine_id:"a".repeat(32),docker_version:"29.9.3",transport_digest:require("../../capabilities/mail-service/validation").digest(p.spec),root_dev:1,root_ino:2};
 const c=M.composeMailService(p,{professional:receipt});assert.equal(c.networks.edge.internal,true);assert.equal(c.services.postfix.ports.filter(x=>x.host_ip==="127.0.0.1").length,3);assert.equal(c.services.dovecot.ports[0].published,993);
 assert.throws(()=>M.composeMailService(p,{professional:{...receipt,target_hostname:"production"}}),{code:"MAIL_PROFESSIONAL_LAB_HOST_REQUIRED"});
 assert.throws(()=>M.composeMailService(p,{professional:receipt,acceptance:true}),{code:"MAIL_PROFESSIONAL_APPROVAL_MISMATCH"});
});

test("professional receipts require exactly the approved field set regardless of key order", () => {
 const spec=M.planMailService(specification()).spec;
 const receipt={contract:"drumee.mail-professional-activation/1",environment:"production",approval_id:crypto.randomUUID(),target_hostname:"pilot",machine_id:"a".repeat(32),docker_version:"29.9.3",transport_digest:require("../../capabilities/mail-service/validation").digest(spec),root_dev:1,root_ino:2};
 const professional=require("../../capabilities/mail-service/professional");
 assert.deepEqual(professional.plan(spec,Object.fromEntries(Object.entries(receipt).reverse())),receipt);
 for(const field of Object.keys(receipt)) {
  const missing={...receipt};delete missing[field];
  assert.throws(()=>professional.plan(spec,missing),{code:"MAIL_PROFESSIONAL_APPROVAL_INVALID"});
 }
 assert.throws(()=>professional.plan(spec,{...receipt,extra:true}),{code:"MAIL_PROFESSIONAL_APPROVAL_INVALID"});
});
