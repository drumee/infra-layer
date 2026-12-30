'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),mailer=require('/modules/nodemailer');
const which=process.argv[2]||'send';const passwords=JSON.parse(fs.readFileSync('/keys/client.json'));
const user=which.startsWith('quota')?'ghost-quota':'ghost-somanos';
const options={host:'127.0.0.1',port:1588,secure:false,requireTLS:true,ignoreTLS:false,auth:{user,pass:passwords[user]},tls:{servername:'mail.oxymot.fr',rejectUnauthorized:true,minVersion:'TLSv1.2',ca:fs.readFileSync('/keys/ca.pem')},connectionTimeout:8000,greetingTimeout:8000,socketTimeout:15000,logger:false,debug:false};
if(which==='bad-password')options.auth.pass+='invalid';
if(which==='no-auth')delete options.auth;
if(which==='wrong-name')options.tls.servername='wrong.invalid';
if(which==='untrusted')delete options.tls.ca;
const message={envelope:{from:which==='bad-envelope'?'contact@oxymot.fr':'contact@somanos.test',to:['sink@dest.invalid']},from:which==='bad-header'?'contact@oxymot.fr':'contact@somanos.test',to:'sink@dest.invalid',subject:'Isolated technical qualification',messageId:'<blog01ir-'+which+'-'+crypto.randomUUID()+'@fixture.invalid>',text:'Isolated transport qualification; no real recipient.'};
(async()=>{
 const client=mailer.createTransport(options);
 try{
  if(which==='verify'){await client.verify();console.log(JSON.stringify({ok:true,action:which,nodemailerVersion:require('/modules/nodemailer/package.json').version}));}
  else{const info=await client.sendMail(message);console.log(JSON.stringify({ok:true,action:which,accepted:info.accepted.length,rejected:info.rejected.length,id:info.messageId}));}
 }catch(e){console.log(JSON.stringify({ok:false,action:which,code:e.code,responseCode:e.responseCode,command:e.command}));}
 finally{client.close();}
})();
