"use strict";
// Offline rendering only; no Docker invocation or target-secret reads.
const fs=require("node:fs"),crypto=require("node:crypto");
const M=require("../../capabilities/mail-service");
const [configFile,registryFile]=process.argv.slice(2);
if(!configFile||!registryFile)throw Error("Usage: node plan-pilot.cjs CONFIG REGISTRY");
const cfg=JSON.parse(fs.readFileSync(configFile)),registry=JSON.parse(fs.readFileSync(registryFile));
const plan=M.planMailService(cfg.service,{registry,secret_sources:cfg.secret_sources});
if(!plan.applicable)throw Error(JSON.stringify(plan.diagnostics));
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const digest=v=>crypto.createHash("sha256").update(JSON.stringify(canon(v))).digest("hex");
// Render-only placeholder. The host/inode-bound receipt is created only after
// approval; this all-zero machine identity cannot activate the public server.
const receipt={contract:"drumee.mail-professional-activation/1",environment:"production",approval_id:"00000000-0000-4000-8000-000000000001",target_hostname:"vps-c5f4cd75",machine_id:"0".repeat(32),docker_version:"29.9.2",transport_digest:digest(plan.spec),root_dev:0,root_ino:0};
console.log(JSON.stringify({contract:"drumee.mail07b-offline-plan/1",activation_authorized:false,plan,compose:M.composeMailService(plan,{professional:receipt})},null,2));
