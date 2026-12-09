"use strict";
const test = require("node:test"), assert = require("node:assert/strict");
const M = require("../../capabilities/mail-service");
const example = require("../../docs/mail-01/examples/service.valid.json");
function spec() { const s = structuredClone(example); s.filtering = { engine: "rspamd", rspamd_image: "local/rspamd@sha256:" + "a".repeat(64), redis_image: "local/redis@sha256:" + "b".repeat(64), dns_servers: ["10.245.57.53"] }; return s; }
test("receiving filter is mandatory on MX and never duplicates outgoing signing", () => {
  const p = M.planMailService(spec()); assert.equal(p.applicable, true);
  assert.match(p.artifacts["main.cf"], /smtpd_milters = inet:rspamd-control:11332/);
  assert.match(p.artifacts["main.cf"], /milter_default_action = tempfail/);
  assert.equal((p.artifacts["master.cf"].match(/smtpd_milters=inet:policy:10003,inet:opendkim:8891/g) || []).length, 3);
  assert.match(p.artifacts["rspamd-dkim_signing.conf"], /enabled = false/);
  assert.match(p.artifacts["rspamd-force_actions.conf"], /R_SPF_DNSFAIL/);
  assert.match(p.artifacts["rspamd-milter_headers.conf"], /"Authentication-Results" = 0/);
});
test("scanner and cache are sealed unprivileged services without public management ports", () => {
  const p = M.planMailService(spec()), c = M.composeMailService(p, {acceptance:true});
  assert.equal(Object.keys(c.services).length, 6);
  for (const role of ["rspamd","filter-cache"]) { assert.equal(c.services[role].ports, undefined); assert.equal(c.services[role].read_only, true); assert.deepEqual(c.services[role].cap_drop,["ALL"]); }
  assert.deepEqual(c.services["filter-cache"].networks,["control"]);
  assert.match(p.artifacts["rspamd-worker.inc"], /rspamd-control:11332/);
  assert.match(p.artifacts["rspamd-controller.inc"], /enabled = false/);
});
test("filter thresholds, image identities and DNS input are validated", () => {
  for (const patch of [{header_score:15,reject_score:15},{dns_servers:["127.0.0.1"]},{rspamd_image:"latest"}]) { const s=spec();Object.assign(s.filtering,patch);assert.equal(M.validateMailService(s).valid,false); }
});
