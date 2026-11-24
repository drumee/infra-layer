"use strict";
const { test } = require("node:test"), assert = require("node:assert/strict");
const api = require("../../capabilities/mail-service"), example = require("../../docs/mail-01/examples/service.valid.json");
const direct = () => structuredClone(example);
const backup = () => { const s = direct(); s.outbound.mode = "smarthost"; s.outbound.smarthost = { host: "upstream.test.invalid", port: 587, user: "relay@test.invalid", password_ref: "secret:upstream/password" }; return s; };
test("Direct MX has no upstream, credential map or fallback", () => {
 const plan = api.planMailService(direct()); assert.equal(plan.applicable, true);
 assert.match(plan.artifacts["main.cf"], /^relayhost =$/m);
 assert.match(plan.artifacts["main.cf"], /^smtp_sasl_auth_enable = no$/m);
 assert.doesNotMatch(plan.artifacts["main.cf"], /password_maps|smtp_fallback_relay/);
 assert.equal(plan.artifacts["smtp-relay-auth.pl"], undefined);
 assert.equal(api.composeMailService(plan, {acceptance:true}).services.postfix.volumes.some(x => x.target === "/run/relay-input/password"), false);
});
test("Smarthost is explicit, authenticated, verified TLS and sealed", () => {
 const plan = api.planMailService(backup()); assert.equal(plan.applicable, true);
 assert.match(plan.artifacts["main.cf"], /^relayhost = \[upstream\.test\.invalid\]:587$/m);
 assert.match(plan.artifacts["main.cf"], /^smtp_tls_security_level = verify$/m);
 assert.match(plan.artifacts["main.cf"], /^smtp_sasl_auth_enable = yes$/m);
 assert.equal(plan.artifacts["smtp-relay-auth.pl"], require("../../lib/smtp-auth").serializer);
 assert.ok(api.composeMailService(plan, {acceptance:true}).services.postfix.volumes.some(x => x.target === "/run/relay-input/password" && x.read_only));
 const changed = structuredClone(plan); changed.spec.outbound.mode = "direct-mx"; assert.throws(() => api.composeMailService(changed), {code:"MAIL_PLAN_TAMPERED"});
});
test("Mixed modes, implicit upstreams and injection attempts refuse", () => {
 for (const change of [s => s.outbound.mode = "auto", s => s.outbound.smarthost = backup().outbound.smarthost, s => {s.outbound.mode="smarthost";}, s => {s.outbound=backup().outbound; s.outbound.smarthost.host="bad\nrelayhost=evil";}, s => {s.outbound=backup().outbound; s.outbound.smarthost.user="bad:login";}, s => {s.outbound=backup().outbound; s.outbound.smarthost.password_ref="literal-password";}]) {const s=direct(); change(s); assert.equal(api.validateMailService(s).valid,false);}
});
test("Route modes preserve incoming SMTP, IMAP, client ACL, DKIM and queue policies", () => {
 const a=api.planMailService(direct()), b=api.planMailService(backup());
 for (const name of ["master.cf","dovecot.conf","private-input.nft","private-sources","key-table","signing-table","opendkim.conf"]) assert.equal(a.artifacts[name],b.artifacts[name],name);
 for (const key of ["maximal_queue_lifetime","bounce_queue_lifetime","minimal_backoff_time","maximal_backoff_time","queue_run_delay"]) assert.equal(a.artifacts["main.cf"].match(new RegExp("^"+key+" = .*", "m"))[0],b.artifacts["main.cf"].match(new RegExp("^"+key+" = .*", "m"))[0]);
 const mounts = p => api.composeMailService(p,{acceptance:true}).services.dovecot.volumes.filter(x=>typeof x === "string" || !x.source.includes("/candidates/"));
 assert.deepEqual(mounts(a),mounts(b));
});

test("Cold route transitions refuse production or implicit authorization",()=>{
 for (const context of [{},{authorized:true},{authorized:true,acceptance:false},{authorized:false,acceptance:true}]) assert.throws(()=>api.switchMailOutbound({},null,null,context),{code:"MAIL_OUTBOUND_TARGET_QUALIFICATION_REQUIRED"});
});

test("Upstream credential cannot alias TLS or DKIM material",()=>{
 for(const ref of [example.tls.certificate_ref,example.tls.key_ref,example.tls.client_ca_ref,...example.dkim.map(d=>d.key_ref)]){const input=backup();input.outbound.smarthost.password_ref=ref;assert.equal(api.validateMailService(input).valid,false);}
});

test("Relay-only sender domains never become local receiving domains implicitly",()=>{
 const old=direct(),normal=api.planMailService(old);assert.deepEqual(normal.registry.domains,old.domains);assert.equal(normal.spec.delivery.local_delivery,undefined);
 const relay=direct();relay.delivery.local_delivery=false;const p=api.planMailService(relay);assert.equal(p.applicable,true);assert.deepEqual(p.registry.domains,[]);assert.deepEqual(p.spec.domains,normal.spec.domains);assert.deepEqual(p.spec.dkim,normal.spec.dkim);assert.deepEqual(p.registry.mailboxes,normal.registry.mailboxes);
 relay.delivery.local_delivery="false";assert.equal(api.validateMailService(relay).valid,false);
});

test("Interrupted outbound journals fence startup before any Docker operation",t=>{
 const fs=require("node:fs"),path=require("node:path"),os=require("node:os");const root=fs.mkdtempSync(path.join(os.tmpdir(),"mail07-intent-"));t.after(()=>fs.rmSync(root,{recursive:true}));fs.mkdirSync(root+"/durable/operator-state",{recursive:true,mode:0o700});
 for(const phase of ["preparing","prepared","committing"]){fs.writeFileSync(root+"/durable/operator-state/outbound-transition.json",JSON.stringify({phase}),{mode:0o600});for(const operation of ["start","restart","preflight"])assert.throws(()=>api.operateMailService({root},operation,{authorized:true,acceptance:true}),{code:"MAIL_OUTBOUND_RECOVERY_REQUIRED"});}
});
