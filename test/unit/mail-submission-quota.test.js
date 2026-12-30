'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),net=require('node:net'),{once}=require('node:events');
const {startPolicy}=require('../../capabilities/mail-service/policy');
const api=require('../../capabilities/mail-service');
test('administrative verifier snapshot refuses missing authorization before filesystem access',()=>{
 assert.throws(()=>api.snapshotMailRegistry({root:'/does-not-exist'},{}),{code:'MAIL_ACTIVATION_UNAUTHORIZED'});
 assert.throws(()=>api.snapshotMailRegistry({root:'/does-not-exist'},{authorized:true}),{code:'MAIL_DOMAIN_TARGET_QUALIFICATION_REQUIRED'});
});
test('real milter enforces rolling day, credential-generation continuity and independent accounts',async()=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'blog-quota-'));let now=Date.now();const clock=Date.now;Date.now=()=>now;
 const account=id=>({id,enabled:true,credential_generation:1,envelope_from:['contact@somanos.test'],header_from:['contact@somanos.test'],submission_limits:{per_minute:1,per_day:2,max_recipients:1}});
 const registry={contract:'drumee.mail-registry/1',generation:1,mailboxes:[],aliases:[],domains:[],sender_domains:['somanos.test'],service_hostname:'mail.oxymot.fr',accounts:[account('journal'),account('other')]};
 const write=()=>fs.writeFileSync(root+'/current.json',JSON.stringify(registry));write();
 const servers=startPolicy(root,[0,0,0,0],'127.0.0.1');await Promise.all(servers.map(s=>once(s,'listening')));
 const socket=net.connect(servers[2].address().port,'127.0.0.1');await once(socket,'connect');let buffer=Buffer.alloc(0),queue=[],pending=[];
 socket.on('data',b=>{buffer=Buffer.concat([buffer,b]);while(buffer.length>=4&&buffer.length>=4+buffer.readUInt32BE(0)){const n=buffer.readUInt32BE(0),v=buffer.subarray(4,4+n);buffer=buffer.subarray(4+n);if(pending.length)pending.shift()(v);else queue.push(v);}});
 function frame(cmd,b=Buffer.alloc(0)){const h=Buffer.alloc(4);h.writeUInt32BE(b.length+1);socket.write(Buffer.concat([h,Buffer.from(cmd),b]));}
 const next=()=>queue.length?Promise.resolve(queue.shift()):new Promise(resolve=>pending.push(resolve));
 async function submit(id,generation=1){frame('D',Buffer.from('M{auth_authen}\0acct-'+id+'-g'+generation+'\0'));frame('M',Buffer.from('<contact@somanos.test>\0'));return (await next()).toString();}
 try{
  const opt=Buffer.alloc(12);opt.writeUInt32BE(6);opt.writeUInt32BE(0x10,4);frame('O',opt);assert.equal((await next())[0],79);
  assert.equal(await submit('journal'),'c');assert.match(await submit('journal'),/^y451/);
  now+=60001;registry.generation++;registry.accounts[0].credential_generation=2;write();
  assert.equal(await submit('journal',2),'c');now+=60001;assert.match(await submit('journal',2),/^y451/);
  assert.equal(await submit('other'),'c');now+=86400001;assert.equal(await submit('journal',2),'c');
 }finally{Date.now=clock;socket.destroy();await Promise.all(servers.map(s=>new Promise(resolve=>s.close(resolve))));fs.rmSync(root,{recursive:true});}
});
