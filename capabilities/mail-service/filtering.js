"use strict";
// Rspamd performs the protocol verification and classification. No signing here.
function artifacts(spec) {
  if (!spec.filtering) return {};
  const f = spec.filtering;
  return {
    "rspamd-worker.inc": 'bind_socket = "rspamd-control:11332";\nmilter = yes;\ntimeout = 45s;\nupstream "local" { default = yes; self_scan = yes; }\n',
    "rspamd-normal.inc": "enabled = false;\n",
    "rspamd-controller.inc": "enabled = false;\n",
    "rspamd-options.conf": `pidfile = "/run/rspamd.pid";\nlocal_addrs = [];\ndns { nameserver = ["127.0.0.11"]; timeout = 2s; retransmits = 2; }\n`,
    "rspamd-logging.inc": 'type = "console";\nlevel = "info";\n',
    "rspamd-redis.conf": 'servers = "filter-cache:6379";\n',
    "rspamd-actions.conf": `reject = ${f.reject_score};\nadd_header = ${f.header_score};\ngreylist = null;\n`,
    "rspamd-dmarc.conf": 'enabled = true;\ncheck_local = true;\nreporting { enabled = false; }\nactions { reject = "reject"; quarantine = "add header"; softfail = "no action"; }\n',
    "rspamd-dkim_signing.conf": "enabled = false;\n",
    "rspamd-arc.conf": "enabled = false;\n",
    "rspamd-milter_headers.conf": `skip_local = false;\nskip_authenticated = false;\nuse = ["authentication-results", "remove-headers", "x-spam-status", "x-spamd-result", "x-rspamd-action"];\nroutines {\n "authentication-results" { authserv_id = "${spec.hostname}"; remove = 0; }\n "remove-headers" { headers { "Authentication-Results" = 0; "X-Spam-Status" = 0; "X-Spam" = 0; } }\n}\n`,
    "rspamd-force_actions.conf": 'rules { DNS_TEMPFAIL { action = "soft reject"; expression = "R_SPF_DNSFAIL | R_DKIM_TEMPFAIL | DMARC_DNSFAIL"; message = "Temporary authentication DNS failure"; } HOSTED_SPOOF { action = "reject"; expression = "HOSTED_DOMAIN_FROM & (DMARC_POLICY_REJECT | DMARC_POLICY_QUARANTINE | DMARC_POLICY_SOFTFAIL | DMARC_NA)"; message = "Hosted sender failed identity alignment"; } }\n',
    "rspamd-spf.conf": "check_local = true;\n",
    "rspamd-dkim.conf": "check_local = true;\n",
    "rspamd-multimap.conf": `HOSTED_DOMAIN_FROM { type = "from"; extract_from = "mime"; map = "/etc/rspamd/local.d/hosted-domains.map"; symbol = "HOSTED_DOMAIN_FROM"; score = 0; }\n`,
    "rspamd-groups.conf": 'symbols { "R_SPF_FAIL" { weight = 0.0; } "R_SPF_SOFTFAIL" { weight = 0.0; } }\n',
    "rspamd-hosted-domains.map": spec.domains.join("\n") + "\n",
    "rspamd-settings.conf": 'local_checks { priority = high; ip = "0.0.0.0/0"; apply { symbols_disabled = ["RBL", "SURBL", "URIBL", "ASN", "URL_REPUTATION", "IP_SCORE", "GREYLIST", "RSPAMD_URIBL", "FUZZY_CHECK"]; } }\n',
  };
}
function compose(plan, service, bind, candidate) {
  const s = plan.spec, f = s.filtering;
  if (!f) return {};
  const scanner = service("rspamd", { control: { aliases: ["rspamd-control"] }, edge: {} });
  scanner.user = `${s.deployment.owner_uid}:${s.deployment.owner_gid}`;
  scanner.entrypoint = ["rspamd", "-f"];
  scanner.command = [];
  scanner.tmpfs = [`/run:rw,nosuid,size=32m,mode=0700,uid=${s.deployment.owner_uid},gid=${s.deployment.owner_gid}`, `/tmp:rw,noexec,nosuid,size=32m,mode=0700,uid=${s.deployment.owner_uid},gid=${s.deployment.owner_gid}`, `/var/lib/rspamd:rw,nosuid,size=64m,mode=0700,uid=${s.deployment.owner_uid},gid=${s.deployment.owner_gid}`];
  const targets = { "worker": "worker-proxy.inc", "normal": "worker-normal.inc", "controller": "worker-controller.inc", "logging": "logging.inc", "options": "options.inc", "groups": "groups.conf" };
  scanner.volumes = Object.keys(artifacts(s)).map(name => {
    const stem = name.slice(7).replace(/\.(conf|inc|map)$/, "");
    return bind(candidate + "/config/" + name, "/etc/rspamd/local.d/" + (targets[stem] || stem + (name.endsWith(".map") ? ".map" : ".conf")));
  });
  scanner.dns = f.dns_servers;
  scanner.healthcheck = { test: ["CMD", "rspamadm", "configtest"], interval: "5s", timeout: "5s", retries: 12 };
  scanner.mem_limit = "768m"; scanner.pids_limit = 128; scanner.cpus = 2;
  const redis = service("filter-cache", ["control"]);
  redis.user = scanner.user;
  redis.entrypoint = ["redis-server"];
  redis.command = ["--bind", "0.0.0.0", "--protected-mode", "no", "--port", "6379", "--save", "", "--appendonly", "yes", "--dir", "/data", "--maxmemory", "128mb", "--maxmemory-policy", "allkeys-lru"];
  redis.volumes = [bind(s.deployment.root + "/durable/policy-state/filter-cache", "/data", false)];
  redis.healthcheck = { test: ["CMD", "redis-cli", "ping"], interval: "5s", timeout: "2s", retries: 12 };
  redis.mem_limit = "192m"; redis.pids_limit = 32; redis.cpus = 1;
  return { rspamd: scanner, "filter-cache": redis };
}
module.exports = { artifacts, compose };
