# Outgrid Reels

Code-driven motion-graphics reels (Remotion + React + FFmpeg) for Outgrid Labs projects.

## Make a new reel

```bash
cd outgrid-reels
npm i --no-audit --no-fund                     # first time only
STYLE=lean scripts/new_reel.sh <project-name> voice.mp3 script.txt   # lean (dark) style; drop STYLE=lean for the light cream style
# edit reels/<project-name>/reel.jsx: SEGS from the printed pauses, CUTS, scenes
scripts/qa_stills.sh reels/<project-name> '{}' 100 300 500    # check stills/sheet.jpg
scripts/render_encode.sh reels/<project-name> <project-name>_v1
```

With Claude Code, open `outgrid-reels/` and ask for a reel. The skill in `.claude/skills/reel-motion-graphics/SKILL.md` has the full workflow and design rules.

## Layout

| Path | What |
|---|---|
| `.claude/skills/reel-motion-graphics/` | Claude skill: SKILL.md, scripts, example assets |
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
| `mushroom-youtube`: **Tarun Udyojak** YouTube channel (not Outgrid branded), 16:9 (5.5 min) mushroom-farming business breakdown: how it's grown, 3 types, demand, investment, the math, the sales problem, value-added products, scaling, 3 rules; vector art, chapters, synthesized sound effects, thumbnail (Marathi) | 5 min 28 s | `out/mushroom_youtube_v2.mp4` (Tarun Udyojak branding; `_v1` had Outgrid branding by mistake), `out/mushroom_youtube_thumbnail.jpg` |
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
| `jcb-hisab`: **Tarun Udyojak** brand (not Outgrid). What a JCB owner really keeps from ₹1,200/hour (diesel, tyres, operator, insurance, EMI, monsoon, after the loan). Photoreal path-traced 3D in Blender Cycles, HyperFrames overlay, ElevenLabs beds + music (Marathi) | 68 s | `out/jcb_hisab_v1.mp4` |
| `boring-business`: **Tarun Udyojak** brand (not Outgrid). Five college friends: four open 'cool' shops, the fifth supplies boxes; 18 months later the boring one earns (Marathi). Realistic 3D look (Blender Cycles) + HyperFrames overlay, reuses the `jcb-hisab` library | 57.3 s | `out/boring_business_v1.mp4` |
| `gala-agreement`: **Tarun Udyojak** brand (not Outgrid). A café owner puts ₹12 lakh into a rented unit on an 11-month agreement and loses it to the landlord's son (Marathi). Blender Cycles + HyperFrames overlay, voice Rutik, all new effects synthesized in `sound.py`, beds/music reused from the earlier reels | 62.6 s | `out/gala_agreement_v1.mp4` |
| `hyva-hisab`: **Tarun Udyojak** brand (not Outgrid). What the owner of a 10-wheel tipper really keeps out of ₹12,000 a day (Marathi). The truck is modelled in code (`blender/hyva.py`, no maker's badge); colour, normal, roughness and AO maps all come from one height field per surface (`blender/pbr.py`, `LOOK=flat` renders the untextured stage). Voice Rutik, all new effects synthesized in `sound.py` | 100 s | `out/hyva_hisab_v1.mp4` |
| `poha-brand`: **Tarun Udyojak** brand (not Outgrid). How to build a poha brand called पहाट in an 80 sq ft counter (Marathi). 35 fast-cut Blender Cycles shots (`blender/scenes.py`, props in `kit.py`: every poha flake is a mesh), "indigo dawn + turmeric" look, no people. Voice supplied by the owner (ElevenLabs), pauses cut and sped up 1.2x (v1: 1.3x) in `vo_edit.py`; words force-aligned by `align.py`, so every cue, cut and subtitle follows the VO. Subtitles are HTML rendered to PNGs by Playwright (`overlay/`), sound in `sound.py`. Rebuild: `align.py` → `vo_edit.py` → `timing.py` → `blender/render_all.sh <work>` (about 3.5 h on 4 cores) → `node overlay/render.cjs <dir>` → `sound.py` → `assemble.sh`. After a small speed change, `blender/retime.py` stretches finished clips instead of re-rendering | 87.3 s | `out/poha_brand_v2.mp4` (faster v1, 80.6 s: `out/poha_brand_v1.mp4`); cover `out/poha_cover.jpg` (`blender/cover.py` + `cover/`), post text `caption.txt` |
| `vadapav-brand`: **Tarun Udyojak** brand (not Outgrid). How to build a vadapav brand called चटका in a 100 sq ft open glass counter (Marathi). 38 fast-cut Blender Cycles shots in the same "Miniature Dukaan" style (`blender/scenes.py`, props in `props.py`, materials and sets in `kit.py`), chilli red / mirchi green / besan gold look, bevelled PBR props, depth of field, no volumetric light, no people. Fonts: Hind + Anek Devanagari only (digits always from Anek, Hind draws them in Latin shapes). Voice supplied by the owner (ElevenLabs), pauses cut and sped up 1.2x in `vo_edit.py` to match the pace of `poha-brand`; no CTA, ends on the Tarun Udyojak card. `timing.py` binds shots, subtitles and sound to the word times; order: `align.py`, `vo_edit.py`, `timing.py`, `sound.py`, `blender/render_all.sh <work>`, `overlay/render.cjs <work>/ov`, `assemble.sh`. | 87.4 s | `out/chatka_vadapav_v1.mp4`; cover `out/chatka_cover.jpg` (`blender/cover.py` + `cover/`), post text `caption.txt` |
| `bhau-kamavar`: **Tarun Udyojak** brand (not Outgrid). A shop owner hires a cousin on fixed pay to please the family; the cousin comes late and sits on the phone, and the two best staff resign (Marathi). Realistic 3D look (Blender Cycles) + HyperFrames overlay, reuses the `jcb-hisab` library | 58.0 s | `out/bhau_kamavar_v2.mp4` |
| `prasanna-bus`: **Tarun Udyojak** brand (not Outgrid). Is an ₹80 lakh AC sleeper bus a good business? Income, every cost, the EMI, and what five empty berths do to it (Marathi, ElevenLabs voice "Rutik"). Realistic 3D look (Blender Cycles) + HyperFrames overlay, reuses the `jcb-hisab` library | 97.4 s | `out/prasanna_bus_v1.mp4` |
| `taja-dairy`: **Tarun Udyojak** brand (not Outgrid). A plan for a farm-milk brand called "ताजं": name, place, products, the time-and-village print on every cap, monthly pass, 100 families = ₹2.5 lakh sales a month (Marathi, client's own voiceover). Realistic full-size 3D (Blender Cycles, no table-top models) + HyperFrames overlay in Hind + Anek Devanagari | 97.5 s | `out/taja_dairy_v1.mp4` |
