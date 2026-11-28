// Recording scripts, one per VO section. Times are VO seconds (T('phrase')); A(t) waits until that VO time.
// usage: node scenes.mjs [dry] [section ...]
import {session, BASE} from './lib.mjs';
import {T, Tend} from './times.mjs';
import fs from 'fs';

const DRY = process.argv.includes('dry');
const ONLY = process.argv.slice(2).filter((a) => a !== 'dry');
const CL = new URL('../public/clips/', import.meta.url).pathname;

const sidebar = (name) => `aside a:has-text("${name}")`;
const rowOf = (text) => `tr:has-text("${text}")`;

/* ---------- section boundaries (VO seconds) ---------- */
export const SEC = {};
SEC.dash = [T('हा सगळा') - 0.35, T('गाडी नंबरचे') - 1.2];
SEC.trip = [SEC.dash[1], T('रिकाम्या') - 0.7];
SEC.weigh = [SEC.trip[1], T('सगळ्या ट्रिप्स') - 0.7];
SEC.trips = [SEC.weigh[1], T('प्रत्येक ग्राहकाची') - 0.7];
SEC.cust = [SEC.trips[1], T('किती ब्रासची') - 0.7];
SEC.roy = [SEC.cust[1], T('रोजची सुरुवातीची') - 0.7];
SEC.cash = [SEC.roy[1], T('प्रत्येक मालाचा') - 0.7];
SEC.stock = [SEC.cash[1], T('विक्री, माल') - 0.7];
SEC.rep = [SEC.stock[1], T('मालाचे दर') - 0.7];
SEC.set = [SEC.rep[1], T('क्रशरवर नेटवर्क') - 0.7];
SEC.off = [SEC.set[1], T('CrusherDesk मोबाईल') + 0.0];

const clockAt = (t) => new Date(new Date('2026-11-28T14:06:00+05:30').getTime() + t * 1000).toISOString();

async function run(name, fn, {path = '/', setup, viewport, dpr, mobile} = {}) {
  if (ONLY.length && !ONLY.includes(name)) return;
  const [T0, T1] = SEC[name] || [0, 10];
  const S = await session({dry: DRY, clock: clockAt(T0), viewport, dpr, mobile});
  S.page.setDefaultTimeout(9000);
  S.A = (t) => S.at(t - T0 - 0.3);   // lead: the cursor starts moving a beat before the word
  try {
    if (setup) await setup(S);
    if (path) await S.goto(path);
    await S.start(name);
    await fn(S, T0);
    await S.A(T1 + 0.25);
    await S.snap('end');
    await S.stop(0.05);
    if (!DRY) {
      const j = JSON.parse(fs.readFileSync(`${CL}${name}.json`, 'utf8')); j.T0 = T0; j.T1 = T1; fs.writeFileSync(`${CL}${name}.json`, JSON.stringify(j));
    }
  } catch (e) {
    console.log(`!! ${name}: ${e.message.split('\n').slice(0, 4).join(' | ')}`);
    await S.page.screenshot({path: `/tmp/claude-0/-home-user/f638ae22-1d2c-5e85-924b-139de4f1c192/scratchpad/err_${name}.png`}).catch(() => {});
    process.exitCode = 1;
  }
  await S.close();
}

/* ---------- 1. dashboard ---------- */
await run('dash', async (S) => {
  const P = S.page;
  await S.A(T('अ‍ॅप उघडताच') - 0.45);
  S.mark('load');
  await P.goto(BASE + '/', {waitUntil: 'commit'});
  await P.mouse.move(S.cx, S.cy);
  await S.A(T('ट्रिप्स', T('अ‍ॅप')) - 0.3); await S.hover('text=Trips today', {dy: 2.2});
  await S.A(T('ब्रास') - 0.25); await S.hover('text=Brass sold', {dy: 2.2});
  await S.A(T('विक्री') - 0.25); await S.hover('text=Sales today', {dy: 2.2});
  await S.A(T('रोख', T('विक्री')) - 0.25); await S.hover('text=Cash received', {dx: 0.6});
  await S.A(T('UPI') - 0.2); await S.hover('text=UPI received', {dx: 0.6});
  await S.A(T('उधारी', T('UPI')) - 0.2); await S.hover('text=Given on credit', {dx: 0.6});
  await S.snap('money');
  await S.A(T('गल्ल्यात') - 0.2); await S.hover('text=Cash in hand', {dx: 0.4});
  await S.A(T('मागच्या सात') - 0.4);
  for (const d of ['Mon', 'Wed', 'Fri', 'Today']) {
    const b = await S.box(`.recharts-cartesian-axis-tick-value >> text="${d}"`).catch(() => null);
    if (b) { await S.move(b.x + b.width / 2, b.y - 90, 0.45); await S.wait(0.12); }
  }
  await S.snap('chart');
  await S.A(T('थकलेली') - 0.6); await S.move(760, 520, 0.4); await S.scroll(560, 1.0);
  await S.hover('text=45 days overdue', {dx: 0.3});
  await S.A(T('बदललेली') - 0.1); await S.hover('span:has-text("Edited") >> nth=0', {dx: 0.6});
  await S.A(T('डिलीट केलेली') - 0.1); await S.hover('span:has-text("Deleted") >> nth=0', {dx: 0.6});
  await S.snap('attention');
  await S.A(T('दोन प्लांट') - 0.9); await S.move(760, 300, 0.4); await S.scroll(-560, 0.8);
  await S.click('button[aria-label="Plant"] >> visible=true');
  await S.A(T('प्रत्येकाचा') - 0.2); await S.click('[role=menuitemradio]:has-text("Chakan")');
  await S.snap('plant1');
  await S.A(T('दोन्हींचा') - 0.7); await S.click('button[aria-label="Plant"] >> visible=true');
  await S.wait(0.35); await S.click('[role=menuitemradio]:has-text("All plants")');
  await S.wait(0.6); await S.hover('a:has-text("New trip")', {dur: 0.9});
}, {setup: async (S) => { await S.page.goto('about:blank'); }, path: null});

/* ---------- 2. new trip ---------- */
await run('trip', async (S) => {
  const P = S.page;
  await S.wait(0.15); await S.click('a:has-text("New trip")');
  await S.A(T('गाडी नंबरचे') - 0.1); await S.click('text=Select vehicle');
  await S.A(T('आकडे') - 0.15); await S.type('8962', {cps: 5});
  await S.A(T('लगेच सापडते') - 0.3); await S.click('[role=dialog] ul button >> nth=0');
  await S.snap('veh');
  await S.A(T('ग्राहक निवडला') - 0.5); await S.click('text=Select customer');
  await S.wait(0.2); await S.type('Patil', {cps: 8});
  await S.wait(0.15); await S.click('[role=dialog] ul button >> nth=0');
  await S.A(T('साईट') - 0.1); await S.hover('text=Delivery site', {dx: 2.5, dy: 2.2});
  await S.A(T('ठरलेला दर') - 0.9); await S.move(700, 600, 0.4); await S.scroll(300, 0.7);
  await S.click('#sec-material button:has-text("20 mm")');
  await S.hover('text=/rate · since/', {dx: 0.5});
  await S.snap('rate');
  await S.A(T('ब्रास किंवा टन') - 0.25);
  await S.click('#sec-material input >> nth=0');
  await S.type('4.5', {cps: 6});
  await S.hover('#sec-material button:has-text("Ton")', {dur: 0.4}); await S.wait(0.2);
  await S.hover('#sec-material button:has-text("Brass")', {dur: 0.3});
  await S.A(T('भाडं') - 0.3); await S.hover('text=Bill >> nth=0', {dx: 3, dy: 3});
  await S.A(T('रक्कम तयार') - 0.2); await S.hover('text=Total >> nth=0', {dx: 4});
  await S.snap('bill');
  await S.A(T('DigiTP पासचा') - 0.9); await S.move(700, 560, 0.3); await S.scroll(330, 0.6);
  await S.click('button:has-text("Scan DigiTP")');
  await S.A(T('स्कॅन करा') - 0.1);
  const shutter = P.locator('[role=dialog] button.size-\\[72px\\], [role=dialog] button:has(.size-\\[58px\\])').first();
  await S.click(await shutter.count() ? shutter : P.locator('[role=dialog] button').nth(3));
  await S.A(T('पास नंबर') - 0.2); await S.hover('text=Read from pass', {dx: -2});
  await S.snap('pass');
  await S.A(T('रोख', T('पास नंबर')) - 0.6); await S.move(700, 560, 0.3); await S.scroll(260, 0.5);
  await S.hover('#sec-payment button:has-text("Cash")', {dur: 0.35});
  await S.A(T('UPI', T('पास नंबर')) - 0.15); await S.hover('#sec-payment button:has-text("UPI")', {dur: 0.3});
  await S.A(T('उधारी की') - 0.15); await S.hover('#sec-payment button:has-text("Credit")', {dur: 0.3});
  await S.A(T('थोडे आत्ता') - 0.3); await S.click('#sec-payment button:has-text("Partial")', {dur: 0.3});
  await S.click('#paidNow', {dur: 0.3}); await S.type('5000', {cps: 11});
  await S.snap('pay');
  await S.move(1180, 380, 0.3); await S.scroll(-900, 0.45);
  await S.A(T('चलन लगेच') - 0.45); await S.click('button:has-text("Save & Print") >> nth=0', {dur: 0.35});
  await P.waitForURL(/challan/);
  const png = new URL('../public/challan.png', import.meta.url).pathname;
  if (!fs.existsSync(png)) await P.locator('main .flex.justify-center > div').first().screenshot({path: png}).catch(() => {});
  await S.A(T('थर्मल प्रिंटरवर') - 0.2); S.mark('print'); await S.click('button:has-text("Print")', {dur: 0.4});
  await S.snap('challan');
  await S.A(T('WhatsApp वर जातं') - 0.5); S.mark('wa'); await S.click('button:has-text("Send on WhatsApp")', {dur: 0.35});
}, {setup: async (S) => { await S.goto('/'); await S.app(() => window.__app.getState().updateSettings({gstByPlant: {p1: true, p2: false}})); }, path: '/'});

/* ---------- 3. weighbridge ---------- */
await run('weigh', async (S) => {
  const P = S.page;
  await S.wait(0.1); await S.click(sidebar('Weighbridge'));
  await S.A(T('भरलेल्या') - 0.4); await S.click('button:has-text("Weigh out") >> nth=0');
  await S.snap('scale');
  await S.A(T('थेट घेतलं') + 0.2);
  const save = P.locator('main button:has-text("Save"), main button:has-text("Capture"), main button:has-text("Take weight")').first();
  if (await save.count()) await S.click(save);
  await S.snap('saved');
  await S.A(T('नेट वजनावरून') - 0.3);
  const mk = P.locator('main div').filter({hasText: /^MH 14 HD 9496/}).first().locator('xpath=ancestor::*[.//button[contains(., "Make challan")]][1]').locator('button:has-text("Make challan")');
  await S.click((await mk.count()) ? mk.first() : 'button:has-text("Make challan") >> nth=-1');
  await S.snap('mk');
  await S.A(T('ब्रास किंवा', T('नेट')) - 0.2); await S.click('#sec-material button:has-text("20 mm")');
  await S.A(T('आपोआप भरलं') - 0.2); await S.hover('#sec-material input >> nth=0', {dx: 0.4});
  await S.snap('auto');
  await S.A(T('वजन हाताने') - 0.8); await P.goBack(); await S.wait(0.5);
  await S.move(700, 560, 0.3); await S.scroll(420, 0.7);
  await S.hover('text=Manual weight >> nth=0', {dx: 0.4});
  await S.snap('manual');
}, {path: '/trips/'});

/* ---------- 4. trips ---------- */
await run('trips', async (S) => {
  const P = S.page;
  await S.wait(0.1); await S.click(sidebar('Trips'));
  await S.A(T('दिवसाप्रमाणे')); await S.click('button:has-text("Yesterday") >> nth=0'); await S.wait(0.55);
  await S.click('button:has-text("Today") >> nth=0', {dur: 0.3});
  await S.A(T('गाडी,', T('दिवसाप्रमाणे'))); await S.click('input[placeholder*="Search"]', {dur: 0.35});
  await S.type('MH 12 CU', {cps: 13});
  await S.snap('search');
  await S.A(T('कारण टाकल्याशिवाय') - 0.9); await S.click(`${rowOf('Open')} >> nth=0`, {dx: 0.4, dur: 0.35});
  await S.wait(0.4); await S.click('[role=dialog] button:has-text("Edit trip")', {dur: 0.35});
  await S.snap('edit');
  await S.A(T('बदलता येत नाही') - 0.3); await S.click('#e-qty', {dx: 0.8, dur: 0.3}); await P.keyboard.press('Control+a'); await S.type('3.5', {cps: 10});
  await S.click('[role=dialog] button:has-text("Wrong quantity")', {dur: 0.3});
  await S.A(T('कुणी, कधी') - 0.1); await S.click('[role=dialog] button:has-text("Save changes")', {dur: 0.35});
  await S.wait(0.3); await S.hover('[role=dialog] >> text=Edit history', {dy: 2.5, dur: 0.4});
  await S.snap('history');
  await S.A(T('डिलीट केलेलं') - 0.4); await S.click('[role=dialog] button:has-text("Delete trip")', {dur: 0.35});
  await S.wait(0.3); await S.click('[role=dialog] button:has-text("Duplicate entry")', {dur: 0.3});
  await S.snap('del');
  await S.A(T('रिसायकल बिनमध्ये')); await S.click(P.locator('[role=dialog]').last().locator('button:has-text("Delete trip")'), {dur: 0.3});
  await S.A(T('परत आणू') - 0.4); await S.click('[data-sonner-toast] button:has-text("Undo")', {dur: 0.4});
  await S.snap('restored');
}, {path: '/weighbridge/'});

/* ---------- 5. customers ---------- */
await run('cust', async (S) => {
  const P = S.page;
  await S.wait(0.1); await S.click(sidebar('Customers'));
  await S.A(T('बाकी', T('प्रत्येक ग्राहकाची')) - 0.2); await S.hover('th:has-text("Balance")', {dy: 3});
  await S.A(T('क्रेडिट मर्यादा') - 0.2); await S.hover(`${rowOf('Kale RMC')} >> text=/% of/`, {dx: 0.5});
  await S.A(T('थकली आहे') - 0.4); await S.hover(`${rowOf('Kale RMC')} >> text=overdue`, {dx: 0.5});
  await S.A(T('मर्यादा ओलांडली') - 0.4); await S.click('button:has-text("Over limit")');
  await S.A(T('लाल रंगात') - 0.2); await S.hover(`${rowOf('Sai Krupa')} >> text=of ₹50K`, {dx: 0.5});
  await S.snap('red');
  await S.A(T('ट्रिप आणि पेमेंटसह') - 0.6); await S.click('main button:has-text("All")');
  await S.wait(0.3); await S.click(rowOf('Kale RMC'), {dx: 0.2});
  await S.A(T('एका क्लिकमध्ये') - 0.3); S.mark('stmt'); await S.click('button:has-text("Send statement")');
  await S.A(T('पेमेंट आलं') - 0.3); await S.click('button:has-text("Receive payment")');
  await S.A(T('रक्कम नोंदवा') - 0.4); await S.click('[role=dialog] input >> nth=0'); await S.type('50000', {cps: 7});
  await S.A(T('UPI', T('रक्कम नोंदवा')) - 0.2); await S.click('[role=dialog] button:has-text("UPI")');
  await S.A(T('चेकने') - 0.2); await S.hover('[role=dialog] button:has-text("Cheque")', {dur: 0.3});
  await S.wait(0.35); await S.hover('[role=dialog] button:has-text("UPI")', {dur: 0.3});
  await S.snap('pay');
  await S.A(T('बाकी लगेच') - 0.4); await S.click('[role=dialog] button:has-text("Save payment")');
  await S.wait(0.2); await S.hover('text=Balance due', {dy: 2});
  await S.A(T('जास्त आलेले') - 0.3); await S.click('button:has-text("Receive payment")');
  await S.wait(0.2); await S.click('[role=dialog] input >> nth=0'); await S.type('260000', {cps: 9});
  await S.snap('advance');
}, {path: '/trips/'});

/* ---------- 6. royalty ---------- */
await run('roy', async (S) => {
  await S.wait(0.1); await S.click(sidebar('Royalty'));
  await S.A(T('शिल्लक आहे') - 0.3); await S.hover('text=brass left >> nth=0', {dx: 0.3});
  await S.A(T('किती दिवस पुरेल') - 0.3); await S.hover('text=not enough for a full day', {dx: 0.5});
  await S.A(T('सावध करते') - 0.6); await S.hover('text=Running low', {dx: 0.5});
  await S.A(T('पासशिवाय') - 0.3); await S.hover('text=Trips without pass', {dy: 2});
  await S.A(T('एका फिल्टरमध्ये') - 0.4); await S.click('button:has-text("No pass")');
  await S.snap('nopass');
  await S.A(T('पार्टी पास') - 0.4); await S.click('button:has-text("Party passes")');
  await S.A(T('रॉयल्टी खरेदीही') - 0.3); await S.click('button:has-text("Purchases")');
  await S.snap('purch');
}, {path: '/customers/'});

/* ---------- 7. cash book ---------- */
await run('cash', async (S) => {
  await S.wait(0.1); await S.click(sidebar('Cash book'));
  await S.A(T('सुरुवातीची कॅश') - 0.2); await S.hover('text=Opening cash >> nth=0', {dy: 2});
  await S.A(T('आलेली रोख') - 0.2); await S.hover('text=Cash in >> nth=0', {dy: 2});
  await S.A(T('झालेला खर्च') - 0.2); await S.hover('text=Cash out >> nth=0', {dy: 2});
  await S.A(T('गल्ल्यातली शिल्लक') - 0.2); await S.hover('text=Cash in hand >> nth=0', {dy: 2});
  await S.A(T('प्रत्येक नोंदीसह') - 0.2); await S.hover('th:has-text("Balance")', {dy: 4});
  await S.A(T('डिझेल') - 0.6); await S.click('button:has-text("Add expense")');
  await S.A(T('डिझेल') - 0.05); await S.click('[role=dialog] button:has-text("Diesel")');
  await S.A(T('मजुरी') - 0.1); await S.hover('[role=dialog] button:has-text("Labour")', {dur: 0.3});
  await S.A(T('दुरुस्ती') - 0.1); await S.hover('[role=dialog] button:has-text("Repairs")', {dur: 0.3});
  await S.wait(0.2); await S.click('[role=dialog] button:has-text("Diesel")');
  await S.click('[role=dialog] input >> nth=0'); await S.type('6500', {cps: 7});
  await S.A(T('बिलाचा फोटो') - 0.3); await S.hover('[role=dialog] >> text=Attach bill photo');
  await S.snap('exp');
  await S.A(T('जोडा') + 0.1); await S.click('[role=dialog] button:has-text("Save expense")', {dur: 0.35});
  await S.wait(0.25); await S.move(1100, 450, 0.35); await S.scroll(330, 0.7);
  await S.hover('text=Not in the cash box', {dy: 3.2, dx: 0.6});
  await S.snap('bank');
}, {path: '/royalty/'});

/* ---------- 8. stock ---------- */
await run('stock', async (S) => {
  await S.wait(0.1); await S.click(sidebar('Stock'));
  await S.A(T('शिल्लक स्टॉक') - 0.2); await S.hover('th:has-text("In stock")', {dy: 3});
  await S.A(T('आजचं उत्पादन') - 0.2); await S.hover('th:has-text("Made today")', {dy: 3});
  await S.A(T('आजची विक्री') - 0.2); await S.hover('th:has-text("Sold today")', {dy: 3});
  await S.A(T('किती दिवस पुरेल', T('आजची विक्री')) - 0.2); await S.hover('th:has-text("Days left")', {dy: 3});
  await S.A(T('संपत आला') - 0.3); await S.hover(`${rowOf('Crush Sand')} >> text=Low`, {dx: 0.5});
  await S.snap('low');
  await S.A(T('स्टॉकमध्ये फरक') - 0.3); await S.click('button:has-text("Adjust")');
  await S.wait(0.2); await S.click('[role=dialog] button:has-text("Crush Sand")');
  await S.click('[role=dialog] input >> nth=0'); await S.type('2', {cps: 5});
  await S.A(T('कारण टाकून') - 0.2); await S.click('[role=dialog] button:has-text("Physical count")');
  await S.snap('adj');
  await S.A(T('दुरुस्ती करता') - 0.1); await S.click('[role=dialog] button:has-text("Save correction")');
}, {path: '/cashbook/'});

/* ---------- 9. reports ---------- */
await run('rep', async (S) => {
  await S.wait(0.1); await S.click(sidebar('Reports'));
  await S.A(T('माल,', T('विक्री, माल')) - 0.1); await S.click('button:has-text("Materials")');
  await S.A(T('ग्राहक,', T('विक्री, माल')) - 0.1); await S.click('main button:has-text("Customers")');
  await S.A(T('खर्च आणि') - 0.1); await S.click('button:has-text("Expenses")');
  await S.A(T('उधारीच्या वयाचे') - 0.1); await S.click('button:has-text("Dues ageing")');
  await S.A(T('साठ दिवसांपेक्षा') - 0.3); await S.hover('text=Over 60 days >> nth=0', {dy: 2});
  await S.A(T('फोन करायचा') - 0.4); await S.hover('th:has-text("61")', {dy: 3});
  await S.snap('dues');
  await S.A(T('Excel मध्ये') - 0.4); S.mark('dl'); await S.click('button:has-text("Download CSV")');
}, {path: '/stock/'});

/* ---------- 10. settings ---------- */
await run('set', async (S) => {
  const P = S.page;
  await S.wait(0.1); await S.click(sidebar('Settings'));
  await S.A(T('मालाचे दर') - 0.2); await S.click('main button:has-text("Materials & rates"), main a:has-text("Materials & rates")');
  await S.wait(0.3); await S.hover('input >> nth=2', {dx: 0.5});
  await S.A(T('GST,', T('मालाचे दर')) - 0.2); await S.click('main :text-is("GST")');
  await S.A(T('रॉयल्टीचा दर') - 0.2); await S.click('main :text-is("Royalty")');
  await S.A(T('WhatsApp सेटिंग्ज') - 0.2); await S.click('main :text-is("WhatsApp")');
  await S.snap('wa');
  await S.A(T('भागीदार') - 0.4); await S.click('main :text-is("Users & permissions")');
  await S.A(T('अकाउंटंट') - 0.2); await S.hover('th:has-text("Accountant")', {dy: 3});
  await S.A(T('ऑपरेटर यांनी') - 0.2); await S.hover('th:has-text("Operator")', {dy: 3});
  await S.snap('perm');
  await S.A(T('ऑपरेटर फक्त') - 0.9); await S.click('header a:has-text("New trip")');
  await S.A(T('बनवतो') - 0.5); await S.click('header button:has-text("Rajendra")');
  await S.wait(0.25); await S.click('[role=menuitemradio]:has-text("Sandeep")');
  await S.A(T('पैशांचा हिशोब') - 0.1); await S.hover(sidebar('Royalty'), {dx: 0.3, dy: 3.2, dur: 0.7});
  await S.snap('operator');
}, {path: '/reports/'});

/* ---------- 11. offline ---------- */
await run('off', async (S) => {
  const P = S.page;
  await S.wait(0.05); await S.click('button:has-text("MH 14 JN 2942") >> nth=0', {dur: 0.45});
  await S.click('#sec-material button:has-text("Crush Sand")', {dur: 0.4});
  await S.A(T('नेटवर्क नसलं') - 0.15); S.mark('wifi-off'); await S.app(() => window.__app.getState().setOffline(true));
  await S.click('#sec-material input >> nth=0'); await S.type('3', {cps: 5});
  await S.A(T('प्रिंट होतं') - 0.5); await S.click('button:has-text("Save & Print") >> nth=0');
  await S.snap('offline');
  await S.A(T('नेटवर्क आलं') - 0.1); S.mark('wifi-on'); await S.app(() => window.__app.getState().setOffline(false));
  await S.wait(0.6); await S.snap('sync');
}, {path: '/trips/new/', setup: async (S) => { await S.goto('/'); await S.app(() => window.__app.getState().setRole('operator')); }});

/* ---------- 12. mobile + tablet clips for the devices shot ---------- */
for (const [name, vp, dpr] of [['phone', {width: 402, height: 874}, 3], ['tablet', {width: 1180, height: 820}, 2]]) {
  SEC[name] = [T('CrusherDesk मोबाईल') - 0.3, T('चलन, वजन', T('CrusherDesk मोबाईल')) - 0.2];
  await run(name, async (S) => {
    await S.wait(0.8); await S.move(vp.width * 0.5, vp.height * 0.6, 0.2); await S.scroll(name === 'phone' ? 520 : 300, 2.2);
  }, {path: '/', viewport: vp, dpr, mobile: name === 'phone'});
}

fs.writeFileSync(new URL('../sections.json', import.meta.url), JSON.stringify(SEC, null, 1));
