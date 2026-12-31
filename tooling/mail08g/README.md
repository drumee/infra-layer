# MAIL-08G1 observation helpers

These are run-specific evidence collectors, not installers or maintenance tools.
They do not grant G2 authorization. Do not execute blindly on another run/host.

- `audit.py`: run as root through authenticated SSH on oxymot-fr; emits expurgated
  read-only inventory. Uses SQLite URI read-only/query-only, file hashes, systemd
  properties/journals, Docker inspect and Postfix queue count. Does not invoke
  native preflight, monitor or operator commands which could change runtime state.
- `prepare-offhost.py`: testbox only, verifies the exact received capsule and
  stages an independent producer without acquisition or production installation.
- `observe.py`: testbox only; read-only DNS, trusted SMTP STARTTLS/NOOP, IMAPS
  NOOP, HTTP HEAD and existing off-server copy timer observations. No AUTH/DATA.
- `backup-verify-restore.py`: testbox only, decrypts the latest existing scheduled
  export using its custodian and performs a real offline selective dsync restore.
  Contains real protected data in the persistent run, never Git. Requires sudo to
  verify numeric ownership and Docker access. It preserves pre-existing containers.
  The `-02` paths identify the retained corrected retry; existing paths deliberately
  fail instead of overwriting evidence. Initial failure and successful retry remain
  available in the private artifact run. No production service operations occur.

Initialize/verify the persistent run with the canonical `tooling/artifacts.py`
before execution. The pinned run is documented in the G1 preparation report.
Private directories are 0700, evidence files 0600; container-readable restoration
subdirectories remain enclosed by that private run. Never export plaintext mail,
passwords, key material or custodian storage to Git. `artifacts-cleanup` previews
by default and must retain this pinned, resumable, qualification/backup-required run.

Coverage limits: a selective mailbox restore is not a full service checkpoint;
public unauthenticated protocol checks are not authenticated account tests;
off-host candidate staging is not production installation. See the G1 matrix.
