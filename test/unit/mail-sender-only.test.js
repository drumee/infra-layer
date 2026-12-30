'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const api=require('../../capabilities/mail-service');
const original=require('../../docs/mail-01/examples/service.valid.json');
function fixture(){
 const spec=structuredClone(original);
 spec.sender_domains=['somanos.test'];
 spec.dkim.push({domain:'somanos.test',selector:'journal',key_ref:'secret:mail-dkim/journal'});
 const registry={contract:'drumee.mail-registry/1',generation:1,mailboxes:[],aliases:[],accounts:[{id:'ghost-somanos',enabled:true,credential_generation:1,envelope_from:['contact@somanos.test'],header_from:['contact@somanos.test'],submission_limits:{per_minute:10,per_day:100,max_recipients:5}}]};
 return {spec,registry};
}
test('sender-only domain does not become local receiving, alias or mailbox authority',()=>{
 const {spec,registry}=fixture();const p=api.planMailService(spec,{registry});
 assert.equal(p.applicable,true);assert.deepEqual(p.registry.domains,['oxymot.fr']);assert.deepEqual(p.registry.sender_domains,['somanos.test']);
 assert.match(p.artifacts['signing-table'],/somanos\.test/);
 assert.throws(()=>api.planMailService(spec,{registry:{...registry,mailboxes:[{id:'11111111-1111-4111-8111-111111111111',address:'contact@somanos.test',quota_bytes:1048576,receive_enabled:true,imap_enabled:true,submission_enabled:false}]}}),{code:'MAIL_MAILBOX_INVALID'});
});
test('duplicate domain roles, incomplete DKIM and unregistered external principals fail closed',()=>{
 const {spec,registry}=fixture();let s=structuredClone(spec);s.sender_domains=['oxymot.fr'];assert.equal(api.validateMailService(s).valid,false);
 s=structuredClone(spec);s.dkim.pop();assert.equal(api.validateMailService(s).valid,false);
 registry.accounts[0].envelope_from=['evil@arbitrary.test'];assert.throws(()=>api.planMailService(spec,{registry}),{code:'MAIL_ACCOUNT_INVALID'});
});
test('quota schema bounds, exact fields and immutable input',()=>{
 const {spec,registry}=fixture();const before=JSON.stringify({spec,registry});api.planMailService(spec,{registry});assert.equal(JSON.stringify({spec,registry}),before);
 for(const limits of [{per_minute:0,per_day:100,max_recipients:5},{per_minute:61,per_day:100,max_recipients:5},{per_minute:10,per_day:1001,max_recipients:5},{per_minute:10,per_day:100,max_recipients:21},{per_minute:10,per_day:100,max_recipients:5,extra:true}]){const r=structuredClone(registry);r.accounts[0].submission_limits=limits;assert.throws(()=>api.planMailService(spec,{registry:r}),{code:'MAIL_ACCOUNT_LIMIT_INVALID'});}
});
