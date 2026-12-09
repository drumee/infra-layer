# Pilot rollback — preserve messages and existing services

This is the target-specific procedure prepared before public installation. Its
config-maintenance primitives were qualified in MAIL-07AR. On2026-12-07 the
pilot-only firewall/service stop and guarded restart were exercised on the target,
preserving message metadata, queue/root identities and the five existing services.
The queue was empty. DNS/PTR withdrawal and full VPS recovery were not exercised. Record a protected baseline before every approved mutation:
zone object IDs/values, PTR, firewall rules/handles, new vhost/unit paths, package
and image hashes, runtime revision, queue IDs and snapshot/export inventory.

1. Stop further test sends and record responsibility for each accepted message.
   Withdraw only the new pilot MX if reception is unsafe; preserve accepted mail
   and allow for cached DNS. Do not change root oxymot.fr MX or its provider.
2. Close the newly opened IPv4 ports by deleting the exact owned grant in
   `inet oxymot_guard input` by its recorded and revalidated handle/comment.
   Preserve the owned forward deny fence until pilot containers stop; closing
   INPUT alone does not close Docker DNAT. With Docker publications active, add
   an owned four-port deny to the pilot forward chain before removing its accept.
   Keep SSH,80/443, established unrelated traffic and existing Docker rules intact.
3. Disable/stop only the new pilot boot/monitor units, then use:

   ```sh
   node /opt/infra-mail-pilot/debian/profiles/mail/operator.js stop --config /srv/infra-mail-pilot/config.json --execute
   ```

   Verify no owned container remains running before deleting the owned firewall
   table. Do not run Docker system prune, global compose down or remove volumes.
4. Disable only the new domain's ACME install/renew hook. The shared web renewal
   timer and oxymot.fr certificate remain active. Remove only the new ACME vhost,
   validate Nginx config and reload. Retain protected certificates/keys.
5. Restore only approved pilot DNS records using captured object IDs. An explicit
   A removal can make the wildcard AAAA reappear: ensure stopped service/IPv6 deny
   first. Restore the original PTR through the provider if it changed; preserve
   root/wildcard DNS and all existing MX. Observe TTL/cache overlap.
6. Preserve `/srv/infra-mail-pilot/service`, `/srv/infra-mail-pilot-backups`, secrets,
   config, journals, staged package and image archive. No spool, mailbox, credential
   database or snapshot is removed. Reconcile pending guarded operations with their
   original UUID; never hand-edit candidate pointers or load an older binary onto
   a newer schema. Verify existing HTTP/HTTPS, Ghost and form relay after rollback.

Re-admission requires reviewing the failure, queue ownership and sealed candidate,
then running the same preflight/firewall/TLS checks. Do not blindly replay accepted
messages or use a mailbox/queue purge as recovery. Restoring a whole VPS snapshot
would overwrite unrelated services and is outside this pilot rollback procedure.
