import {createRequire} from 'module';
const {chromium} = createRequire(import.meta.url)('playwright');
const b = await chromium.launch(); const p = await b.newPage({viewport:{width:390,height:900}, deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/price_features.html'); await p.evaluate(()=>document.fonts.ready);
// natural heights
const nat = await p.evaluate(()=>{document.documentElement.style.setProperty('--H','auto');
  document.querySelectorAll('.cta,.fine').forEach(e=>e.style.marginTop='14px');
  const r=[...document.querySelectorAll('.page')].map(pg=>Math.ceil(pg.getBoundingClientRect().height));
  document.querySelectorAll('.cta,.fine').forEach(e=>e.style.marginTop=''); return r;});
const H = Math.max(...nat); console.log('natural',nat,'H',H);
await p.evaluate(h=>document.documentElement.style.setProperty('--H',h+'px'),H);
await p.addStyleTag({content:`@page{size:390px ${H}px;margin:0}`});
await p.pdf({path:'CrusherDesk_Price_and_Features.pdf', width:'390px', height:H+'px', printBackground:true});
await p.screenshot({path:'prev_full.png', fullPage:true});
await b.close();
