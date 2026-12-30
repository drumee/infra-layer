'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const guard=require('../../deployment/blog01ir/provider-guard.cjs');
test('standalone provider prototype refuses active and incomplete producer administration',()=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'blog-admin-boundary-'));
 try{
  guard(root);const state=root+'/durable/operator-state';fs.mkdirSync(state,{recursive:true});guard(root);
  fs.mkdirSync(state+'/admin');assert.throws(()=>guard(root),{code:'MANAGED_PROVIDER_ADAPTER_REQUIRED'});
  fs.rmdirSync(state+'/admin');fs.writeFileSync(state+'/admin-bootstrap.json','{}');assert.throws(()=>guard(root),{code:'MANAGED_PROVIDER_ADAPTER_REQUIRED'});
 }finally{fs.rmSync(root,{recursive:true});}
});
