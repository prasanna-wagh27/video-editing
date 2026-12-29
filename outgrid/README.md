# Outgrid Reels

Code-driven motion-graphics reels (Remotion + React + FFmpeg) for Outgrid Labs projects.

## Make a new reel

```bash
cd outgrid
npm i --no-audit --no-fund                     # first time only
STYLE=lean scripts/new_reel.sh <project-name> voice.mp3 script.txt   # lean (dark) style; drop STYLE=lean for the light cream style
# edit reels/<project-name>/reel.jsx: SEGS from the printed pauses, CUTS, scenes
scripts/qa_stills.sh reels/<project-name> '{}' 100 300 500    # check stills/sheet.jpg
scripts/render_encode.sh reels/<project-name> <project-name>_v1
```

With Claude Code, open `outgrid/` and ask for a reel. The skill in `../.claude/skills/reel-motion-graphics/SKILL.md` has the full workflow and design rules.

## Layout

| Path | What |
|---|---|
| `../.claude/skills/reel-motion-graphics/` | Claude skill: SKILL.md, scripts, example assets |
| `shared/lean.jsx` | **Lean style** (dark, premium, one hero visual per scene, text hook): tokens, glass cards, chips, icons, real logos, `TextHook`, `LeanVideo`, `LeanOutro` |
| `shared/wide.jsx` | **16:9 YouTube layout** (1920×1080) on the lean kit: `WideVideo` (chapter chip, watermark, progress, one-line subtitles), `WideOutro` |
| `shared/logos/` | Real logo SVGs (99acres, Excel, Google Maps/Pay/Play, App Store, PhonePe, Paytm, YouTube); lean reels link it as `public/logos` |
| `shared/kit.jsx` | Brand (mark, lockup, watermark, outro), fonts, helpers, captions, HUD, transitions, chat mockups, icons |
| `shared/fonts/` | Anek Devanagari (default), Baloo 2 |
| `shared/brand/` | Outgrid Labs brand sheet |
| `shared/templates/` | `lean-reel.jsx` (lean style starter), `starter-reel.jsx` (light style), `food-app-reel.jsx` (original reference) |
| `scripts/` | `new_reel.sh`, `vo_pauses.sh`, `qa_stills.sh`, `stills_fast.mjs` (many stills, one bundle), `render_encode.sh` (`AUDIO=mix.wav` for a mix), `sfx_mix.py` (synthesized sound effects under the VO), `align_whisper.py` (`ALIGN_BAND=20` for long VOs), `find_browser.sh` |
| `reels/<name>/` | `reel.jsx`, `script.txt`, `public/vo.mp3`, `out/*.mp4` |

## Reels

| Reel | Length | Final file |
|---|---|---|
| `clinic-whatsapp-ai`: clinic patient journey with a WhatsApp AI assistant (Marathi) | 70 s | `out/clinic_reel_outgrid.mp4` (earlier: `_v1`, `_v2_inter`) |
| `blinkit-small-town-delivery`: small-town grocery delivery, zero-inventory model, unit economics, 4 apps (Marathi) | 99 s | `out/blinkit_small_town_v2.mp4` (earlier: `_v1`) |
| `distributor-order-app`: distributor/wholesaler retailer ordering app + dashboard, "ORDER" comment CTA (Marathi) | 67 s | `out/distributor_order_app_v2.mp4` (earlier: `_v1`) |
| `realestate-crm`: Real Estate CRM, leads from 99acres / Facebook / walk-ins, WhatsApp automation, reports (Marathi, dark style) | 61.5 s | `out/realestate_crm_v2.mp4` (earlier: `_v1`) |
| `homerun-startup`: HomeRun startup story (construction-material quick commerce), lean light style, real team photo + logo (Marathi) | 72 s | `out/homerun_startup_v3.mp4` (Whisper-aligned captions; earlier `_v1`, `_v2`) |
| `country-delight`: Country Delight startup story (dairy subscription app), lean light style, real founders + product photos + logo (Marathi) | 73 s | `out/country_delight_v2.mp4` (Whisper-aligned captions; earlier `_v1`) |
| `scrapuncle-bhangar`: digital bhangarwala reel: ScrapUncle (Mukul Chhabra, Shark Tank, ₹15.5 Cr), The Kabadiwala, Scrapdeal, your-city math (₹60–80k/month), comment "भंगार" CTA; real photos, synthesized SFX (Marathi) | 75 s | `out/bhangar_v1.mp4` |
| `zomato-order`: how Zomato earns from one ₹300 order (commission 20–30%, platform fee ₹2→₹15, ads, COD fee, ₹75–100+/order, costs, lakhs of orders), DM Outgrid Labs CTA; real Zomato wordmark, no hook headline, synthesized SFX (Marathi) | 66 s | `out/zomato_v2.mp4` (v2: contact number in outro) |
| `realestate-leads`: Real estate missed calls → one dashboard, WhatsApp auto-reply, reminders, site visits, brochure, AI agent calls (Marathi, lean light) | 57 s | `out/realestate_leads_v1.mp4` |
| `clinic-website`: "If I built your clinic website": Google SEO, ChatGPT recommendations, booking + WhatsApp (Marathi, NEW iso style `shared/iso.jsx`) | 86 s | `out/clinic_website_v1.mp4` |
| `mai-chatgpt-marathi`: Marathi AI Institute brand, talk to ChatGPT in Marathi (NEW MAI style `shared/mai.jsx`: halftone paper, red italic serif accents, outline vectors) | 46 s | `out/mai_chatgpt_marathi_v1.mp4` |
| `mai-chatgpt-settings`: Marathi AI Institute, 3 ChatGPT settings (MAI style + realistic iPhone with ChatGPT iOS settings screens, `iphone.jsx`) | 82 s | `out/mai_chatgpt_settings_v1.mp4` |
| `business-process-audit`: 3 things leaking money every month, comment AUDIT CTA (Outgrid ISO style, office/shop iso props, iso keycaps) | 49 s | `out/business_process_audit_v1.mp4` |
| `crusherdesk`: CrusherDesk product reel (3 different trip counts → gate entry, offline, live mobile dashboard, DM/WhatsApp CTA; Outgrid ISO style + realistic iPhone) | 47 s | `out/crusherdesk_v2.mp4` |
| `crusherdesk-v3`: CrusherDesk reel v3, new VO (paper receipts/vahi → Marathi offline app: 10-sec gate entry, WhatsApp/print receipt, credit/cash/boulder/diesel dashboard, operator hides amounts, comment "CRUSHER" CTA); Outgrid ISO style + realistic iPhone, SFX mix | 66.5 s | `out/crusherdesk_v3.mp4` |
| `zepto-carousel`: Instagram carousel, 9 slides 1080x1350 (exported 2x), how Zepto delivers in 10 min; type-led editorial on the Outgrid light background, real Zepto app icon + WhatsApp CTA | 9 slides | `out/slide_01..09.png` |
| `crusher-dispatch`: Marathi reel, crusher & dispatch software in 6 steps (weighbridge, one-click slips, QR gate, live stock, GPS + OTP, credit/WhatsApp reminders); ISO style with bright orange industrial vectors, SFX mix | 110 s | `out/crusher_dispatch_v1.mp4` |
| `porter-app`: Porter-like tempo booking app for your city (how it works, 3 apps, 3 revenue streams, ₹3 lakh example, ₹2 lakh cost), lean light style, real Google Maps / GPay / PhonePe / Paytm / Play / App Store logos (Marathi) | 67 s | `out/porter_app_v2.mp4` (real Porter logo + photo in hook; earlier `_v1`) |
| `kulhad-app-demo`: **KulhadKart** concept app (kulhad ordering + unit setup + buyer connect), scripted HTML app screen-recorded with Playwright (`record.mjs`), plus Marathi concept-note PDF (`pdf.mjs`) | 60 s | `out/kulhadkart_screen_recording.mp4` (raw phone), `out/kulhadkart_demo_reel.mp4` (1080×1920 framed), `out/KulhadKart_Concept_Note.pdf` |
| `bhangar-app-demo`: **Digital Bhangarwala** app demo for the bhangar reel's 'भंगार' CTA (book pickup → track → digital weighing → UPI payment → owner app), scripted HTML app screen-recorded with Playwright (`record.mjs`), plus 7-page Marathi business plan PDF (`pdf.mjs`), Outgrid Labs branding | 57 s | `out/bhangarwala_screen_recording.mp4` (raw phone), `out/bhangarwala_demo_reel.mp4` (1080×1920 framed), `out/Digital_Bhangarwala_Business_Plan.pdf` |
| `crusherdesk-mac-demo`: **CrusherDesk product demo** (Marathi VO, 16:9, 4K): isometric intro, then a real macOS screen recording of the actual CrusherDesk web app (Playwright-driven, 2x DPR, time-dilated capture: `rec/scenes.mjs`), camera zooms, printer/WhatsApp/download overlays, devices shot | 3 min 47 s | `out/crusherdesk_mac_demo_v1_1080p.mp4` (the 4K file is too big for GitHub; render it again with `SCALE=2`) |
| `crusherdesk-night`: CrusherDesk reel (Marathi), 9:16, app screens captured from the real web app (`rec/shots.mjs`), Outgrid ISO style | 88 s | `out/crusherdesk_night_v1.mp4` |
| `crusherdesk-app-demo`: CrusherDesk app walkthrough for prospects (Marathi). The real screen recording re-cut to the voiceover, gentle zooms, one-line word captions, price + WhatsApp end card; Python/OpenCV compositor in `build/` | 3 min 59 s | `out/crusherdesk_app_demo_v1.mp4` (`_whatsapp` = under 16 MB) |
| `crusherdesk-app-reel`: 54 s CrusherDesk reel (Marathi) on the same real recording: night-hisab hook, dumper hauls the slips away, app pieces lift out as they are spoken, music + SFX, contact number on every frame | 54 s | `out/crusherdesk_app_reel_v1.mp4` |

## Other work

| Folder | What |
|---|---|
| `collateral/pricing/` | CrusherDesk price and features PDF (`price_features.html` → `render.mjs`) |
| `trustmrr/` | TrustMRR startup list by category (`trustmrr_pull.py`, needs `TRUSTMRR_KEY`; result in `trustmrr_results.csv`) |
