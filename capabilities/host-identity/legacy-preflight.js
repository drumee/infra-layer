// SPDX-License-Identifier: AGPL-3.0-only
"use strict";
const fs=require("node:fs"),path=require("node:path");
try {
 const [producer,configuration,request]=process.argv.slice(2),cfg=JSON.parse(fs.readFileSync(configuration,"utf8"));
 const M=require(path.join(producer,"consumer.cjs")).api(),prepared=JSON.parse(fs.readFileSync(path.join(cfg.service.deployment.root,"durable/operator-state/prepared.json"),"utf8"));
 const professional=require(path.join(producer,"professional-activation.cjs")).read(cfg);
 M.operateMailService(prepared,"preflight",{authorized:true,professional,maintenance_id:request});
 console.log(JSON.stringify({ok:true,code:"MAIL_PREFLIGHT_OK"}));
} catch(e) {console.log(JSON.stringify({ok:false,code:/^[A-Z0-9_]+$/.test(e.code||e.message)?e.code||e.message:"HOST_IDENTITY_LEGACY_PREFLIGHT_FAILED"}));process.exitCode=1;}
