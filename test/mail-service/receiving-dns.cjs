"use strict";
// Controlled qualification DNS only; never used as a deployment resolver.
const dgram = require("node:dgram"), fs = require("node:fs");
const server = dgram.createSocket("udp4");
const encode = value => Buffer.concat(value.split(".").map(x => Buffer.concat([Buffer.from([x.length]),Buffer.from(x)]))).length ? Buffer.concat([...value.split(".").map(x=>Buffer.concat([Buffer.from([x.length]),Buffer.from(x)])),Buffer.from([0])]) : Buffer.from([0]);
server.on("message", (q, peer) => {
  try {
    let offset=12;const labels=[];
    while(q[offset]){const n=q[offset++];if(n>63||offset+n>=q.length)return;labels.push(q.subarray(offset,offset+n).toString());offset+=n;}
    offset++;const type=q.readUInt16BE(offset), domain=labels.join("."), db=JSON.parse(fs.readFileSync("/control/dns.json"));
    const records=db[domain]||{}, data=[];let flags=records.servfail?0x8582:0x8580;
    if(!records.servfail){
      if(type===16)for(const txt of records.txt||[]){const parts=[];for(let i=0;i<txt.length;i+=200){const b=Buffer.from(txt.slice(i,i+200));parts.push(Buffer.from([b.length]),b);}data.push(Buffer.concat(parts));}
      if(type===1)for(const ip of records.a||[])data.push(Buffer.from(ip.split(".").map(Number)));
      if(type===15)for(const host of records.mx||[])data.push(Buffer.concat([Buffer.from([0,10]),encode(host)]));
    }
    const h=Buffer.alloc(12);q.copy(h,0,0,2);h.writeUInt16BE(flags,2);h.writeUInt16BE(1,4);h.writeUInt16BE(data.length,6);
    const answers=data.map(d=>{const b=Buffer.alloc(12);b.writeUInt16BE(0xc00c);b.writeUInt16BE(type,2);b.writeUInt16BE(1,4);b.writeUInt16BE(d.length,10);return Buffer.concat([b,d]);});
    server.send(Buffer.concat([h,q.subarray(12,offset+4),...answers]),peer.port,peer.address);
  }catch{ /* Malformed test request receives no response. */ }
});
server.bind(53,"0.0.0.0");
