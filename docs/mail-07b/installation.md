# Pilot installation — after the consolidated approval only

This was the reviewed installation procedure; the actual execution and corrections
are recorded in [activation-20261207.md](activation-20261207.md). Run as the
existing administrator through SSH `debian@oxymot.fr`; record commands and results
in the protected MAIL-07B run on testbox. Do not copy approval placeholders from
`plan-pilot.cjs`: its output cannot authorize activation.

## Admission and protected staging

The owner must first provide an8GB-class RAM allocation (at least8000000000 bytes visible) on this VPS and approve any provider
restart/cost/window. Recheck `free -b`, `df -h /srv`, `df -i /srv`, `findmnt -T /srv`,
`sudo docker version`, `sudo docker info`, `sudo ss -lntup` and the firewall.
Set `umask 077` before staging/acquisition. Require ext4, adequate inodes, 15GiB free disk before admission, the same public IP,
no mail-port collision and an unused 10.77.7.0/24. If Docker version/host identity
changes, regenerate the real receipt after reviewing that delta; never edit a
signed-off receipt to force admission. Abort if any existing application is unhealthy.

Transfer the protected final bundle from testbox into a new private staging directory
under `/srv/infra-mail-pilot-staging` (not `/tmp`). Verify every entry against
`pilot-candidate.final.json` before extraction; do not print secret content. Its
image archive is a Docker-save export of the four qualified images, not a rebuild.
Verify package SHA256 `31907437f7ee312ad395e601154499d7e89ceb3704d509820d23ab421c2d1b0f`
and image archive SHA256
`f702d147745f27618231aa9bda49929360cab8fb45b26e33f259ecdbc6473e17`.

```sh
sudo usermod -aG docker debian
sudo install -d -o debian -g debian -m 0700 /opt/infra-mail-pilot/debian
sudo install -d -o debian -g debian -m 0700 /srv/infra-mail-pilot
sudo install -d -o debian -g debian -m 0700 /srv/infra-mail-pilot/service
sudo install -d -o debian -g debian -m 0700 /srv/infra-mail-pilot/secrets
sudo install -d -o debian -g debian -m 0700 /srv/infra-mail-pilot-backups
```

Start a fresh administrator login so group membership applies. Extract the pinned
Debian archive under `/opt/infra-mail-pilot/debian` as debian, load only the checked
image archive using `docker image load -i PATH`, and inspect all four IDs against
the manifest. Preserve existing images and containers. Acquire the package through
the closed consumer contract; no registry fallback or new runtime dependency:

```sh
cd /opt/infra-mail-pilot/debian
node profiles/mail/acquire.cjs /srv/infra-mail-pilot-staging/distribution/drumee-infra-layer-0.1.0-alpha.7-mail07ar.1.tgz
```

Install final `config.pilot.json` as `/srv/infra-mail-pilot/config.json`, registry,
verifiers and DKIM material at their configured paths, all owner debian, directories
0700 and files 0600. The package source inventory must also be owned by UID 1000;
the consumer deliberately rejects a root-owned or writable dependency inventory.
Do not use the historical `config.pre-activation.json` (UID 12000 prototype).

## Public certificate before admission

Publish only the approved explicit A owner first; verify wildcard AAAA suppression
as described in [network-dns.md](network-dns.md). Install the separate
[HTTP challenge vhost](nginx-acme.proposed.conf), run `sudo nginx -t`, then reload
Nginx. Use the existing acme.sh issuer, account and daily timer with a new domain:

```sh
sudo /usr/share/acme.sh/acme.sh --home /var/lib/oxymot-acme \
  --config-home /etc/oxymot-acme --cert-home /var/lib/oxymot-acme/certs \
  --issue -d mail-pilot.oxymot.fr --webroot /var/lib/infra-mail-pilot-acme-challenge \
  --server letsencrypt --keylength 2048
```

Create the challenge directory with HTTP-readable traversal, without exposing keys.
Install the new domain's leaf, issuer chain, fullchain and key into a dedicated
root-private `/etc/infra-mail-pilot/acme-output/` using acme.sh `--install-cert`.
Do not change the existing oxymot.fr certificate, domain configuration or reload hook.

Before first installation, and on every renewal: verify the leaf against the system
CA roots with its issuer chain (`openssl verify -purpose sslserver -verify_hostname
mail-pilot.oxymot.fr -CAfile /etc/ssl/certs/ca-certificates.crt -untrusted issuer.pem
leaf.pem`), validity and public-key match. A CA bundle made from system roots plus
the independently verified issuer chain supports the existing provided-TLS validator.
Never add an arbitrary unverified leaf as a trusted root.

Copy material into a **new immutable** owner 1000 0700 directory under
`/srv/infra-mail-pilot/secrets/tls-CERTIFICATE_SHA256/`; files 0600. Point the config's
three TLS secret references there before first prepare. The renewed certificate
must never overwrite files used by a sealed previous candidate. After installation,
the new-domain renewal hook runs the existing guarded `mail tls rotate` using these
new paths, the current 64-character runtime revision and a fresh UUID. It updates
secret-source references atomically. Use `mail tls reconcile` on interruption;
retain old generations for rollback. Configure and verify that hook before enabling
the daily renewal path. One controlled public renewal/reload test is included in
the requested authorization; it is not claimed to have passed yet.

## Host-bound receipt and service start

After explicit approval, create the read-only professional activation file from the
actual normalized spec digest, approval UUID, production environment, machine ID,
hostname, Docker version and the ext4 service root's device/inode. Use contract
`drumee.mail-professional-activation/1` and the field shape documented in
[MAIL-07AR deployment](../mail-07ar/deployment.md). Bind its absolute path and SHA256
in `professional_activation` in config. File 0400, owner 1000 or root; do not use a
controlled-environment receipt, another host's receipt or zero identities.

Apply only reviewed owned firewall rules after `nft -c` and recording the previous
ruleset/handles. No flush, default-policy replacement or Docker-chain edit is
permitted. Require both the owned DNAT forward fence and the IPv4 grant in the
existing host input chain. The existing guard reload destroys its table: the pilot
firewall boot unit must run after `oxymot-nft-guard.service` and Docker, revalidate
its exact grant and fence, and stop only the pilot if protection is missing.

```sh
cd /opt/infra-mail-pilot/debian
node profiles/mail/operator.js validate --config /srv/infra-mail-pilot/config.json
node profiles/mail/operator.js plan --config /srv/infra-mail-pilot/config.json
node profiles/mail/operator.js install --config /srv/infra-mail-pilot/config.json --execute
node profiles/mail/operator.js preflight --config /srv/infra-mail-pilot/config.json --execute
```

**Install starts mail containers.** Run it only after authorization, TLS, capacity
and firewall admission. Inspect the rendered plan before install. Install the
existing guarded boot-unit renderer (`profiles/mail/boot-unit.cjs`) with this config,
and a Requires/After drop-in for the pilot firewall unit. Keep restart=no; a generic
Docker restart bypasses recovery gates. Do not enable boot until preflight and
owned firewall persistence succeed. Reboot is not implicitly authorized.

Check six role containers, TLS on465/587/993 and STARTTLS25, the private relay and
unpublished control services from an external witness. Confirm owner/provider
TCP/25 policy, outbound25 and reputation before external mail. Publish pilot MX,
SPF, DKIM and DMARC only after receipt/security checks; then request the approved
PTR and verify forward-confirmed reverse DNS. Root MX and existing applications
remain unchanged. Follow [Internet qualification](internet-qualification.md).
