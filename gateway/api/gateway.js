import { Sandbox } from "@vercel/sandbox";
import { timingSafeEqual } from "node:crypto";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";

const name = "concat-runtime";
const key = process.env.MCP_API_KEY;
let starting;
function authenticated(req) {
  const received = Buffer.from(req.headers.authorization || "");
  const expected = Buffer.from("Bearer " + key);
  return !!key && key.length >= 32 && received.length === expected.length && timingSafeEqual(received, expected);
}
async function engine() {
  if (!starting) starting = (async () => {
    const sb = await Sandbox.get({name, resume:true});
    const c = await sb.runCommand({cmd:"bash",args:["-lc","/opt/concatcloud/ensure.sh"],sudo:true});
    if(c.exitCode !== 0) throw new Error("Engine startup failed");
    const url = new URL(sb.domain(8080));
    if(url.protocol !== "https:" || !url.hostname.endsWith(".vercel.run")) throw new Error("Invalid sandbox route");
    return url.origin;
  })().finally(()=>{starting=undefined;});
  return starting;
}
const pass = ["accept","content-type","mcp-session-id","mcp-protocol-version","last-event-id"];
const out = ["content-type","mcp-session-id","mcp-protocol-version","cache-control","content-disposition","www-authenticate"];
export default async function handler(req,res) {
  const route = req.query.route;
  res.setHeader("Cache-Control","no-store");
  if(route === "health" && req.method === "GET") return res.status(200).json({status:"gateway-ready",engine:"on-demand",version:"0.2.13"});
  if(!authenticated(req)) {res.setHeader("WWW-Authenticate","Bearer");return res.status(401).send("Unauthorized");}
  let path;
  if(route === "mcp" && ["GET","POST","DELETE"].includes(req.method)) path="/mcp";
  else if((route==="media" && ["GET","PUT"].includes(req.method) || route==="exports" && req.method==="GET") && typeof req.query.name==="string" && /^[A-Za-z0-9][A-Za-z0-9._-]{0,180}$/.test(req.query.name) && req.query.name!== "." && req.query.name!=="..") path="/"+route+"/"+encodeURIComponent(req.query.name);
  else return res.status(404).send("Not found");
  const signal = new AbortController();
  res.on("close",()=>signal.abort());
  try {
    const origin = await engine();
    const headers = new Headers({authorization:"Bearer "+key});
    for(const h of pass) if(typeof req.headers[h]==="string") headers.set(h,req.headers[h]);
    let body;
    if(req.method === "POST" || req.method==="PUT"){
      if(Buffer.isBuffer(req.body) || typeof req.body==="string") body=req.body;
      else if(req.body != null) body=JSON.stringify(req.body);
      else body=await new Promise((resolve,reject)=>{const parts=[];let size=0;req.on("data",p=>{size+=p.length;if(size>4*1024*1024){reject(new Error("Payload too large"));req.destroy();}else parts.push(p);});req.on("end",()=>resolve(Buffer.concat(parts)));req.on("error",reject);});
    }
    const response = await fetch(origin+path,{method:req.method,headers,body,signal:signal.signal,redirect:"error"});
    res.statusCode=response.status;
    for(const h of out){const v=response.headers.get(h);if(v)res.setHeader(h,v);}
    if(!response.body){res.end();return;}
    await pipeline(Readable.fromWeb(response.body),res);
  } catch(e) {
    if(!res.headersSent) res.status(503).json({error:"Concat runtime unavailable; retry after initialization."});
    else if(!res.writableEnded)res.end();
  }
}
