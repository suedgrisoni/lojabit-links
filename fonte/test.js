const fs=require("fs");const path=require("path");const t=fs.readFileSync(path.join(__dirname,"out/preview/index.html"),"utf8");
const code=t.match(/<script>\n([\s\S]*?)<\/script>/)[1];
function run(iso){ // iso is São Paulo local time, -03:00
  const fixed=new Date(iso+"-03:00").getTime();
  const els={};const mk=id=>els[id]||(els[id]={className:"",textContent:"",href:"",attrs:{},setAttribute(k,v){this.attrs[k]=v}});
  const RealDate=Date;
  class FD extends RealDate{constructor(...a){if(a.length)super(...a);else super(fixed)}static now(){return fixed}}
  const f=new Function("document","Date","setInterval",code);
  f({getElementById:mk},FD,()=>{});
  return `${iso}  | ${els.stxt.textContent} [${els.sdot.className}] | saz: ${els.sazt?els.sazt.textContent+" → "+els.saz.href.replace(/^https:\/\/www\.lojabit\.com\//,"/").replace(/utm_source.*utm_content=/,"…="):"(padrão: ofertas)"}`;
}
[
 "2026-12-11T14:00","2026-12-11T19:00","2026-12-11T09:30","2026-12-12T10:00","2026-12-12T13:00","2026-12-13T12:00",
 "2026-12-14T00:05","2026-12-24T18:59","2026-12-24T19:30","2026-12-25T11:00","2026-12-26T09:00","2026-12-26T14:00",
 "2026-12-31T20:00","2027-01-01T12:00","2027-01-02T12:30","2026-11-15T12:00","2027-06-10T12:00","2027-03-10T12:00"
].forEach(x=>console.log(run(x)));
