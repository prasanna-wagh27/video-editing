// node shot.js outdir scale t1 t2 ...   |  node shot.js outdir scale range:a:b:fps:part:parts
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const [,,od,sc,...a]=process.argv;fs.mkdirSync(od,{recursive:true});
const mt={'.js':'text/javascript','.html':'text/html','.json':'application/json','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2'};
const sv=http.createServer((q,r)=>{const f=path.join(__dirname,'www',path.basename(q.url.split('?')[0])||'index.html');if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:200,height:200}});p.on('console',m=>{if(!/GPU stall|GL Driver/.test(m.text()))console.log('LOG',m.text().slice(0,600))});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${sv.address().port}/index.html?s=${sc}`);const T0=Date.now();await p.waitForFunction('window.ready',null,{timeout:120000,polling:200});console.log('load',Date.now()-T0);
let J=[];if(a[0].startsWith('range')){const[,x,y,f,k,n]=a[0].split(':').map(Number);const N=Math.round((y-x)*f);for(let i=0;i<N;i++)if(i%n==k)J.push([x+i/f,String(i).padStart(5,'0')])}else J=a.map(t=>[+t,'t'+t]);
const t1=Date.now();for(const[t,n]of J){const f=`${od}/${n}.jpg`;if(fs.existsSync(f)&&a[0].startsWith('range'))continue;const u=await p.evaluate(t=>window.frame(t),t);fs.writeFileSync(f,Buffer.from(u.split(',')[1],'base64'))}
console.log('per frame',(Date.now()-t1)/J.length);await b.close();sv.close()})().catch(e=>{console.error(e);process.exit(1)});
