// Renders the static layers (transparent PNGs) and one caption strip per spoken word state.
import {createRequire} from 'module';import fs from 'fs';const {chromium}=createRequire(import.meta.url)('playwright');
const out=process.argv[2],caps=process.argv[3]&&JSON.parse(fs.readFileSync(process.argv[3]));fs.mkdirSync(out+'/cap',{recursive:true});
const b=await chromium.launch();
const open=async(dsf)=>{const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:dsf});await p.goto(new URL('layers.html',import.meta.url).href);await p.evaluate(()=>Promise.all([400,600,700,800].map(w=>document.fonts.load(w+' 40px Anek','अA'))));return p};
const show=(p,id)=>p.evaluate(id=>{document.querySelectorAll('.v').forEach(e=>e.style.display='none');if(id)document.getElementById(id).style.display='block'},id);
if(!caps){
 let p=await open(1);
 for(const id of ['head'])  {await show(p,id);await p.screenshot({path:`${out}/${id}.png`,omitBackground:true,clip:{x:0,y:0,width:1080,height:130}})}
 await show(p,'end');for(let i=0;i<5;i++){await p.evaluate(i=>document.querySelectorAll('.e').forEach((e,j)=>e.style.visibility=i==j?'visible':'hidden'),i);await p.screenshot({path:`${out}/end${i}.png`,omitBackground:true})}
 p=await open(1.5);await show(p,'phone');await p.screenshot({path:`${out}/phone.png`,omitBackground:true,clip:{x:0,y:0,width:882,height:1800}});
 await show(p,'mask');await p.screenshot({path:`${out}/mask.png`,clip:{x:0,y:0,width:726,height:1622},omitBackground:true});
}else{
 const p=await open(1);await show(p,null);const wide=[];
 await p.evaluate(()=>{cap.style.display='flex'});
 for(let i=0;i<caps.length;i++){const w=await p.evaluate(ws=>{cap.style.fontSize='54px';cap.innerHTML='<div>'+ws.map(w=>`<span>${w}</span>`).join(' ')+'</div>';const r=cap.firstChild.getBoundingClientRect().width;if(r>980)cap.style.fontSize=54*980/r+'px';return r},caps[i].map(x=>x.w));
  if(w>980)wide.push([i,Math.round(w)]);
  for(let k=0;k<caps[i].length;k++){await p.evaluate(k=>cap.querySelectorAll('span')[k].className='on',k);await p.screenshot({path:`${out}/cap/${i}_${k}.png`,omitBackground:true,clip:{x:0,y:0,width:1080,height:170}})}}
 console.log('shrunk',JSON.stringify(wide));
}
await b.close();
