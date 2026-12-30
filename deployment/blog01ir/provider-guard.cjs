'use strict';
const fs=require('node:fs');
// The standalone prototype must not bypass a producer-owned administrative journal.
module.exports=function assertStandaloneRegistry(root){
  const state=root+'/durable/operator-state/';
  if(fs.existsSync(state+'admin')||fs.existsSync(state+'admin-bootstrap.json')){
    throw Object.assign(new Error('MANAGED_PROVIDER_ADAPTER_REQUIRED'),{code:'MANAGED_PROVIDER_ADAPTER_REQUIRED'});
  }
};
