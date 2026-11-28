import {createRequire} from 'module';
const {chromium} = createRequire(import.meta.url)('playwright');
for (const v of [{args:['--force-device-scale-factor=2']},{args:['--force-device-scale-factor=2'], dpr:2},{args:[], dpr:2}]) {
  const b = await chromium.launch({args: v.args});
  const ctx = await b.newContext({viewport:{width:1500,height:744}, ...(v.dpr?{deviceScaleFactor:v.dpr}:{})});
  const p = await ctx.newPage(); await p.goto('http://localhost:4173/demo/');
  const cdp = await ctx.newCDPSession(p); let got=null;
  cdp.on('Page.screencastFrame', f => { const buf=Buffer.from(f.data,'base64'); if(!got) got=[buf.readUInt32BE(16), buf.readUInt32BE(20)]; cdp.send('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{}); });
  await cdp.send('Page.startScreencast',{format:'png', maxWidth: 4000, maxHeight: 4000});
  await p.mouse.move(100,100); await p.mouse.move(300,300); await p.waitForTimeout(800);
  const dpr = await p.evaluate(()=>devicePixelRatio);
  await cdp.send('Page.stopScreencast');
  console.log(JSON.stringify(v), 'dpr', dpr, 'frame', got);
  await b.close();
}
