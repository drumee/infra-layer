"use strict";
// Selective copies use Dovecot's native dsync, not a live filesystem copy.
const fs=require("node:fs"),crypto=require("node:crypto");
const F=require("../../lib/filesystem-safety"),V=require("./validation");
const uuid=value=>typeof value==="string"&&/^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/.test(value);
function prepare(api,plan) {
  if(!plan.spec.mailbox_backup)return null;
  const root=plan.spec.deployment.backup_root+"/selective-"+plan.spec.deployment.id;
  F.privateDirectory(plan.spec.deployment.backup_root,true);F.privateDirectory(root,true);
  const owner=JSON.stringify({contract:"drumee.selective-mail-backup/1",owner:plan.spec.deployment.id,source:plan.spec.deployment.root}),marker=root+"/owner.json";
  if(fs.existsSync(marker)){if(F.read(marker).toString()!==owner)V.fail("MAIL_BACKUP_OWNER_MISMATCH");}
  else{if(fs.readdirSync(root).length)V.fail("MAIL_BACKUP_OWNER_MISMATCH");F.atomic(marker,owner);}
  F.privateDirectory(root+"/metadata",true);
  const code="const fs=require('node:fs');const p='/backup/data';if(!fs.existsSync(p)){fs.mkdirSync(p,{mode:0o700});fs.chownSync(p,5000,5000);}const s=fs.lstatSync(p);if(!s.isDirectory()||s.isSymbolicLink()||s.uid!==5000||s.gid!==5000||(s.mode&4095)!==448)process.exit(78);";
  api.docker(["run","--rm","--network","none","--read-only","--user","0:0","--cap-drop","ALL","--cap-add","DAC_OVERRIDE","--cap-add","CHOWN","--mount",`type=bind,source=${root},target=/backup`,"--entrypoint","node",plan.spec.deployment.images.helper.split("@").at(-1),"-e",code]);
  const s=fs.lstatSync(root+"/data");return {root,data:root+"/data",dev:s.dev,ino:s.ino};
}
// Runs only in the fixed helper with one protected snapshot mount.
function inventory() {
  const fs=require("node:fs"),crypto=require("node:crypto"),out={};
  function walk(dir,prefix="") {
    for(const n of fs.readdirSync(dir).sort()){
      const p=dir+"/"+n,s=fs.lstatSync(p),name=prefix+n;
      if(s.isSymbolicLink()||s.uid!==5000||s.gid!==5000)throw Error("backup metadata");
      // Ignore only native transient files, never a user's folder ending .lock.
      if(s.isFile()&&(/^dovecot(?:\.list)?\.index(?:\.|$)/.test(n)||/^(?:dovecot-uidlist|dovecot-uidvalidity|maildirsize)\.lock$/.test(n)))continue;
      if(s.isDirectory()){if((s.mode&4095)!==448)throw Error("backup directory");walk(p,name+"/");}
      else {if(!s.isFile()||s.nlink!==1||(s.mode&0o022)!==0)throw Error("backup file");out[name]={bytes:s.size,sha256:crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex"),mode:s.mode&4095,uid:s.uid,gid:s.gid,...(/(^|\/)(cur|new)\//.test(name)?{internaldate_mtime_ns:fs.lstatSync(p,{bigint:true}).mtimeNs.toString()}: {})};}
    }
  }
  const root=fs.lstatSync("/snapshot");if(!root.isDirectory()||root.uid!==5000||root.gid!==5000||(root.mode&4095)!==448)throw Error("backup root");
  walk("/snapshot");console.log(JSON.stringify(out));
}
function snapshot(api,prepared,id) {
  return JSON.parse(api.docker(["run","--rm","--network","none","--read-only","--memory","268435456","--cpus","1","--pids-limit","32","--user","0:0","--cap-drop","ALL","--cap-add","DAC_OVERRIDE","--mount",`type=bind,source=${prepared.backup_storage.data}/${id},target=/snapshot,readonly`,"--entrypoint","node",prepared.compose.services.policy.image,"-e",`(${inventory.toString()})()`],false,67108864));
}
function context(api,prepared,id,operation) {
  if(!prepared.backup_storage||!uuid(id))V.fail("MAIL_BACKUP_ARGUMENT_INVALID");
  api.verifyPrepared(prepared);api.verifyRuntime(prepared);
  const s=fs.lstatSync(prepared.backup_storage.data);
  if(s.isSymbolicLink()||!s.isDirectory()||s.uid!==5000||s.gid!==5000||(s.mode&4095)!==448||s.dev!==prepared.backup_storage.dev||s.ino!==prepared.backup_storage.ino)V.fail("MAIL_BACKUP_STORAGE_MISMATCH");
  if(fs.existsSync(prepared.root+"/recovery-fence.json")||fs.existsSync(prepared.root+"/durable/registry/public/admission-closed"))V.fail("MAIL_RECOVERY_REQUIRED");
  const r=JSON.parse(F.read(prepared.root+"/durable/registry/public/current.json")),box=r.mailboxes.find(b=>b.id===id);
  if(!box)V.fail("MAIL_MAILBOX_NOT_FOUND");
  if(operation==="restore"&&[box.imap_enabled,box.receive_enabled,box.submission_enabled].some(Boolean))V.fail("MAIL_RESTORE_DISABLED_TARGET_REQUIRED");
  const ids=api.docker(["ps","-q","--filter","label=com.docker.compose.project="+prepared.project,"--filter","label=com.docker.compose.service=dovecot"]).trim().split("\n").filter(Boolean);
  if(ids.length!==1)V.fail("MAIL_RUNTIME_IDENTITY_MISMATCH");return {box,container:ids[0]};
}
function backup(api,prepared,mailboxId,options) {
  if(options?.authorized!==true)V.fail("MAIL_BACKUP_UNAUTHORIZED");
  if (prepared.professional_activation) require("./professional").prepared(prepared,options,api.nativeCommand);
  return api.lock(prepared.root,()=>{
    const {box,container}=context(api,prepared,mailboxId,"backup"),id=crypto.randomUUID(),file=prepared.backup_storage.root+"/metadata/"+id+".json";
    const record={contract:"drumee.selective-mail-backup/1",id,mailbox_id:mailboxId,source_address:box.address,created_at:new Date().toISOString(),phase:"copying"};F.atomic(file,JSON.stringify(record));
    api.docker(["exec",container,"doveadm","-c","/registry/active.conf","-o","mail_plugins=","-o","mail_fsync=always","-o","maildir_copy_with_hardlinks=no","backup","-u",box.address,"maildir:/mail-backups/"+id]);
    const files=snapshot(api,prepared,id),sealed={...record,phase:"complete",files,files_digest:V.digest(files)};
    F.atomic(file,JSON.stringify(sealed));return {id,mailbox_id:mailboxId,complete:true,files_digest:sealed.files_digest};
  });
}
function restore(api,prepared,backupId,mailboxId,options) {
  if(options?.authorized!==true||options.confirm_mailbox!==mailboxId||!uuid(backupId))V.fail("MAIL_RESTORE_UNAUTHORIZED");
  if (prepared.professional_activation) require("./professional").prepared(prepared,options,api.nativeCommand);
  return api.lock(prepared.root,()=>{
    const {box,container}=context(api,prepared,mailboxId,"restore"),record=JSON.parse(F.read(prepared.backup_storage.root+"/metadata/"+backupId+".json"));
    if(record.contract!=="drumee.selective-mail-backup/1"||record.id!==backupId||record.phase!=="complete"||V.digest(snapshot(api,prepared,backupId))!==record.files_digest)V.fail("MAIL_BACKUP_INTEGRITY_FAILURE");
    const journal=prepared.root+"/durable/operator-state/restore-"+mailboxId+".json";
    if (fs.existsSync(journal)) { const previous=JSON.parse(F.read(journal)); if (previous.phase !== "complete" && !(options.resume === true && previous.backup_id === backupId && previous.mailbox_id === mailboxId)) V.fail("MAIL_RESTORE_RECOVERY_REQUIRED"); }
    api.quotaLockProbe(prepared,[mailboxId]);
    F.atomic(journal,JSON.stringify({backup_id:backupId,mailbox_id:mailboxId,phase:"restoring"}));
    api.docker(["exec",container,"doveadm","-c","/registry/active.conf","kick",box.address]);
    // The quota plugin uses this same per-UUID writer lock for LMTP/APPEND.
    // dsync has quota disabled in this process only, so it cannot self-deadlock.
    // A recovery account already has an INBOX GUID. Align it with the sealed
    // source before exact dsync; Maildir cannot delete/recreate INBOX on mismatch.
    const first=api.docker(["exec",container,"head","-n","1","/mail-backups/"+backupId+"/dovecot-uidlist"]);
    const header=first.match(/^3 V([1-9][0-9]{0,9}) .* G([a-f0-9]{32})(?: |\n|$)/),guid=header?.[2],validity=header?.[1];
    if(!guid||!validity||Number(validity)>4294967295)V.fail("MAIL_BACKUP_INTEGRITY_FAILURE");
    const script='doveadm -c /registry/active.conf -o mail_plugins= mailbox update -u "$1" --mailbox-guid "$2" --uid-validity "$3" INBOX; exec doveadm -c /registry/active.conf -o mail_plugins= -o mail_fsync=always -o maildir_copy_with_hardlinks=no backup -R -u "$1" "$4"';
    api.docker(["exec",container,"flock","--exclusive","--timeout","30",["/mailboxes",mailboxId,"home",".drumee-quota.lock"].join("/"),"/bin/sh","-ec",script,"restore",box.address,guid,validity,"maildir:/mail-backups/"+backupId]);
    api.docker(["exec",container,"doveadm","-c","/registry/active.conf","quota","recalc","-u",box.address]);
    F.atomic(journal,JSON.stringify({backup_id:backupId,mailbox_id:mailboxId,phase:"complete"}));
    return {restored:true,backup_id:backupId,mailbox_id:mailboxId,target_disabled:true};
  });
}
module.exports={prepare,backup,restore};
