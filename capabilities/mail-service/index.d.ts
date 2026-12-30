export interface Mailbox { id: string; address: string; quota_bytes: number; receive_enabled: boolean; imap_enabled: boolean; submission_enabled: boolean; credential_generation?: number }
export interface Alias { address: string; mailbox_id: string; receive_enabled: boolean }
export interface Account { id: string; enabled: boolean; credential_generation: number; envelope_from: string[]; header_from: string[]; dsn_mailbox_id?: string; submission_limits?: {per_minute:number;per_day:number;max_recipients:number} }
export interface Registry { contract: 'drumee.mail-registry/1'; generation: number; mailboxes: Mailbox[]; aliases: Alias[]; accounts: Account[]; domains?: string[]; sender_domains?: string[]; service_hostname?: string; domain_states?: {domain:string;enabled:boolean;deleted:boolean}[]; security?: {auth_attempts:number;auth_window_seconds:number} }
export interface MailServiceSpec {
  contract: 'drumee.mail-service/1';
  deployment: { id: string; project: string; root: string; backup_root: string; owner_uid: number; owner_gid: number; images: Record<'postfix'|'dovecot'|'opendkim'|'helper', string> };
  hostname: string; domains: string[]; sender_domains?: string[]; domain_states?: {domain:string;enabled:boolean;deleted:boolean}[]; ip_family?: 'ipv4';
  networks: { dns_servers?:string[]; edge_subnet: string; edge_gateway: string; private_submission: { address: string; port: number; allowed_sources: string[] } };
  listeners: Record<'smtp25'|'submission587'|'submissions465'|'imaps993', { enabled?: boolean; address: string }>;
  tls: { provider: 'provided'; certificate_ref: string; key_ref: string; client_ca_ref: string; minimum: 'TLSv1.2'; renew_before_days?: number };
  outbound: { mode: 'direct-mx'|'smarthost'; smarthost?: {host:string;port:number;user:string;password_ref:string}; tls?: 'opportunistic'|'required-verify'; require_verify_domains?: string[]; sender_domains?: string[]; maximal_queue_lifetime_seconds?: number; bounce_queue_lifetime_seconds?: number; minimal_backoff_seconds?: number; maximal_backoff_seconds?: number; queue_run_delay_seconds?: number };
  delivery: { local_delivery?:boolean; transport: 'lmtp-unix'; layout: 'maildir-by-id'; quota_failure: 'temporary'; default_quota_bytes?: number; message_size_bytes?: number };
  dkim: { domain: string; selector: string; key_ref: string }[];
  mailbox_backup?: 'doveadm-dsync';
  filtering?: { engine:'rspamd'; rspamd_image:string; redis_image:string; dns_servers:string[]; reject_score?:number; header_score?:number };
  security?: { auth_attempts?:number; auth_window_seconds?:number };
  registry: { schema: 'drumee.mail-registry/1'; bootstrap: 'empty' };
}
export interface Diagnostic { code: string; path: string; severity: 'error'|'warning' }
export interface MailPlan { private_endpoint: { address:string;hostname:string;port:number;network:string }; contract: 'drumee.mail-plan/1'; implementation: string; applicable: true; revision: string; spec: MailServiceSpec; registry: Registry; secret_sources: { ref: string; file: string }[]; artifacts: Record<string,string>; diagnostics: Diagnostic[] }
export interface PreparedMail { professional_activation?:ProfessionalActivationReceipt; private_activation?:PrivateActivationReceipt; backup_storage?:{root:string;data:string;dev:number;ino:number}; contract: 'drumee.mail-prepared/1'; hostname: string; private_port: number; root: string; project: string; revision: string; compose: object; compose_file: string; certificate_fingerprint: string; registry_generation: number; transport_digest: string; files: Record<string,string>; private_files: Record<string,string>; storage: Record<string,{dev:number;ino:number;uid:number;gid:number;mode:number}>; mailbox_identities: Record<string,Record<string,{dev:number;ino:number}>> }
export interface PrivateActivationReceipt {
  contract: 'drumee.mail-private-activation/1'; mode: 'private'; approval_id: string;
  target_hostname: string; machine_id: string; docker_version: '29.9.2';
  transport_digest: string; ca_sha256: string; smtp_destinations: string[];
  storage: { root: string; uuid: string; root_dev: number; root_ino: number; filesystem: 'ext4' };
}
export function validateMailService(spec: unknown): { valid: boolean; normalized?: MailServiceSpec; diagnostics: Diagnostic[] };
export function validateRegistry(registry: unknown, spec: MailServiceSpec): Registry;
export function planMailService(spec: MailServiceSpec, resources?: { registry?: Registry; secret_sources?: { ref: string; file: string }[] }): MailPlan | { applicable: false; diagnostics: Diagnostic[] };
export function composeMailService(plan: MailPlan, distribution?: { acceptance?: boolean; private_bind?: boolean; activation?: PrivateActivationReceipt; professional?:ProfessionalActivationReceipt }): object;
export function prepareMailService(plan: MailPlan, context: { authorized: boolean; acceptance?: boolean; private_bind?: boolean; activation?: PrivateActivationReceipt; professional?:ProfessionalActivationReceipt; verifiers?: Record<string,string> }): PreparedMail;
export function operateMailService(prepared: PreparedMail, operation: 'start'|'stop'|'restart'|'status'|'preflight', context: { authorized: boolean; acceptance?: boolean; activation?: PrivateActivationReceipt; professional?:ProfessionalActivationReceipt; maintenance_id?:string; recovery_target?: PreparedMail }): { revision: string; operation: string; native_output: string };

export function activateMailRegistry(prepared: PreparedMail, context: { authorized: boolean; professional?:ProfessionalActivationReceipt; expected_generation: number; keep_barrier?:boolean }): { applied: true; changed: boolean; generation: number; smtp_revocation?: string; imap_affected_sessions_kicked?: boolean };

export function observeMailService(prepared: PreparedMail, context: { authorized: boolean; professional?:ProfessionalActivationReceipt; queue_age_seconds?: number; auth_failures?: number }): { contract: 'drumee.mail-observation/1'; healthy:boolean; queue: {count:number|null;oldest_age_seconds:number|null}; disks: Record<string,{available_bytes:number;total_bytes:number}>; quotas: {id:string;used_bytes:number;limit_bytes:number}[]; authentication_failures_10m:number; certificate_expires_at:string; alerts: {code:string;resource?:string;mailbox_id?:string}[] };

export function rotateMailTLS(prepared: PreparedMail, sources: {certificate_file:string;key_file:string;ca_file:string}, context:{authorized:boolean;professional?:ProfessionalActivationReceipt}): {changed:boolean;fingerprint:string;endpoints?:object[]};
export function reconcileMailTLS(prepared: PreparedMail, context:{authorized:boolean;professional?:ProfessionalActivationReceipt}): {reconciled:true;fingerprint:string;endpoints:object[]};

export function stageMailRegistryBarrier(prepared: PreparedMail, context:{authorized:boolean;professional?:ProfessionalActivationReceipt;expected_generation:number}): {barrier:true;generation:number};

export function observeMailMailbox(prepared: PreparedMail, id:string, context:{authorized:boolean;professional?:ProfessionalActivationReceipt}): {id:string;used_bytes:number;messages:number;quota_bytes:number;over_quota:boolean;observed_at:string;advisory:true};

export function verifyMailCredentials(prepared: PreparedMail, verifiers:Record<string,string>, context:{authorized:boolean;professional?:ProfessionalActivationReceipt}): {verified:true;generation:number};

export function purgeMailMailbox(prepared: PreparedMail, input:{spec:MailServiceSpec;mailbox_id:string;backup_id:string;operation_id:string;expected_generation:number;erase:boolean;precheck?:boolean},context:{authorized:boolean;professional?:ProfessionalActivationReceipt;tombstone:true}): {validated?:true;erased?:true;generation?:number;erased_files?:number;backup_verified?:string;retained_identity?:true};
export function finishMailPurge(prepared:PreparedMail,operationId:string,context:{authorized:boolean;acceptance?:true;professional?:ProfessionalActivationReceipt;activation?:PrivateActivationReceipt}):{purged:true;retained_identity:true;backup_id:string};

export function releaseMailRegistry(prepared:PreparedMail,context:{authorized:boolean;professional?:ProfessionalActivationReceipt}):{released:true;generation:number};

/** Offline identity re-sealing after an externally verified cold checkpoint. Never repairs normal startup. */
export function rebindMailServiceStorage(prepared: PreparedMail, context: {authorized: boolean; checkpoint: string; activation?: PrivateActivationReceipt}): PreparedMail;

/** Cold laboratory-only outbound transition; requires all owned services stopped. */
export function switchMailOutbound(current:PreparedMail, previous:MailPlan, next:MailPlan, context:MailMaintenanceContext):PreparedMail;

/** Sealed configuration change; native execution is a cold maintenance operation. */
export function planMailDomainChange(previous:MailPlan,input:{domain:string;action:'create'|'create-sender'|'enable'|'disable'|'delete'|'rotate-dkim';selector?:string;key_ref?:string;key_file?:string}):MailPlan;
export function planMailSubmissionSources(previous:MailPlan,sources:string[]):MailPlan;
export interface SenderDomain {domain:string;enabled:boolean;deleted:boolean;selector:string;key_ref:string;key_file:string}
export function planMailSenderCatalog(previous:MailPlan,catalog:SenderDomain[]):MailPlan;
export function getMailAdministrationContract():{contract:'drumee.mail-administration/2';registry:'drumee.mail-registry/1';schema_versions:number[];sender_only_domains:true;exact_sender_grants:true;account_limits:true};
export function planMailIdentityChange(previous:MailPlan,hostname:string):MailPlan;
export function changeMailDomains(current:PreparedMail,previous:MailPlan,next:MailPlan,context:MailMaintenanceContext):PreparedMail;
export function recoverMailDomainChange(current:PreparedMail,decision:'rollback'|'commit',context:MailMaintenanceContext):PreparedMail;

export function backupMailMailbox(prepared:PreparedMail,mailboxId:string,context:{authorized:true;professional?:ProfessionalActivationReceipt}):{id:string;mailbox_id:string;complete:true;files_digest:string};
export function restoreMailMailbox(prepared:PreparedMail,backupId:string,mailboxId:string,context:{authorized:true;confirm_mailbox:string;resume?:boolean;professional?:ProfessionalActivationReceipt}):{restored:true;backup_id:string;mailbox_id:string;target_disabled:true};

export interface ProfessionalActivationReceipt {
 contract:'drumee.mail-professional-activation/1';environment:'controlled'|'production';approval_id:string;target_hostname:string;machine_id:string;docker_version:string;transport_digest:string;root_dev:number;root_ino:number;
}
export interface MailMaintenanceContext {authorized:true;acceptance?:true;professional?:ProfessionalActivationReceipt;next_professional?:ProfessionalActivationReceipt;maintenance_id?:string;identity_change?:boolean;submission_sources_change?:boolean}
export function upgradeMailService(current:PreparedMail,next:MailPlan,context:MailMaintenanceContext):PreparedMail;

/** Administrative sensitive snapshot; never log or expose over a network API. */
export function snapshotMailRegistry(current: PreparedMail, context: unknown): unknown;
