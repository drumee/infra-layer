'use strict';
// Shares only Ghost's network namespace. No SMTP parsing, TLS termination or DNS.
const net=require('node:net');
let active=0;
net.createServer({allowHalfOpen:true}, client=>{
 if(active>=4){client.end('421 4.3.2 Connector busy\r\n');return;}
 active++;let finished=false,bytes=0;
 const upstream=net.createConnection({path:'/run/ghost-smtp/upstream.sock',allowHalfOpen:true});
 const timer=setTimeout(close,300000);timer.unref();
 function close(){if(finished)return;finished=true;clearTimeout(timer);active--;client.destroy();upstream.destroy();}
 for(const s of [client,upstream]){
  s.setTimeout(60000,close);s.on('error',close);s.on('close',close);
  s.on('data',b=>{bytes+=b.length;if(bytes>12582912)close();});
 }
 upstream.on('connect',()=>{client.pipe(upstream);upstream.pipe(client);});
}).listen({host:'127.0.0.1',port:1588,ipv6Only:false},()=>console.log(JSON.stringify({event:'CONNECTOR_LOOPBACK_READY'}))).on('error',()=>process.exit(1));
