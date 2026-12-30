"use strict";
// Bounded private native Postfix socketmap / access policy / before-queue Milter.
// No passwords, message bodies, arbitrary commands or external network calls.
const net = require("node:net"), fs = require("node:fs");
// Parse CFWS and quoted strings before comparing an authentication service ID.
// External Authentication-Results are retained as untrusted transit metadata.
function withoutComments(value) {
  const unfolded = value.replace(/\r?\n[ \t]+/g, " ");
  if (/[\r\n\0]/.test(unfolded) || unfolded.length > 8192) return null;
  let out = "", depth = 0, quoted = false, escaped = false;
  for (const c of unfolded) {
    if (escaped) { if (!depth) out += c; escaped = false; continue; }
    if (c === "\\") { if (!depth) out += c; escaped = true; continue; }
    if (!depth && c === '"') { quoted = !quoted; out += c; continue; }
    if (!quoted && c === "(") { if (++depth > 8) return null; continue; }
    if (!quoted && c === ")") { if (!depth) return null; if (!--depth) out += " "; continue; }
    if (!depth) out += c;
  }
  return depth || quoted || escaped ? null : out.trim();
}
function authenticationService(headerValue) {
  const clean = withoutComments(headerValue);
  if (clean === null) return null;
  let value = "", position = 0;
  if (clean[0] === '"') {
    position = 1; let closed = false;
    while (position < clean.length) {
      let c = clean[position++];
      if (c === '"') { closed = true; break; }
      if (c === "\\") { if (position === clean.length) return null; c = clean[position++]; }
      value += c;
    }
    if (!closed) return null;
  } else {
    while (position < clean.length && !/[\s;]/.test(clean[position])) value += clean[position++];
    if (!/^[!#$%&'*+\-.^_`|~a-z0-9]+$/i.test(value)) return null;
  }
  if (!value || !/^(?:\s+[0-9]+)?\s*;/.test(clean.slice(position))) return null;
  return value.toLowerCase().replace(/\.$/, "");
}
function authorMailbox(value) {
  const clean = withoutComments(value);
  if (clean === null) return null;
  let quoted = false, escaped = false, left = -1, right = -1;
  for (let i = 0; i < clean.length; i++) {
    const c = clean[i];
    if (escaped) { escaped = false; continue; }
    if (c === "\\" && quoted) { escaped = true; continue; }
    if (c === '"') { quoted = !quoted; continue; }
    if (quoted) continue;
    if (c === "," || c === ":" || c === ";") return null;
    if (c === "<") { if (left !== -1) return null; left = i; }
    if (c === ">") { if (left === -1 || right !== -1) return null; right = i; }
  }
  if (quoted || escaped || (left === -1) !== (right === -1) || right !== -1 && clean.slice(right + 1).trim()) return null;
  const address = (left === -1 ? clean : clean.slice(left + 1, right)).trim().toLowerCase();
  return /^[a-z0-9][a-z0-9._-]{0,63}@[a-z0-9.-]+$/.test(address) && !address.includes("..") ? address : null;
}
// Parse the query only; no fabricated transport URL or network request is needed.
function authenticationCommand(target) {
  const requestTarget = target.split("#", 1)[0];
  const queryAt = requestTarget.indexOf("?");
  return new URLSearchParams(queryAt < 0 ? "" : requestTarget.slice(queryAt + 1)).get("command");
}
function startPolicy(directory, ports = [10001, 10002, 10003, 10004], host = "0.0.0.0", stateDirectory = null) {
  let counters = { accounts: {}, rate_limited: 0 };
  let authAttempts = {};
  if (stateDirectory && fs.existsSync(stateDirectory + "/auth-attempts.json")) authAttempts = JSON.parse(fs.readFileSync(stateDirectory + "/auth-attempts.json"));
  if (stateDirectory && fs.existsSync(stateDirectory + "/counters.json")) counters = JSON.parse(fs.readFileSync(stateDirectory + "/counters.json"));
  function admit() {
    if (!stateDirectory) return;
    for (const name of ["spool", "mailboxes"]) {
      const stat = fs.statfsSync("/storage/" + name);
      if (stat.bavail * stat.bsize < 67108864 || stat.bavail / stat.blocks < 0.1) throw Error("disk pressure");
    }
  }
  function accountRate(token, limits) {
    token = token.replace(/-g[0-9]+$/, "");
    const now = Date.now();
    for (const key of Object.keys(counters.accounts)) if (!counters.accounts[key].some(at => at > now - 86400000)) delete counters.accounts[key];
    const horizon=limits ? 86400000 : 60000;
    const attempts=(counters.accounts[token] || []).filter(at => at > now-horizon), permitted=attempts.filter(at=>at>now-60000).length < (limits?.per_minute || 60) && (!limits || attempts.length < limits.per_day);
    if (permitted) attempts.push(now); else counters.rate_limited++;
    counters.accounts[token] = attempts;
    if (stateDirectory) {
      fs.writeFileSync(stateDirectory + "/.counters-new", JSON.stringify(counters), { mode: 0o600 });
      fs.renameSync(stateDirectory + "/.counters-new", stateDirectory + "/counters.json");
    }
    return permitted;
  }
  function registry() {
    admit();
    if (fs.existsSync(directory + "/admission-closed")) throw Error("barrier");
    const r = JSON.parse(fs.readFileSync(directory + "/current.json"));
    if (r.contract !== "drumee.mail-registry/1" || !Number.isSafeInteger(r.generation)) throw Error("registry");
    return r;
  }
  const mailbox = (r, value) => r.mailboxes.find(b => b.address === value) || r.mailboxes.find(b => b.id === r.aliases.find(a => a.address === value && a.receive_enabled)?.mailbox_id);
  const domainActive = (r,address) => !r.domain_states || r.domain_states.some(d => d.domain === address.split("@")[1] && d.enabled && !d.deleted);
  function principals(r) {
    const values = [...r.accounts.filter(a => a.enabled).map(a => ({ token: `acct-${a.id}-g${a.credential_generation}`, envelope: a.envelope_from, header: a.header_from, limits:a.submission_limits, unhealthy: a.envelope_from.some(value => (r.sender_domains || []).includes(value.split("@")[1]) ? !domainActive(r,value) : (!mailbox(r, value)?.receive_enabled || !domainActive(r,mailbox(r,value).address))) || (a.dsn_mailbox_id !== undefined && !r.mailboxes.some(b => b.id === a.dsn_mailbox_id && b.receive_enabled)) })), ...r.mailboxes.filter(b => b.submission_enabled).map(b => ({ token: `mbx-${b.id}-g${b.credential_generation || r.generation}`, envelope: [b.address], header: [b.address] }))];
    const active = address => !r.domain_states || r.domain_states.some(d => d.domain === address.split("@")[1] && d.enabled && !d.deleted);
    return values.map(p => ({...p,envelope:p.envelope.filter(active),header:p.header.filter(active)})).filter(p => p.envelope.length && p.header.length);
  }
  const socketmap = net.createServer(socket => {
    let buffer = Buffer.alloc(0); socket.setTimeout(10000, () => socket.destroy());
    socket.on("data", chunk => {
      buffer = Buffer.concat([buffer, chunk]); if (buffer.length > 65536) return socket.destroy();
      for (;;) {
        const colon = buffer.indexOf(58); if (colon < 0) break;
        const length = Number(buffer.subarray(0, colon).toString()); if (!Number.isInteger(length) || length > 8192) return socket.destroy();
        if (buffer.length < colon + length + 2) break;
        const query = buffer.subarray(colon + 1, colon + 1 + length).toString(); buffer = buffer.subarray(colon + length + 2);
        const split = query.indexOf(" "), map = query.slice(0, split), key = query.slice(split + 1).toLowerCase(); let answer = "NOTFOUND ";
        try {
          const r = registry(), b = mailbox(r, key);
          if (map === "domains" && (r.domains.includes(key) || key === "local.invalid")) answer = "OK 1";
          if (map === "aliases" && b && b.receive_enabled && domainActive(r,b.address)) answer = `OK mbx-${b.id}@local.invalid`;
          if (map === "mailboxes" && r.mailboxes.some(x => `mbx-${x.id}@local.invalid` === key)) answer = "OK 1";
          if (map === "senders") { const owners = principals(r).filter(x => x.envelope.includes(key)).map(x => x.token); if (owners.length) answer = "OK " + owners.join(","); }
        } catch { answer = "TEMP Registry unavailable"; }
        socket.write(Buffer.byteLength(answer) + ":" + answer + ",");
      }
    }); socket.on("error", () => {});
  });
  const access = net.createServer(socket => {
    let buffer = ""; socket.setTimeout(10000, () => socket.destroy());
    socket.on("data", chunk => {
      buffer += chunk; if (buffer.length > 16384) return socket.destroy();
      while (buffer.includes("\n\n")) {
        const end = buffer.indexOf("\n\n"), fields = Object.fromEntries(buffer.slice(0, end).split("\n").map(x => { const i = x.indexOf("="); return [x.slice(0, i), x.slice(i + 1)]; })); buffer = buffer.slice(end + 2);
        let action = "DUNNO";
        try {
          const r = registry(), to = (fields.recipient || "").toLowerCase();
          if (r.domains.includes(to.split("@")[1]) || to.endsWith("@local.invalid")) { const b = mailbox(r, to); if (!b) action = "550 5.1.1 Unknown recipient"; else if (!b.receive_enabled || !domainActive(r,b.address)) action = "550 5.2.1 Receipt disabled"; }
        } catch { action = "451 4.3.0 Registry unavailable"; }
        socket.write("action=" + action + "\n\n");
      }
    }); socket.on("error", () => {});
  });
  const milter = net.createServer(socket => {
    let buffer = Buffer.alloc(0), macros = {}, envelope = "", headers = [], headerSize = 0, recipientCount = 0;
    const reply = (command, data = Buffer.alloc(0)) => { const b = Buffer.concat([Buffer.from(command), data]), n = Buffer.alloc(4); n.writeUInt32BE(b.length); socket.write(Buffer.concat([n, b])); };
    const reject = text => reply("y", Buffer.from(text + "\0"));
    const current = () => principals(registry()).find(x => x.token === (macros["{auth_authen}"] || macros.auth_authen));
    socket.setTimeout(300000, () => socket.destroy());
    socket.on("data", chunk => {
      buffer = Buffer.concat([buffer, chunk]); if (buffer.length > 1048576) return socket.destroy();
      while (buffer.length >= 4) {
        const length = buffer.readUInt32BE(0); if (length < 1 || length > 1048576) return socket.destroy(); if (buffer.length < length + 4) break;
        const cmd = String.fromCharCode(buffer[4]), data = buffer.subarray(5, length + 4); buffer = buffer.subarray(length + 4);
        try {
          if (cmd === "D") { const fields = data.subarray(1).toString().split("\0"); for (let i = 0; i < fields.length - 1; i += 2) macros[fields[i]] = fields[i + 1]; continue; }
          if (cmd === "O") { const opts = Buffer.alloc(12); opts.writeUInt32BE(6); if (!(data.readUInt32BE(4) & 0x10)) { socket.destroy(); continue; } opts.writeUInt32BE(0x10, 4); reply("O", opts); continue; }
          if (cmd === "Q") { socket.end(); continue; }
          if (cmd === "A") { envelope = ""; headers = []; headerSize = 0; recipientCount = 0; continue; }
          if (cmd === "M") { envelope = data.toString().split("\0")[0].replace(/^<|>$/g, "").toLowerCase(); headers = []; headerSize = 0; recipientCount = 0; const a = current(); if (!a) { reject((macros["{auth_authen}"] || macros.auth_authen) ? "421 4.7.0 Credential generation revoked" : "530 5.7.0 Authentication required"); continue; } if (a.unhealthy) { reject("451 4.3.0 DSN mailbox unavailable"); continue; } if (!envelope || !a.envelope.includes(envelope)) { reject("550 5.7.1 Envelope sender unauthorized"); continue; } if (!accountRate(a.token,a.limits)) { reject("451 4.7.0 Account submission rate exceeded"); continue; } }
          if (cmd === "R" && ++recipientCount > (current()?.limits?.max_recipients || 1000)) { reject("452 4.5.3 Recipient limit exceeded"); continue; }
          if (cmd === "L") { const [name, value] = data.toString().split("\0"); headerSize += data.length; if (headerSize > 65536 || headers.length >= 128) { reject("550 5.6.0 Header limit"); continue; } headers.push([name.toLowerCase(), value]); }
          if (["T", "N", "E"].includes(cmd) && !current()) { reject("421 4.7.0 Credential generation revoked"); continue; }
          if (["T", "N", "E"].includes(cmd) && current().unhealthy) { reject("451 4.3.0 DSN mailbox unavailable"); continue; }
          if (cmd === "E") {
            const a = current(), from = headers.filter(x => x[0] === "from"), sender = headers.filter(x => x[0] === "sender");
            if (from.length !== 1 || !a.header.includes(authorMailbox(from[0][1])) || sender.length > 1 || sender.length && authorMailbox(sender[0][1]) !== authorMailbox(from[0][1]) || headers.some(x => x[0].startsWith("resent-"))) { reject("550 5.7.1 Author header unauthorized"); continue; }
            const identity = registry().service_hostname;
            if (!identity) throw Error("missing service identity");
            let ordinal = 0; const remove = [];
            for (const [name, value] of headers) if (name === "authentication-results") {
              ordinal++;
              const asserted = authenticationService(value);
              if (asserted === null) { reject("550 5.7.1 Malformed authentication result"); return; }
              if (asserted === identity) remove.push(ordinal);
            }
            for (const index of remove.reverse()) {
              const prefix = Buffer.alloc(4); prefix.writeUInt32BE(index);
              reply("m", Buffer.concat([prefix, Buffer.from("Authentication-Results\0\0")]));
            }
          }
          reply("c");
        } catch { reject("451 4.3.0 Submission policy unavailable"); }
      }
    }); socket.on("error", () => {});
  });
  // Only requested login, source, protocol and failure type are sent, never passwords/hashes.
  const auth = require("node:http").createServer({ maxHeaderSize: 4096, requestTimeout: 2000 }, (request, response) => {
    let bytes = 0, body = "";
    request.on("data", chunk => { bytes += chunk.length; if (bytes > 1024) request.destroy(); else body += chunk.toString(); });
    request.on("end", () => {
      try {
        const r = registry(); let permitted = true;
        if (r.security || r.domain_states) {
          const value = JSON.parse(body), command = authenticationCommand(request.url);
          if (typeof value.login !== "string" || value.login.length > 254 || typeof value.remote !== "string" || value.remote.length > 64 || !["allow", "report"].includes(command)) throw Error("auth policy input");
          const mailbox = r.mailboxes.find(b => b.address === value.login.toLowerCase()), account = r.accounts.find(a => a.id === value.login.toLowerCase());
          if (r.domain_states) {
            const active = address => r.domain_states.some(d => d.domain === address.split("@")[1] && d.enabled && !d.deleted);
            if (mailbox && !active(mailbox.address) || account && !account.envelope_from.some(active)) permitted = false;
          }
          if (r.security) {
          const hash = text => require("node:crypto").createHash("sha256").update(text).digest("hex"), principal = hash(value.login.toLowerCase()), key = principal + ":" + hash(value.remote), now = Date.now(), cutoff = now - r.security.auth_window_seconds * 1000;
          for (const id of Object.keys(authAttempts)) { authAttempts[id] = authAttempts[id].filter(at => at > cutoff); if (!authAttempts[id].length) delete authAttempts[id]; }
          if (command === "allow") {
            const attempts = authAttempts[key] || [];
            permitted = permitted && !!(mailbox || account) && attempts.length < r.security.auth_attempts && Object.entries(authAttempts).filter(([id]) => id.startsWith(principal + ":")).reduce((sum,[,values]) => sum + values.length,0) < r.security.auth_attempts * 2 && (Object.hasOwn(authAttempts,key) || Object.keys(authAttempts).filter(k => k.startsWith(principal + ":")).length < 32);
            if (permitted) { attempts.push(now); authAttempts[key] = attempts; }
            if (stateDirectory) { fs.writeFileSync(stateDirectory + "/.auth-attempts-new",JSON.stringify(authAttempts),{mode:0o600}); fs.renameSync(stateDirectory + "/.auth-attempts-new",stateDirectory + "/auth-attempts.json"); }
            if (!permitted) console.log(JSON.stringify({event:"MAIL_AUTH_RATE_LIMIT",identity:key}));
          } else if (value.fail_type) console.log(JSON.stringify({event:"MAIL_AUTH_FAILURE",identity:key,type:["credentials","account","expired","disabled","policy"].includes(value.fail_type)?value.fail_type:"internal"}));
          }
        }
        response.writeHead(200, { "content-type": "application/json" }); response.end(JSON.stringify({status:permitted?0:-1}));
      }
      catch { response.writeHead(503, { "content-type": "application/json" }); response.end('{"status":-1}'); }
    });
    request.on("error", () => {});
  });
  const servers = ports.length >= 4 ? [socketmap, access, milter, auth] : [socketmap, access, milter]; servers.forEach((server, i) => { server.maxConnections = 64; server.listen(ports[i], host); }); return servers;
}
if (require.main === module) startPolicy("/registry", [10001, 10002, 10003, 10004], "0.0.0.0", "/state");
module.exports = { startPolicy, authenticationService, authorMailbox, authenticationCommand };
