'use strict';
// Read-only guard invocation. No lifecycle API or maintenance command is invoked.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process');
const base='/opt/infra-mail-pilot/debian/profiles/mail',cfg=JSON.parse(fs.readFileSync('/srv/infra-mail-pilot/config.json','utf8')),receipt=JSON.parse(fs.readFileSync(cfg.professional_activation.file,'utf8'));
const guard=require(path.join(base,'.cache/consumer/node_modules/@drumee/infra-layer/capabilities/mail-service/professional.js'));
let code='OK';const commands=[];
try{guard.host(cfg.service.deployment.root,receipt,args=>{if(!['docker','findmnt'].includes(args[0]))throw Error('UNEXPECTED_PROBE_COMMAND');commands.push(args);return cp.execFileSync(args[0],args.slice(1),{encoding:'utf8'});});}catch(e){code=e.code||e.message;}
const os=require('node:os'),original=os.hostname;let simulatedCode='OK';
try{os.hostname=()=>receipt.target_hostname;guard.host(cfg.service.deployment.root,receipt,args=>{if(!['docker','findmnt'].includes(args[0]))throw Error('UNEXPECTED_PROBE_COMMAND');return cp.execFileSync(args[0],args.slice(1),{encoding:'utf8'});});}catch(e){simulatedCode=e.code||e.message;}finally{os.hostname=original;}
const result={executionUID:process.getuid(),hostnameCounterfactual:{processLocalOnly:true,code:simulatedCode,operatingSystemHostnameUnchanged:true},guard:'professional.host',code,commands,readOnly:true,maintenanceCommandExecuted:false,backupTriggered:false};
if(process.getuid()===0)fs.writeFileSync('/root/artifacts/infra-layer/MAIL-07C-R/diagnosis-20261228/guard-probe.json',JSON.stringify(result,null,2)+'\n',{mode:0o600});console.log(JSON.stringify(result));
