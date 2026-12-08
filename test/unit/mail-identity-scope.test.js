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
