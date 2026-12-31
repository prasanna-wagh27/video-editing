// transparent subtitle frames. usage: node render.js <outdir> [f0 f1 | test t,t,..]
const {chromium}=require('playwright'),fs=require('fs'),p=require('path');(async()=>{const[o,a,b]=process.argv.slice(2),H=__dirname;fs.mkdirSync(o,{recursive:true});
const cap=JSON.parse(fs.readFileSync(H+'/../captions.json')),sj=JSON.parse(fs.readFileSync(H+'/../blender/shots.json'));const br=await chromium.launch({args:['--allow-file-access-from-files']}),pg=await br.newPage({viewport:{width:1080,height:1920}});
await pg.goto('file://'+H+'/index.html'+(process.env.END_V?'?end='+process.env.END_V+(process.env.NO_WM?'&wm=0':''):''));await pg.evaluate(([c,u,d])=>init(c,u,d),[cap,sj.cuts,sj.dur]);const N=Math.round(sj.dur*30);
const L=a==='test'?b.split(',').map(Number).map(t=>[Math.round(t*30),t]):Array.from({length:N},(_,i)=>[i,i/30]).slice(a?+a:0,b?+b:N);
for(const[i,t]of L){const f=p.join(o,`f_${String(i).padStart(5,'0')}.png`);if(a!=='test'&&fs.existsSync(f))continue;await pg.evaluate(t=>draw(t),t);await pg.screenshot({path:f+'.tmp',type:'png',omitBackground:true});fs.renameSync(f+'.tmp',f)}await br.close()})()
