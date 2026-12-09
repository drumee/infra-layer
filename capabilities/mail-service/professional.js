"use strict";
// Explicit target binding for the professional profile; never inferred from lab mode.
const fs=require("node:fs"),os=require("node:os");
const V=require("./validation"),F=require("../../lib/filesystem-safety");
const RECEIPT_FIELDS = new Set("approval_id,contract,docker_version,environment,machine_id,root_dev,root_ino,target_hostname,transport_digest".split(","));
function plan(spec,receipt) {
  if(!receipt||Object.keys(receipt).length!==RECEIPT_FIELDS.size||Object.keys(receipt).some(field=>!RECEIPT_FIELDS.has(field))||receipt.contract!=="drumee.mail-professional-activation/1"||!["controlled","production"].includes(receipt.environment)||!/^[a-f0-9-]{36}$/.test(receipt.approval_id)||!/^[a-f0-9]{32}$/.test(receipt.machine_id)||receipt.transport_digest!==V.digest(spec)||!/^\d+\.\d+\.\d+$/.test(receipt.docker_version)||!Number.isSafeInteger(receipt.root_dev)||!Number.isSafeInteger(receipt.root_ino))V.fail("MAIL_PROFESSIONAL_APPROVAL_INVALID");
  if(!spec.filtering||!spec.security||!spec.mailbox_backup)V.fail("MAIL_PROFESSIONAL_SECURITY_REQUIRED");
  if(receipt.environment==="controlled"&&!/^(testbox|mail[a-z0-9-]*qualification)$/.test(receipt.target_hostname))V.fail("MAIL_PROFESSIONAL_LAB_HOST_REQUIRED");
  if(spec.networks.private_submission.allowed_sources.some(x=>!x.endsWith("/32")))V.fail("MAIL_PROFESSIONAL_SOURCE_ALLOCATION_REQUIRED");
  return receipt;
}
function host(root,receipt,command) {
  if(os.hostname()!==receipt.target_hostname||fs.readFileSync("/etc/machine-id","utf8").trim()!==receipt.machine_id||command(["docker","version","--format","{{.Server.Version}}" ]).trim()!==receipt.docker_version)V.fail("MAIL_PROFESSIONAL_HOST_MISMATCH");
  const mount = JSON.parse(command(["findmnt","-J","--target",root,"-o","FSTYPE,OPTIONS"])).filesystems;
  if (mount.length !== 1 || mount[0].fstype !== "ext4" || mount[0].options.split(",").includes("ro")) V.fail("MAIL_PROFESSIONAL_STORAGE_MISMATCH");
  F.privateDirectory(root);const s=fs.lstatSync(root);
  if(fs.realpathSync(root)!==root||s.dev!==receipt.root_dev||s.ino!==receipt.root_ino)V.fail("MAIL_PROFESSIONAL_STORAGE_MISMATCH");
}
function prepared(value,context,command,allowExpiredTLS=false) {
  if(!value.professional_activation){if(context?.professional)V.fail("MAIL_PROFESSIONAL_APPROVAL_MISMATCH");return false;}
  if(context?.acceptance||context?.activation||!context?.professional||V.digest(context.professional)!==V.digest(value.professional_activation))V.fail("MAIL_PROFESSIONAL_APPROVAL_MISMATCH");
  host(value.root,value.professional_activation,command);
  const target=fs.readlinkSync(value.root+"/durable/tls/current");
  if(!/^generation-[a-f0-9]{64}$/.test(target))V.fail("MAIL_TLS_PROJECTION_MISMATCH");
  const directory=value.root+"/durable/tls/"+target,leaf=new (require("node:crypto").X509Certificate)(F.read(directory+"/certificate.pem"));
  if(!leaf.checkHost(value.hostname,{subject:"never"})||Date.parse(leaf.validFrom)>Date.now()||(!allowExpiredTLS&&Date.parse(leaf.validTo)<=Date.now()))V.fail("MAIL_CERTIFICATE_INVALID");
  command(["openssl","verify",...(allowExpiredTLS?["-no_check_time"]:[]),"-purpose","sslserver","-verify_hostname",value.hostname,"-CAfile",directory+"/ca.pem",directory+"/certificate.pem"]);return true;
}
module.exports={plan,host,prepared};
