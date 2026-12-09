"use strict";
const test=require("node:test"),assert=require("node:assert/strict");
const {transitionScope}=require("../../capabilities/mail-service/domains");
test("identity transition permits only hostname while preserving domains, keys, listeners and storage",()=>{
 const spec={hostname:"mail-pilot.example.test",domains:["example.test"],dkim:[{selector:"one"}],listeners:{smtp25:{enabled:true}},deployment:{root:"/srv/mail"}};
 const renamed={...spec,hostname:"mail.example.test"};
 assert.deepEqual(transitionScope(spec,true),transitionScope(renamed,true));
 for(const field of ["domains","dkim","listeners","deployment"]){const changed=structuredClone(renamed);changed[field]={changed:true};assert.notDeepEqual(transitionScope(spec,true),transitionScope(changed,true));}
 assert.equal(spec.hostname,"mail-pilot.example.test");
 assert.notDeepEqual(transitionScope(spec,false),transitionScope(renamed,false));
});
test("identity planning regenerates the derived registry hostname without mutating accounts",()=>{
 const M=require("../../capabilities/mail-service"),example=require("../../docs/mail-01/examples/service.valid.json");
 const before=M.planMailService(example),after=M.planMailIdentityChange(before,"mail.example.test");
 assert.equal(after.spec.hostname,"mail.example.test");assert.equal(after.registry.service_hostname,"mail.example.test");
 assert.deepEqual(after.registry.mailboxes,before.registry.mailboxes);assert.deepEqual(after.registry.accounts,before.registry.accounts);
 assert.equal(before.registry.service_hostname,before.spec.hostname);
 assert.throws(()=>M.planMailIdentityChange(before,"not a hostname"));
});
test("private submission source updates accept only bounded exact private allocations",()=>{
 const M=require("../../capabilities/mail-service"),example=require("../../docs/mail-01/examples/service.valid.json"),before=M.planMailService(example);
 const after=M.planMailSubmissionSources(before,["172.20.1.4/32"]);
 assert.deepEqual(after.spec.networks.private_submission.allowed_sources,["172.20.1.4/32"]);
 assert.deepEqual(after.registry,before.registry);assert.equal(before.spec.hostname,after.spec.hostname);
 assert.deepEqual(transitionScope(before.spec,false,true),transitionScope(after.spec,false,true));
 assert.notDeepEqual(transitionScope(before.spec,false),transitionScope(after.spec,false));
 for(const sources of [[],["172.20.0.0/16"],["0.0.0.0/0"],["8.8.8.8/32"],["172.20.1.4/32","172.20.1.4/32"]])assert.throws(()=>M.planMailSubmissionSources(before,sources),{code:"MAIL_SUBMISSION_SOURCES_INVALID"});
 const renamed={...after.spec,hostname:"different.example.test"};assert.notDeepEqual(transitionScope(before.spec,false,true),transitionScope(renamed,false,true));
});
