'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const M=require('../../capabilities/mail-service'),spec=require('../../docs/mail-01/examples/service.valid.json');
test('maintenance accepts only a released recovery fence bound to the exact storage',()=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'mail08-recovery-')),file=root+'/recovery-fence.json',guard=require('../../capabilities/mail-service/domains').assertReleasedRecovery,stat=fs.statSync(root);
 try{
  guard(root);
  const released={phase:'released',device:stat.dev,inode:stat.ino};
  for(const fence of [{...released,phase:'captured'},{...released,phase:'restoring'},{...released,inode:stat.ino+1},{...released,device:stat.dev+1}]){fs.writeFileSync(file,JSON.stringify(fence),{mode:0o600});assert.throws(()=>guard(root),{code:'MAIL_RECOVERY_REQUIRED'});}
  fs.writeFileSync(file,JSON.stringify(released));guard(root);assert.equal(fs.existsSync(file),true);
 }finally{fs.rmSync(root,{recursive:true});}
});
test('versioned native administration contract is additive and returned independently',()=>{
 const a=M.getMailAdministrationContract();assert.equal(a.contract,'drumee.mail-administration/2');assert.deepEqual(a.schema_versions,[0,2]);a.schema_versions.push(99);assert.deepEqual(M.getMailAdministrationContract().schema_versions,[0,2]);
});
test('authoritative sender catalog plans add, disable and retire a domain without creating mailboxes',()=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'sender-catalog-')),key=root+'/key';fs.writeFileSync(key,'synthetic plan-only input',{mode:0o600});
 try{
  const old=M.planMailService(spec),d={domain:'sender.test',enabled:true,deleted:false,selector:'mail08',key_ref:'secret:mail-dkim/application',key_file:key};
  const added=M.planMailSenderCatalog(old,[d]);assert.equal(added.applicable,true);assert.deepEqual(added.spec.domains,spec.domains);assert.deepEqual(added.registry.mailboxes,[]);assert.deepEqual(added.registry.domains,['oxymot.fr']);assert.deepEqual(added.spec.sender_domains,['sender.test']);assert.match(added.artifacts['signing-table'],/sender\.test/);
  const disabled=M.planMailSenderCatalog(added,[{...d,enabled:false}]);assert.equal(disabled.spec.domain_states.find(x=>x.domain===d.domain).enabled,false);
  const retired=M.planMailSenderCatalog(disabled,[]);assert.equal(retired.spec.sender_domains,undefined);assert.equal(retired.spec.dkim.some(x=>x.domain===d.domain),false);assert.equal(retired.secret_sources.some(x=>x.ref===d.key_ref),false);
  assert.throws(()=>M.planMailSenderCatalog(old,[{...d,domain:'oxymot.fr'}]),{code:'MAIL_SENDER_CATALOG_INVALID'});
  assert.throws(()=>M.planMailSenderCatalog(old,[{...d,enabled:true,deleted:true}]),{code:'MAIL_SENDER_CATALOG_INVALID'});
 }finally{fs.rmSync(root,{recursive:true});}
});
test('accessor catalog cannot execute as configuration',()=>{
 const old=M.planMailService(spec);let called=false;const d={get deleted(){called=true;return false;}};
 assert.throws(()=>M.planMailSenderCatalog(old,[d]),{code:'MAIL_SENDER_CATALOG_INVALID'});assert.equal(called,false);
});
