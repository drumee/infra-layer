"use strict";
// Runs in a dedicated lab API observer, never in the production application.
const fs=require("node:fs"),http=require("node:http");
const root="/private",owner=JSON.parse(fs.readFileSync(root+"/owner.json"));
let cookies=fs.existsSync(root+"/session.json")?JSON.parse(fs.readFileSync(root+"/session.json")):{};
let input="";process.stdin.on("data",c=>input+=c);process.stdin.on("end",async()=>{
 const req=JSON.parse(input),base="/blog/ghost/api/admin/";
 function request(method,route,data){return new Promise((resolve,reject)=>{
  const body=data?JSON.stringify(data):null,headers={Host:"ghost.mail04.invalid",Origin:"https://ghost.mail04.invalid","X-Forwarded-Proto":"https","Accept-Version":"v6.0","User-Agent":"MAIL04-private-laboratory"};
  if(Object.keys(cookies).length)headers.Cookie=Object.entries(cookies).map(([k,v])=>k+"="+v).join("; ");
  if(body){headers["Content-Type"]="application/json";headers["Content-Length"]=Buffer.byteLength(body);}
  const r=http.request({host:"ghost",port:2368,path:route.startsWith("/")?route:base+route,method,headers,timeout:30000},res=>{
   let raw="";res.on("data",c=>raw+=c);res.on("end",()=>{
    for(const line of res.headers["set-cookie"]||[]){const [key,...value]=line.split(";")[0].split("=");cookies[key]=value.join("=");}
    fs.writeFileSync(root+"/session.json",JSON.stringify(cookies),{mode:0o600});
    let parsed;try{parsed=JSON.parse(raw);}catch{parsed={};}
    fs.writeFileSync(root+"/last-response.json",JSON.stringify({status:res.statusCode,data:parsed}),{mode:0o600});
    resolve({status:res.statusCode,data:parsed,location:res.headers.location});
   });
  });r.on("timeout",()=>r.destroy(Error("API_TIMEOUT")));r.on("error",reject);if(body)r.write(body);r.end();
 });}
 try{
  let response;
  switch(req.action){
   case "setup":response=await request("POST","authentication/setup/",{setup:[{name:"MAIL04 synthetic owner",email:owner.username,password:owner.password,blogTitle:"MAIL04 isolated transaction laboratory"}]});break;
   case "login":response=await request("POST","session/",owner);break;
   case "verify":response=await request("PUT","session/verify/",{token:req.token});break;
   case "me":response=await request("GET","users/me/");break;
   case "settings":response=await request("PUT","settings/",{settings:[{key:"members_signup_access",value:"none"},{key:"portal_button",value:false},{key:"comments_enabled",value:"off"},{key:"recommendations_enabled",value:false},{key:"web_analytics_enabled",value:false}]});break;
   case "roles":response=await request("GET","roles/");break;
   case "invite":response=await request("POST","invites/",{invites:[{email:req.email,role_id:req.role_id}]});break;
   case "reset":response=await request("POST","authentication/password_reset/",{password_reset:[{email:owner.username}]});break;
   case "link":{
    const u=new URL(req.url);if(u.origin!=="https://ghost.mail04.invalid"||!u.pathname.startsWith("/blog/ghost/"))throw Error("UNSAFE_LINK_ORIGIN");
    let current=u,redirects=0;
    for(;;){
     response=await request("GET",current.pathname+current.search);
     if(![301,302,303,307,308].includes(response.status))break;
     if(!response.location||++redirects>4)throw Error("UNSAFE_LINK_REDIRECT");
     current=new URL(response.location,current);
     if(current.origin!==u.origin||!current.pathname.startsWith("/blog/ghost/"))throw Error("UNSAFE_LINK_REDIRECT");
    }
    const purpose=(u.pathname+u.hash).includes("signup")?"signup":"reset";
    if(!(current.pathname+current.hash).includes(purpose))throw Error("WRONG_LINK_PURPOSE");
    break;
   }
   default:throw Error("UNSUPPORTED_ACTION");
  }
  const out={status:response.status,error_type:response.data.errors?.[0]?.type||null};
  if(req.action==="roles")out.roles=response.data.roles?.map(r=>({id:r.id,name:r.name}));
  console.log(JSON.stringify(out));
 }catch(e){console.log(JSON.stringify({status:0,error_type:"LAB_API_FAILURE",kind:e.code||e.message}));process.exitCode=1;}
});
