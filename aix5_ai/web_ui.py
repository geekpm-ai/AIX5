from __future__ import annotations

INDEX = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Edge AI Vision</title>
<style>:root{--bg:#07090b;--bg2:#0a0e12;--panel:#0d1217;--panel2:#111820;--ink:#f1f4f2;--muted:#89949b;--line:#26313a;--line2:#34414a;--brand:#ff7a18;--brand2:#ff9b3d;--soft:rgba(255,122,24,.14);--soft2:rgba(255,122,24,.06);--ok:#54d89b;--warn:#f2b84b;--danger:#ff5f56;--shadow:0 18px 60px rgba(0,0,0,.38),0 0 0 1px rgba(255,255,255,.02) inset;font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;color:var(--ink);background:var(--bg)}*{box-sizing:border-box}.sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}html{min-height:100%;background:var(--bg)}body{min-height:100vh;margin:0;background:radial-gradient(circle at 90% -10%,rgba(255,122,24,.11),transparent 32%),radial-gradient(circle at 0% 100%,rgba(255,122,24,.055),transparent 30%),var(--bg);color:var(--ink);position:relative}body:before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.22;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.025) 1px,transparent 1px);background-size:44px 44px;mask-image:linear-gradient(to bottom,black,transparent 88%)}body:after{content:"";position:fixed;inset:0;pointer-events:none;opacity:.045;background:repeating-linear-gradient(0deg,transparent 0,transparent 3px,rgba(255,122,24,.55) 4px,transparent 5px);mix-blend-mode:screen}button,input,select,textarea{font:inherit}.hidden{display:none!important}.shell{max-width:1540px;margin:auto;padding:28px 30px 54px;position:relative;z-index:1}.login{max-width:420px;margin:13vh auto;background:linear-gradient(145deg,rgba(18,24,30,.96),rgba(8,11,14,.98));border:1px solid var(--line2);border-radius:16px;padding:34px;box-shadow:var(--shadow),0 0 60px rgba(255,122,24,.08);position:relative;overflow:hidden}.login:before,.panel-card:before,.preview-card:before,.card:before{content:"";position:absolute;inset:0;pointer-events:none;border-top:1px solid rgba(255,122,24,.22);opacity:.65}.login:after{content:"EDGE NODE // AUTHORIZED ACCESS";position:absolute;right:16px;bottom:12px;color:rgba(255,122,24,.35);font:10px ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.14em}.brandmark{display:flex;align-items:center;gap:11px;color:var(--brand);font-weight:780;letter-spacing:.16em;font-size:12px}.branddot{width:12px;height:12px;border-radius:3px;background:var(--brand);box-shadow:0 0 0 5px var(--soft),0 0 22px rgba(255,122,24,.75)}h1,h2,h3,p{margin-top:0}.login h1{font-size:34px;margin:26px 0 9px;letter-spacing:-.045em;color:#fff}.sub{color:var(--muted);font-size:13px;line-height:1.65}.field{margin:16px 0}.field label{display:block;color:#aab3b8;font-size:12px;margin-bottom:7px;letter-spacing:.03em}.field input,.field select,.field textarea{width:100%;border:1px solid #303b44;background:#080c10;color:var(--ink);border-radius:8px;padding:11px 12px;outline:none;box-shadow:0 3px 16px rgba(0,0,0,.2) inset}.field input::placeholder{color:#59656d}.field input:focus,.field select:focus,.field textarea:focus{border-color:var(--brand);box-shadow:0 0 0 3px var(--soft),0 3px 16px rgba(0,0,0,.3) inset}.btn{border:1px solid #34414a;border-radius:7px;background:#111820;color:#d8dedf;padding:10px 14px;cursor:pointer;transition:.18s ease;white-space:nowrap;box-shadow:0 3px 12px rgba(0,0,0,.18)}.btn:hover{border-color:var(--brand);color:var(--brand);transform:translateY(-1px);box-shadow:0 0 18px rgba(255,122,24,.13)}.btn.primary{background:linear-gradient(135deg,#ff8b28,#e85e09);border-color:#ff8a24;color:#090b0d;font-weight:750;box-shadow:0 0 22px rgba(255,122,24,.24)}.btn.primary:hover{background:linear-gradient(135deg,#ff9d46,#f06a10);color:#090b0d}.btn.ghost{background:transparent}.btn.danger{color:#ff8179;border-color:#623a3c}.topbar{display:flex;justify-content:space-between;align-items:center;padding-bottom:24px;border-bottom:1px solid var(--line);position:relative}.topbar:after{content:"";position:absolute;bottom:-1px;left:0;width:170px;height:2px;background:var(--brand);box-shadow:0 0 14px rgba(255,122,24,.8)}.top-left{display:flex;align-items:center;gap:16px}.top-title{font-size:29px;letter-spacing:-.05em;margin:0;color:#fff}.top-meta{color:#87939a;font-size:12px;margin-top:5px}.top-actions{display:flex;gap:8px;align-items:center}.tabs{display:flex;gap:5px;margin:20px 0 24px;padding:5px;background:rgba(14,19,24,.86);border:1px solid var(--line);border-radius:10px;overflow:auto;box-shadow:var(--shadow)}.tab{border:1px solid transparent;border-radius:7px;background:transparent;padding:11px 15px;color:#89949b;cursor:pointer;white-space:nowrap;transition:.18s ease}.tab:hover{color:var(--brand);border-color:rgba(255,122,24,.22)}.tab.active{background:linear-gradient(180deg,rgba(255,122,24,.18),rgba(255,122,24,.07));color:var(--brand2);border-color:rgba(255,122,24,.44);box-shadow:0 0 18px rgba(255,122,24,.1) inset,0 0 15px rgba(255,122,24,.08);font-weight:700}.panel{display:none}.panel.active{display:block}.section-head{display:flex;justify-content:space-between;align-items:end;gap:18px;margin-bottom:18px}.section-title{font-size:21px;margin:0 0 5px;letter-spacing:-.025em;color:#fff}.section-desc{margin:0;color:var(--muted);font-size:13px}.metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:20px}.metric{background:linear-gradient(145deg,#111820,#0b0f13);border:1px solid var(--line);border-radius:10px;padding:16px;box-shadow:var(--shadow);position:relative;overflow:hidden}.metric:after{content:"";position:absolute;right:-25px;top:-25px;width:90px;height:90px;border:1px solid rgba(255,122,24,.19);transform:rotate(45deg)}.metric-label{color:#8f9ba1;font-size:11px;letter-spacing:.08em;text-transform:uppercase}.metric-value{font-size:25px;font-weight:750;letter-spacing:-.045em;margin-top:7px;color:var(--brand2)}.metric-foot{color:#68757d;font-size:11px;margin-top:4px}.preview-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(460px,1fr));gap:16px}.preview-card{background:linear-gradient(145deg,#111820,#0c1014);border:1px solid var(--line);border-radius:12px;overflow:hidden;box-shadow:var(--shadow);position:relative}.preview-media{background:#050708;aspect-ratio:16/9;display:grid;place-items:center;overflow:hidden;border-bottom:1px solid #232e35}.preview-media img{display:block;width:100%;height:100%;object-fit:contain}.preview-media video.webrtc-video{display:block;width:100%;height:100%;object-fit:contain;background:#050708}.video-stage{position:relative;width:100%;height:100%;display:grid;place-items:center}.overlay-canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}.preview-media:fullscreen .video-stage{width:100vw;height:100vh}.preview-media{position:relative}.fullscreen-btn{position:absolute;right:12px;bottom:12px;width:38px;height:38px;border:1px solid rgba(255,122,24,.58);border-radius:8px;background:rgba(7,9,11,.84);color:var(--brand2);display:grid;place-items:center;cursor:pointer;opacity:0;transform:translateY(5px);transition:.18s ease;z-index:2;box-shadow:0 0 18px rgba(255,122,24,.18)}.preview-media:hover .fullscreen-btn,.fullscreen-btn:focus{opacity:1;transform:translateY(0)}.fullscreen-btn:hover{background:rgba(255,122,24,.18);color:#fff}.fullscreen-glyph{font-size:23px;line-height:1}.preview-media:fullscreen{background:#000;width:100vw;height:100vh;aspect-ratio:auto;border:0}.preview-media:fullscreen img{width:100vw;height:100vh;object-fit:contain}.preview-media:fullscreen .fullscreen-btn{opacity:1;transform:none}.preview-body{padding:9px 12px}.preview-row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.preview-row .device-name{flex:1;min-width:70px;max-width:150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.preview-row .status{margin-left:auto;flex:none}.preview-row .preview-meta{margin:0;white-space:nowrap;font-variant-numeric:tabular-nums}.preview-row .audio-level-text{white-space:nowrap}.preview-row .audio-toggle{width:26px;height:26px;flex:none}.device-name{font-weight:680;color:#fff}.status{font-size:12px;display:inline-flex;gap:6px;align-items:center;color:#88949b}.status-dot{width:7px;height:7px;border-radius:50%;background:var(--warn);box-shadow:0 0 8px rgba(242,184,75,.6)}.status-dot.ok{background:var(--ok);box-shadow:0 0 8px rgba(84,216,155,.65)}.status-dot.bad{background:var(--danger);box-shadow:0 0 8px rgba(255,95,86,.55)}.preview-meta{color:#77838a;font-size:12px;margin-top:8px}.empty{background:rgba(13,18,23,.8);border:1px dashed #37444b;border-radius:12px;padding:42px;text-align:center;color:var(--muted)}.panel-card{background:linear-gradient(145deg,#10171d,#0b0f13);border:1px solid var(--line);border-radius:12px;padding:18px;box-shadow:var(--shadow);margin-bottom:16px;position:relative;overflow:hidden}.device-list{display:grid;gap:10px}.device-item{display:grid;grid-template-columns:1fr auto;gap:15px;align-items:center;border:1px solid #2b363f;border-radius:10px;padding:14px 16px;background:#0d1318}.device-main{display:flex;align-items:center;gap:12px}.device-icon{width:38px;height:38px;border-radius:9px;background:var(--soft);border:1px solid rgba(255,122,24,.25);color:var(--brand);display:grid;place-items:center;font-weight:750;box-shadow:0 0 15px rgba(255,122,24,.1)}.device-title{font-weight:650;color:#fff}.device-sub{font-size:12px;color:#7d8a91;margin-top:3px}.device-actions{display:flex;gap:7px;flex-wrap:wrap;justify-content:flex-end}.inline-actions{display:flex;gap:8px;flex-wrap:wrap}.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(360px,1fr);gap:16px}.rule-editor{display:none}.rule-editor.open{display:block}.rule-list{display:grid;gap:10px}.rule-row{border:1px solid #2b363f;border-radius:10px;padding:13px 15px;background:#0d1318}.rule-row-head{display:flex;justify-content:space-between;gap:10px;color:#fff}.rule-summary{font-size:12px;color:#7d8a91;margin-top:7px}.canvas-box{position:relative;background:#050708;max-width:100%;border-radius:9px;overflow:hidden;border:1px solid #2b363f}.canvas-box img{width:100%;display:block}.canvas-box canvas{position:absolute;inset:0;width:100%;height:100%;cursor:crosshair}.check{font-size:12px;color:#9ba6aa;display:flex;gap:6px;align-items:center}.check input{accent-color:var(--brand)}.data-table{width:100%;border-collapse:collapse}.data-table th,.data-table td{text-align:left;padding:11px 10px;border-bottom:1px solid #29343c;font-size:13px;vertical-align:middle}.data-table th{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:#76848a;background:#10171d}.data-table tbody tr:hover{background:#131b21}.event-img{color:var(--brand2);text-decoration:none}.event-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:16px}
.event-card{display:flex;flex-direction:column;min-width:0;overflow:hidden;border:1px solid var(--line);border-radius:10px;background:#0d1319;transition:border-color .18s}.event-card.is-located{border-color:var(--brand);box-shadow:0 0 0 1px var(--brand) inset}
.event-card:hover,.event-card:focus-within{border-color:rgba(255,122,24,.6)}
.event-image-link{position:relative;display:block;width:100%;padding:0;border:0;border-radius:0;overflow:hidden;cursor:zoom-in;background:#050708;color:var(--muted);font:inherit;text-align:inherit}
.event-image-link:focus-visible{outline:2px solid var(--brand2);outline-offset:-3px}
.event-image-dialog{width:min(1280px,calc(100vw - 48px));max-width:none;max-height:calc(100dvh - 48px);margin:auto;padding:0;border:1px solid var(--line2);border-radius:12px;overflow:hidden;background:#0d1319;color:var(--ink);box-shadow:0 24px 80px rgba(0,0,0,.55)}
.event-image-dialog::backdrop{background:rgba(2,5,8,.84)}
.event-image-dialog[open]{display:flex;flex-direction:column}
body:has(.event-image-dialog[open]){overflow:hidden}
.event-image-header{display:flex;align-items:flex-start;justify-content:space-between;gap:20px;padding:16px 20px;border-bottom:1px solid var(--line)}
.event-image-header h2{margin:0;font-size:17px;font-weight:650;line-height:1.5;overflow-wrap:anywhere}
.event-image-header p{margin:5px 0 0;color:var(--muted);font-size:12px;line-height:1.6;overflow-wrap:anywhere}
.event-image-close{display:grid;place-items:center;flex-shrink:0;width:36px;height:36px;padding:0;border:1px solid var(--line);border-radius:7px;background:var(--panel2);color:var(--ink);font-size:23px;cursor:pointer;transition:background .18s,border-color .18s}
.event-image-close:hover{background:#222c35;border-color:var(--line2)}
.event-image-close:focus-visible{outline:2px solid var(--brand2);outline-offset:3px}
.event-image-stage{position:relative;display:grid;place-items:center;min-height:0;width:100%;aspect-ratio:16/9;max-height:min(72dvh,720px);background:#050708;overflow:hidden}
.event-image-full{position:absolute;inset:0;display:block;width:100%;height:100%;object-fit:contain}
.event-image-full[hidden]{display:none}
.event-image-status{grid-area:1/1;margin:0;padding:24px;color:var(--muted);font-size:13px;text-align:center}
.event-image-status[data-error="true"]{color:var(--danger)}
@media(max-width:600px){.event-image-dialog{width:calc(100vw - 20px);max-height:calc(100dvh - 24px)}.event-image-header{gap:12px;padding:12px}.event-image-header h2{font-size:15px}.event-image-stage{max-height:70dvh}}

.event-thumb-stage{position:relative;width:100%;aspect-ratio:16/9;background:#050708;overflow:hidden}
.event-thumb{position:absolute;inset:0;display:block;width:100%;height:100%;object-fit:contain;background:#050708;border:0}
.event-overlay,.event-image-overlay{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.event-image-unavailable{display:none}
.event-image-link.is-missing .event-thumb{visibility:hidden}
.event-image-link.is-missing .event-image-unavailable{position:absolute;inset:0;display:grid;place-items:center;padding:24px;background:#050708;color:var(--muted);font-size:12px}
.event-card-body{display:flex;flex-direction:column;gap:9px;padding:13px 14px 15px;min-width:0}
.event-card-time{color:var(--muted);font:12px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.event-card-title{display:flex;align-items:center;justify-content:space-between;gap:12px;color:var(--ink);font-size:14px;font-weight:650}.event-card-ai-status:empty{display:none}.event-card-ai-status{margin:0;color:var(--muted);font-size:11px;line-height:1.45}
.event-card-confidence{flex-shrink:0;color:var(--brand2);font:12px ui-monospace,SFMono-Regular,Menlo,monospace;font-variant-numeric:tabular-nums}
.event-card-meta{display:flex;flex-wrap:wrap;gap:6px 14px;color:var(--muted);font-size:12px;line-height:1.6;overflow-wrap:anywhere}
.event-card-meta strong{color:#c7d0d1;font-weight:500}
.event-card-rule{margin:0;color:var(--muted);font-size:12px;line-height:1.6;overflow-wrap:anywhere}
.event-empty,.event-grid-empty{grid-column:1/-1;padding:48px 24px;text-align:center;color:var(--muted);border:1px dashed var(--line2);border-radius:10px}
.event-grid-error{color:var(--danger);border-color:rgba(255,95,86,.38)}
@media(max-width:700px){.event-grid{grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr));gap:10px}}
.event-toolbar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px}.event-toolbar select{min-width:145px;border:1px solid #34414a;border-radius:7px;padding:9px 11px;background:#0d1318;color:#dce3e3}.json{background:#050708;color:#b9e6d4;border:1px solid #27343b;border-radius:9px;padding:16px;font:12px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace;min-height:240px;overflow:auto;white-space:pre-wrap}.notice{padding:12px 14px;border-radius:8px;background:rgba(255,122,24,.1);border:1px solid rgba(255,122,24,.28);color:#ffb36c;font-size:13px}.notice.warn{background:#2a1d0b;color:#f2b84b}.dialog{border:1px solid #3b4750;border-radius:12px;width:min(560px,calc(100% - 32px));padding:22px;background:#0d1318;color:var(--ink);box-shadow:0 25px 80px rgba(0,0,0,.7),0 0 35px rgba(255,122,24,.12)}.dialog::backdrop{background:rgba(1,5,7,.75)}.topbar{align-items:center;margin-bottom:22px}.top-right{display:flex;align-items:center;gap:10px}.topbar .tabs{position:static;margin:0;padding:3px;background:rgba(14,19,24,.86)}.topbar .tab{padding:9px 11px;font-size:12px}.top-actions{flex-shrink:0}.preview-grid.home-grid{margin-top:0}.preview-card.hero-preview{min-height:calc(100vh - 170px)}.preview-card.hero-preview .preview-media{height:calc(100vh - 245px);min-height:430px}.preview-grid.home-grid.multi-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.preview-grid.home-grid.multi-grid .preview-card.hero-preview{min-height:0}.preview-grid.home-grid.multi-grid .preview-card.hero-preview .preview-media{height:auto;min-height:0;aspect-ratio:16/9}.preview-empty{background:linear-gradient(145deg,#0c1217,#080b0e);border:1px dashed #35424a;border-radius:12px;min-height:0}.preview-empty .empty-slot{height:100%;min-height:240px;display:grid;place-items:center;color:#66747c;font:11px ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.12em}@media(max-width:1120px){.topbar{align-items:flex-start;gap:18px}.top-right{width:100%;flex-wrap:wrap}.topbar .tabs{order:2;width:100%;overflow:auto}.top-actions{order:1;margin-left:auto}}@media(max-width:900px){.metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.preview-grid,.split{grid-template-columns:1fr}.topbar{align-items:flex-start;gap:18px;flex-direction:column}}@media(max-width:540px){.shell{padding:18px 14px 40px}.metrics{grid-template-columns:1fr 1fr}.preview-grid{grid-template-columns:1fr}.device-item{grid-template-columns:1fr}.device-actions{justify-content:flex-start}}

.topbar{position:sticky;top:0;z-index:30;background:rgba(7,9,11,.92);backdrop-filter:blur(16px);padding-top:18px}.tabs{position:sticky;top:92px;z-index:29;background:rgba(7,9,11,.94);backdrop-filter:blur(16px)}
.home-head{display:flex;justify-content:space-between;align-items:end;margin:8px 0 22px}.home-title{font-size:25px;margin:0;color:#fff;letter-spacing:-.035em}.home-sub{margin:6px 0 0;color:var(--muted);font-size:13px}.preview-grid.home-grid{grid-template-columns:1fr}.preview-card.hero-preview{min-height:calc(100vh - 245px)}.preview-card.hero-preview .preview-media{height:calc(100vh - 320px);min-height:430px;aspect-ratio:auto}
.resource-dock{position:fixed;right:24px;bottom:24px;z-index:60;width:250px;background:rgba(13,18,23,.95);border:1px solid rgba(255,122,24,.5);border-radius:12px;box-shadow:0 18px 60px rgba(0,0,0,.55),0 0 25px rgba(255,122,24,.12);backdrop-filter:blur(14px);overflow:hidden}.resource-dock.collapsed{width:148px}.resource-head{display:flex;justify-content:space-between;align-items:center;padding:10px 12px;border-bottom:1px solid #27333b;color:var(--brand2);font:11px ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.08em}.resource-toggle{border:1px solid #48535a;color:#aeb7ba;background:#111820;border-radius:5px;padding:2px 7px;cursor:pointer}.resource-body{padding:12px}.resource-dock.collapsed .resource-body{display:none}.resource-item{margin:9px 0}.resource-row{display:flex;justify-content:space-between;color:#aab4b8;font-size:12px;margin-bottom:5px}.resource-value{color:#ff9b3d;font-weight:700}.resource-bar{height:5px;background:#202a31;border-radius:5px;overflow:hidden}.resource-fill{height:100%;background:linear-gradient(90deg,#e85e09,#ffb04f);box-shadow:0 0 10px rgba(255,122,24,.7);width:0%;transition:width .3s ease}@media(max-width:700px){.resource-dock{right:12px;bottom:12px}.preview-card.hero-preview .preview-media{height:calc(100vh - 300px);min-height:300px}.tabs{top:91px;overflow-x:auto}}
.topbar:after{left:0;bottom:-1px;width:220px;height:2px}.top-actions .btn{padding:9px 12px;min-height:34px;font-size:12px;line-height:1.2;border-radius:7px}.top-actions{gap:6px}.topbar .tabs{min-height:40px}
.device-add-btn{background:linear-gradient(135deg,#ff8b28,#e85e09)!important;border-color:#ff8a24!important;color:#090b0d!important}.device-add-btn:hover{background:linear-gradient(135deg,#ff9d46,#f06a10)!important;color:#090b0d!important}.device-actions .icon-btn{display:inline-flex;align-items:center;gap:6px}.icon{width:15px;height:15px;display:inline-block;position:relative}.icon-camera{border:1px solid currentColor;border-radius:3px}.icon-camera:before{content:"";position:absolute;left:3px;top:-4px;width:6px;height:4px;border:1px solid currentColor;border-bottom:0;border-radius:2px}.icon-camera:after{content:"";position:absolute;left:4px;top:4px;width:5px;height:5px;border:1px solid currentColor;border-radius:50%}.icon-reconnect{border:2px solid currentColor;border-left-color:transparent;border-radius:50%}.icon-reconnect:after{content:"";position:absolute;right:-3px;top:-2px;border:4px solid transparent;border-left-color:currentColor;transform:rotate(-35deg)}.icon-ai{border:1px solid currentColor;border-radius:3px}.icon-ai:before{content:"AI";font:700 7px/13px ui-monospace,monospace;position:absolute;inset:0;text-align:center}.icon-edit:before{content:"✎";font-size:15px;line-height:14px}.icon-trash:before{content:"×";font-size:20px;line-height:12px}.device-actions .btn{padding:8px 10px;font-size:12px}.device-actions{align-items:center}.device-sub{max-width:680px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.compact-dialog{width:min(760px,calc(100% - 32px));max-height:86vh;overflow:auto}.modal-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.ai-group{border:1px solid #2b363f;border-radius:9px;padding:10px;background:#0b1116}.ai-group legend{padding:0 6px;color:var(--brand2);font-size:12px;font-weight:700}.ai-options{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}.ai-options .check{padding:5px 6px;border-radius:5px;background:#111820}.onvif-results{display:grid;gap:9px;margin-top:12px}.onvif-device{border:1px solid #2b363f;border-radius:9px;background:#0b1116;padding:12px}.onvif-device-head{display:flex;justify-content:space-between;gap:10px;align-items:center}.onvif-device-click{display:flex;width:100%;justify-content:space-between;align-items:center;gap:20px;color:var(--ink);text-align:left;transition:.18s ease}.onvif-device-info{min-width:0}.onvif-device-name{display:block;color:var(--ink);font-size:15px;font-weight:650;line-height:1.5;overflow-wrap:anywhere}.onvif-device-detail{margin-top:4px;color:var(--muted);font-size:12px;line-height:1.6;font-variant-numeric:tabular-nums}.onvif-add-button{flex-shrink:0;min-width:64px;min-height:34px;padding:7px 13px;font-size:13px;line-height:18px;color:var(--brand2);white-space:nowrap}.onvif-add-button:disabled{opacity:.55;cursor:default;transform:none}.onvif-add-button:focus-visible{outline:2px solid var(--brand2);outline-offset:3px}.stream-row>div{min-width:0}.onvif-device-click:hover{border-color:var(--brand);background:#111820;transform:translateY(-1px)}.onvif-device-click .onvif-action{color:var(--brand2);font-weight:700}.onvif-device-click .onvif-ip{font:12px ui-monospace,SFMono-Regular,Menlo,monospace;color:#87949b;margin-top:4px}.stream-list{display:grid;gap:7px;margin-top:9px}.stream-row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px;align-items:center;border-top:1px solid #25313a;padding-top:8px}.stream-meta{font-size:12px;color:#aab4b8;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.stream-name{color:#fff;font-weight:650}.plus-btn{min-width:64px;height:32px;border-radius:7px;padding:0 12px;display:grid;place-items:center;font-size:15px;line-height:1;color:var(--brand2);font-weight:700}.edit-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 14px}.onvif-progress{margin:14px 0 8px}.onvif-progress-head{display:flex;justify-content:space-between;color:#aab4b8;font-size:12px;margin-bottom:6px}.onvif-progress-head b{color:var(--brand2);font-variant-numeric:tabular-nums}.onvif-progress-track{height:6px;border-radius:9px;overflow:hidden;background:#1d272e;border:1px solid #2b363f}.onvif-progress-track>div{width:0;height:100%;background:linear-gradient(90deg,#e85e09,#ffb04f);box-shadow:0 0 12px rgba(255,122,24,.55);transition:width .18s ease}.onvif-flow-dialog{width:min(540px,calc(100% - 32px));max-height:86vh;padding:0;overflow:auto}.onvif-flow-head{display:flex;align-items:flex-start;justify-content:space-between;gap:18px;padding:22px 22px 15px;border-bottom:1px solid #29353d}.onvif-flow-head h2{margin:0 0 5px}.onvif-flow-head .sub{margin:0}.onvif-flow-close{width:32px;height:32px;display:grid;place-items:center;border:1px solid #39464f;border-radius:7px;background:#111820;color:#aeb9bd;font-size:23px;line-height:1;cursor:pointer}.onvif-flow-close:hover{border-color:var(--brand);color:var(--brand2);background:var(--soft)}.onvif-flow-content{padding:18px 22px 22px}.onvif-flow-device{display:flex;align-items:center;gap:9px;margin-bottom:15px;padding:9px 11px;border:1px solid #29363e;border-radius:8px;background:#0a1014;color:#cbd2d1;font-size:12px}.onvif-flow-device strong{color:#fff;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.onvif-flow-steps{display:grid;gap:8px;margin:0;padding:0;list-style:none}.onvif-flow-step{display:grid;grid-template-columns:28px minmax(0,1fr) auto;align-items:center;gap:10px;min-height:49px;padding:8px 10px;border:1px solid #27343b;border-radius:8px;background:#0b1116;color:#7f8c92;transition:.18s ease}.onvif-flow-step-index{width:24px;height:24px;display:grid;place-items:center;border:1px solid #425058;border-radius:50%;font:700 12px ui-monospace,SFMono-Regular,Menlo,monospace}.onvif-flow-step-copy{min-width:0}.onvif-flow-step-copy strong{display:block;color:#aeb9bd;font-size:13px}.onvif-flow-step-copy small{display:block;margin-top:2px;color:#69777e;font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.onvif-flow-step-state{font-size:11px;white-space:nowrap}.onvif-flow-step.active{border-color:rgba(255,122,24,.62);background:rgba(255,122,24,.09);box-shadow:0 0 18px rgba(255,122,24,.08) inset}.onvif-flow-step.active .onvif-flow-step-index{border-color:var(--brand);color:var(--brand2);box-shadow:0 0 12px rgba(255,122,24,.3)}.onvif-flow-step.active .onvif-flow-step-copy strong,.onvif-flow-step.active .onvif-flow-step-state{color:var(--brand2)}.onvif-flow-step.done{border-color:rgba(84,216,155,.34)}.onvif-flow-step.done .onvif-flow-step-index{border-color:var(--ok);color:var(--ok)}.onvif-flow-step.done .onvif-flow-step-copy strong,.onvif-flow-step.done .onvif-flow-step-state{color:#8be8bd}.onvif-flow-step.error{border-color:rgba(255,95,86,.58);background:rgba(255,95,86,.08)}.onvif-flow-step.error .onvif-flow-step-index,.onvif-flow-step.error .onvif-flow-step-copy strong,.onvif-flow-step.error .onvif-flow-step-state{color:#ff8179;border-color:#ff5f56}.onvif-flow-progress{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-top:15px;color:#9ca8ad;font-size:12px}.onvif-flow-progress b{color:var(--brand2);font-variant-numeric:tabular-nums}.onvif-flow-progress-track{height:7px;margin-top:7px;border:1px solid #2b363f;border-radius:9px;background:#1b262d;overflow:hidden}.onvif-flow-progress-track>div{height:100%;width:0;background:linear-gradient(90deg,#e85e09,#ffb04f);box-shadow:0 0 14px rgba(255,122,24,.65);transition:width .2s ease}.onvif-flow-status{min-height:42px;margin:14px 0 0;padding:10px 11px;border:1px solid #29363e;border-radius:8px;background:#090e12;color:#aab4b8;font-size:12px;line-height:1.6}.onvif-flow-status.error{border-color:rgba(255,95,86,.5);background:rgba(255,95,86,.07);color:#ff9a93}.onvif-flow-status.success{border-color:rgba(84,216,155,.4);background:rgba(84,216,155,.07);color:#8be8bd}.onvif-flow-dialog .dialog-actions{padding-top:15px;margin-top:0}.dialog-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:15px}@media(max-width:900px){.modal-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:700px){.modal-grid,.edit-grid{grid-template-columns:1fr}.ai-options{grid-template-columns:repeat(2,minmax(0,1fr))}}/* Device ordering and compact, fully visible label selection. */
#deviceList .device-item{grid-template-columns:28px minmax(0,1fr) auto;gap:12px;transition:background .18s,border-color .18s}
#deviceList .device-main,#deviceList .device-main>div:last-child{min-width:0}
#deviceList .device-sub{max-width:100%}
.drag-handle{display:grid;place-items:center;width:28px;height:42px;padding:0;border:1px solid transparent;border-radius:6px;background:transparent;color:#65747d;cursor:grab;touch-action:none}
.drag-handle svg{width:16px;height:24px;pointer-events:none}
.drag-handle:hover{color:var(--brand2);border-color:#3a454d;background:#192128}
.drag-handle:active{cursor:grabbing}
.drag-handle:focus-visible{outline:2px solid var(--brand2);outline-offset:3px}
.drag-handle:disabled{opacity:.4;cursor:wait}
#deviceList .device-item.dragging{opacity:.55;border-color:var(--brand);background:var(--soft2)}
.device-order-status{margin:0 0 13px;color:var(--muted);font-size:12px;min-height:18px}
.device-order-status[data-error="true"]{color:var(--danger)}
.ai-label-dialog{--ai-row-height:28px;width:min(1300px,calc(100vw - 32px));max-width:none;max-height:calc(100dvh - 32px);padding:20px;overflow:auto}
.ai-label-dialog form{display:flex;flex-direction:column;gap:16px;margin:0}
.ai-label-header{display:flex;align-items:start;justify-content:space-between;gap:20px}
.ai-label-header h2{font-size:22px;margin:0 0 5px;letter-spacing:-.025em}
.ai-label-header .sub{margin:0;font-size:12px}
.ai-camera-name{max-width:32%;padding:6px 10px;border:1px solid var(--line);border-radius:6px;color:var(--muted);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ai-columns{display:grid;grid-template-columns:repeat(var(--ai-column-count,4),minmax(0,1fr));gap:12px;align-items:start}
.ai-column{display:flex;flex-direction:column;gap:10px;min-width:0}
.ai-label-dialog .ai-group{margin:0;padding:10px;border:1px solid #2b363f;border-radius:8px;background:#0b1116;min-width:0}
.ai-group-head{display:flex;align-items:center;gap:7px;margin-bottom:8px;min-height:20px}
.ai-group-head h3{margin:0;color:#dce3e3;font-size:13px;font-weight:650;line-height:20px;white-space:nowrap}
.ai-group-all{display:inline-flex;align-items:center;gap:4px;margin-left:auto;white-space:nowrap;color:#aab5ba;font-size:11px;cursor:pointer}
.ai-group-count{min-width:31px;text-align:right;color:#73828c;font:10px ui-monospace,SFMono-Regular,Menlo,monospace;white-space:nowrap}
.ai-label-dialog input[type="checkbox"]{width:14px;height:14px;flex-shrink:0;margin:0;accent-color:var(--brand);cursor:pointer}
.ai-label-dialog input:focus-visible{outline:2px solid var(--brand2);outline-offset:3px}
.ai-label-dialog .ai-options{display:grid;gap:4px}
.ai-option{display:flex;align-items:center;gap:5px;min-width:0;height:var(--ai-row-height);padding:0 4px;color:#aab5ba;font-size:13px;white-space:nowrap;border-radius:4px;cursor:pointer;transition:background .15s,color .15s}
.ai-option:hover{background:#1a242d;color:#f1f4f2}
.ai-option:has(input:checked){background:rgba(255,122,24,.08);color:#f1c7a7}
.ai-label-footer{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-top:14px;border-top:1px solid var(--line)}
.ai-global-controls{display:flex;align-items:center;gap:16px;min-width:0;flex-wrap:wrap}
.ai-select-all{display:flex;align-items:center;gap:7px;color:var(--ink);font-size:13px;cursor:pointer}
#aiSelectedCount{color:var(--muted);font-size:12px;font-variant-numeric:tabular-nums;white-space:nowrap}
.ai-label-message{color:var(--danger);font-size:12px}
.ai-label-save:disabled{opacity:.45;cursor:not-allowed;transform:none;box-shadow:none}
@media(max-height:760px){.ai-label-dialog{--ai-row-height:24px;padding:16px}.ai-label-dialog form{gap:12px}.ai-label-header h2{font-size:20px}.ai-label-dialog .ai-group{padding:8px}.ai-group-head{margin-bottom:6px}.ai-label-footer{padding-top:10px}}
@media(max-height:680px) and (min-width:900px){.ai-label-dialog{--ai-row-height:22px;padding:14px}.ai-label-dialog form{gap:10px}.ai-label-dialog .ai-options{gap:3px}.ai-label-footer{padding-top:8px}}
@media(max-width:1100px){#deviceList .device-actions{gap:5px}#deviceList .device-actions .btn{padding:8px}.ai-group-count{display:none}.ai-global-controls{gap:10px}}
@media(max-width:700px){#deviceList .device-item{grid-template-columns:24px minmax(0,1fr)}#deviceList .device-actions{grid-column:2;justify-content:flex-start}.ai-label-dialog{padding:12px}.ai-label-footer{align-items:flex-start;flex-wrap:wrap}.ai-label-header{gap:10px}.ai-camera-name{max-width:30%}}

.system-runtime{padding:0 18px;margin-bottom:20px}.system-runtime summary{display:flex;align-items:center;gap:12px;cursor:pointer;padding:14px 0;color:var(--ink);font-size:13px;font-weight:600;list-style:none}.system-runtime summary:before{content:'›';color:var(--brand2);font-size:22px;line-height:16px;transition:transform .18s}.system-runtime[open] summary:before{transform:rotate(90deg)}.system-runtime summary span{font-size:12px;color:var(--muted);font-weight:400}.system-runtime .json{margin:0 0 18px;max-height:360px;min-height:0}
.system-settings-layout{display:grid;grid-template-columns:220px minmax(0,1fr);gap:18px;align-items:start}.system-settings-nav{position:sticky;top:18px;display:grid;gap:7px;padding:8px;border:1px solid var(--line);border-radius:11px;background:#0b1116}.system-settings-nav-item{display:grid;gap:4px;width:100%;padding:12px 13px;border:1px solid transparent;border-radius:8px;background:transparent;color:var(--muted);text-align:left;cursor:pointer;transition:border-color .18s,background .18s,color .18s}.system-settings-nav-item strong{font-size:13px;color:inherit}.system-settings-nav-item span{font-size:11px;color:#6e7b83}.system-settings-nav-item:hover{border-color:rgba(255,122,24,.35);color:var(--brand2)}.system-settings-nav-item.active{border-color:rgba(255,122,24,.58);background:rgba(255,122,24,.11);color:var(--brand2);box-shadow:0 0 18px rgba(255,122,24,.08) inset}.system-settings-section{display:none;min-width:0}.system-settings-section.active{display:block}.system-settings-section>.panel-card,.system-settings-section>form{padding:22px;margin:0 0 16px;display:flex;flex-direction:column;min-width:0}.system-settings-section .settings-card-head{display:flex;gap:12px;align-items:start;margin-bottom:22px}.settings-card-head h3{font-size:18px;letter-spacing:-.02em;margin:0 0 5px}.settings-card-head .sub{margin:0;font-size:12px}.settings-fieldset{padding:0;margin:0;border:0;min-width:0}.settings-fieldset legend,.retention-field>label{font-size:12px;color:#aab3b8;margin-bottom:10px}.resolution-options{display:grid;grid-template-columns:1fr 1fr;gap:9px}.resolution-option{display:flex;align-items:center;gap:12px;cursor:pointer;padding:13px 14px;background:#0b1116;border:1px solid var(--line);border-radius:8px;transition:border-color .18s,background .18s}.resolution-option:has(input:checked){border-color:rgba(255,122,24,.65);background:var(--soft2)}.resolution-option input{margin:0;accent-color:var(--brand);width:15px;height:15px}.resolution-option strong{font-size:15px;font-weight:600;display:block;font-variant-numeric:tabular-nums}.resolution-option small{font-size:12px;color:var(--muted);display:block;margin-top:4px}.resolution-badge{display:none;margin-left:auto;font:11px ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted)}.setting-help{margin:10px 0 0;font-size:12px;line-height:1.65;color:var(--muted)}.system-settings-section .field{margin:0 0 15px}.system-settings-section .retention-field{margin:22px 0 18px}.account-password-fields{display:grid;grid-template-columns:1fr 1fr;gap:12px}.settings-actions{display:flex;align-items:center;justify-content:space-between;gap:14px;margin-top:auto;padding-top:20px}.settings-message{font-size:12px;line-height:1.6;color:var(--ok);margin:0;min-height:20px}.settings-message[data-error="true"]{color:var(--danger)}.settings-actions button{flex-shrink:0}.settings-actions button:disabled{opacity:.5;cursor:wait;transform:none}.system-settings-section input:focus-visible,.system-settings-section select:focus-visible{outline:2px solid var(--brand2);outline-offset:3px}
@media(max-width:1100px){.resolution-options{grid-template-columns:1fr}}
@media(max-width:1000px){.system-settings-layout{grid-template-columns:190px minmax(0,1fr);gap:14px}.system-settings-section>.panel-card,.system-settings-section>form{padding:18px}.account-password-fields{grid-template-columns:1fr;gap:0}}
@media(max-width:760px){.system-settings-layout{grid-template-columns:1fr}.system-settings-nav{position:static;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}.system-settings-nav-item{padding:10px}.settings-actions{flex-wrap:wrap}}

.camera-audio{display:flex;align-items:center;gap:6px;min-width:0}.audio-toggle{width:30px;height:28px;display:grid;place-items:center;background:transparent;border:1px solid #34414a;border-radius:5px;color:var(--muted);cursor:pointer}.audio-toggle svg{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}.audio-toggle:hover,.audio-toggle.audio-on{color:var(--brand2);border-color:var(--brand)}.audio-toggle:disabled{opacity:.4;cursor:not-allowed}.audio-playing-mark{display:none}.audio-on .audio-playing-mark{display:block}.audio-on .audio-muted-mark{display:none}.audio-meter{height:5px;width:40px;flex:none;background:#253039;border-radius:2px;overflow:hidden}.audio-meter-fill{display:block;height:100%;width:0;background:linear-gradient(90deg,#54d89b,#e9c65b);transition:width .15s linear}.audio-level-text{font-size:11px;color:var(--muted);font-variant-numeric:tabular-nums}.hardware-fallback-label{display:flex;gap:10px;align-items:start;margin:12px 0 0;color:var(--ink);font-size:13px;line-height:1.6}.hardware-fallback-label input{accent-color:var(--brand);margin-top:4px;flex-shrink:0}.onvif-ha-steps{margin:14px 0 0;padding-left:22px;color:var(--ink);font-size:13px;line-height:1.9}.onvif-ha-steps code{padding:2px 5px;border:1px solid var(--line2);border-radius:4px;color:var(--brand2);font:12px ui-monospace,monospace}.onvif-service-status{padding-top:12px}.onvif-service-status>div{display:flex;align-items:center;gap:8px}.onvif-service-status .inline-actions{margin-top:12px}.onvif-service-status>.onvif-stream-list{display:grid;gap:7px;margin:10px 0}.onvif-output-row{display:flex;align-items:center;justify-content:space-between;gap:12px;font-size:12px;line-height:1.5}.onvif-output-row strong{font-weight:500;min-width:0;overflow-wrap:anywhere}.onvif-output-row .status{flex-shrink:0}#onvifGatewayUrl{overflow-wrap:anywhere}#onvifRtspDetail{white-space:pre-wrap}

/* Rules: a full-width catalog and a focused camera-aware editor. */
.rules-catalog{padding:0;overflow:hidden}.rules-catalog-head{display:flex;justify-content:space-between;align-items:center;gap:14px;padding:14px 18px;border-bottom:1px solid var(--line)}.rules-catalog-count{color:var(--muted);font-size:12px}.rules-catalog-message{margin:0;color:var(--ok);font-size:12px;line-height:1.5}.rules-catalog-message[data-error="true"]{color:var(--danger)}.rules-table-wrap{overflow-x:auto}.rules-table{width:100%;border-collapse:collapse;table-layout:fixed}.rules-table th{text-align:left;padding:12px 18px;color:var(--muted);font-size:11px;font-weight:500;border-bottom:1px solid var(--line);background:#0b1116}.rules-table td{padding:16px 18px;border-bottom:1px solid #253039;vertical-align:middle;color:#b7c1c4;font-size:13px}.rules-table tbody tr:last-child td{border-bottom:0}.rules-table tbody tr:hover{background:rgba(255,122,24,.025)}.rules-table th:nth-child(1){width:23%}.rules-table th:nth-child(2){width:15%}.rules-table th:nth-child(3){width:25%}.rules-table th:nth-child(4){width:11%}.rules-table th:nth-child(5){width:9%}.rules-table th:nth-child(6){width:17%}.rules-row-title{display:block;color:var(--ink);font-weight:650;overflow-wrap:anywhere}.rules-row-sub{display:block;margin-top:5px;color:var(--muted);font-size:11px;line-height:1.5;overflow-wrap:anywhere}.rules-row-number{color:var(--brand2);font-size:15px;font-variant-numeric:tabular-nums}.rules-row-actions{display:flex;gap:6px;justify-content:flex-end;flex-wrap:wrap}.rules-row-actions .btn{padding:7px 10px;font-size:12px}.rules-delete-question{display:block;width:100%;font-size:11px;color:var(--warn);text-align:right}.rules-table .rules-empty{padding:48px 24px;text-align:center;color:var(--muted);font-size:13px}.rules-table .rules-empty strong{display:block;font-size:16px;color:#c1cbce;font-weight:500;margin-bottom:8px}.rule-config-dialog{width:min(1040px,calc(100% - 40px));max-height:calc(100dvh - 40px);padding:0;overflow:auto}.rule-config-dialog[open]{display:flex;flex-direction:column}.rule-config-form{min-height:0;display:flex;flex-direction:column}.rule-dialog-head{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;padding:20px 22px 16px;border-bottom:1px solid var(--line)}.rule-dialog-head h2{margin:0 0 5px;font-size:21px}.rule-dialog-head p{margin:0;color:var(--muted);font-size:12px;line-height:1.5}.rule-dialog-close{width:30px;height:30px;flex-shrink:0;display:grid;place-items:center;background:#111820;border:1px solid var(--line2);border-radius:6px;font-size:23px;line-height:1;color:#bac3c6;cursor:pointer}.rule-dialog-close:hover{color:var(--brand2);border-color:var(--brand)}.rule-dialog-body{display:grid;grid-template-columns:minmax(0,.95fr) minmax(0,1.12fr);gap:22px;padding:18px 22px;min-height:0;overflow:auto}.rule-form-column,.rule-preview-column{min-width:0}.rule-config-dialog .field{margin:0 0 13px}.rule-config-dialog .field label{margin-bottom:6px;font-size:12px}.rule-config-dialog .field input,.rule-config-dialog .field select{padding:9px 10px;font-size:13px}.rule-config-dialog input:disabled,.rule-config-dialog select:disabled{opacity:.6}.rule-camera-model{margin:6px 0 0;font-size:11px;color:var(--muted);line-height:1.4}.rule-form-pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}.rule-target-field{border:0;margin:0 0 13px;padding:0;min-width:0}.rule-target-field legend{font-size:12px;color:#aab3b8;margin-bottom:7px}.rule-target-options{display:flex;flex-wrap:wrap;gap:6px;max-height:112px;overflow:auto;padding:2px}.rule-target-option{display:flex;gap:6px;align-items:center;padding:7px 9px;border:1px solid var(--line2);border-radius:6px;background:#0b1116;font-size:12px;color:#aab5ba;cursor:pointer}.rule-target-option:has(input:checked){color:var(--brand2);background:var(--soft2);border-color:rgba(255,122,24,.65)}.rule-target-option input{accent-color:var(--brand);margin:0}.rule-target-option small{font-size:10px;color:var(--muted)}.rule-target-option:focus-within{outline:2px solid var(--brand2);outline-offset:1px}.rule-threshold-head{display:flex;align-items:center;justify-content:space-between;gap:10px}.rule-threshold-head label{margin:0!important}.rule-default-reset{padding:0;border:0;background:transparent;font-size:11px;color:var(--brand2);cursor:pointer;text-align:right}.rule-default-reset:hover{text-decoration:underline}.rule-default-reset:disabled{opacity:.4;cursor:default}.rule-threshold-controls{display:flex;align-items:center;gap:10px;margin-top:7px}.rule-threshold-controls input{max-width:120px;font-variant-numeric:tabular-nums}.rule-threshold-default{font-size:11px;color:var(--muted);line-height:1.5}.rule-input-help{margin:6px 0 0;font-size:11px;line-height:1.5;color:var(--muted)}.rule-enable-check{display:flex;align-items:center;gap:8px;margin:2px 0 0;font-size:12px;color:#b5c0c3}.rule-enable-check input{accent-color:var(--brand)}.rule-preview-heading{display:flex;justify-content:space-between;gap:14px;align-items:center;margin-bottom:10px}.rule-preview-heading strong{color:#dce2e2;font-size:13px;font-weight:600}.rule-preview-heading button{font-size:11px;padding:5px 8px}.rule-preview-stage{position:relative;aspect-ratio:16/9;background:#05090c;border:1px solid var(--line2);border-radius:8px;overflow:hidden;display:grid;place-items:center}.rule-preview-stage img{display:block;width:100%;height:100%;object-fit:contain}.rule-preview-stage canvas{position:absolute;cursor:crosshair;touch-action:none}.rule-preview-stage[data-mode="target_detected"] canvas{pointer-events:none;cursor:default}.rule-snapshot-status{position:absolute;inset:0;display:grid;place-items:center;padding:24px;text-align:center;color:var(--muted);font-size:12px;line-height:1.6;background:#080d12}.rule-snapshot-status[data-error="true"]{color:#f5af79}.rule-zone-toolbar{display:flex;align-items:center;gap:7px;margin-top:10px}.rule-zone-toolbar .field{margin:0;flex:1}.rule-zone-toolbar select{padding:7px 9px!important;font-size:12px!important}.rule-zone-toolbar .btn{padding:7px 10px;font-size:12px}.rule-zone-help{margin:10px 0 0;color:var(--muted);font-size:12px;line-height:1.65}.rule-zone-help strong{color:var(--brand2);font-weight:500}.rule-editor-detail{display:flex;gap:14px;margin:15px 0 0;padding-top:13px;border-top:1px solid var(--line);color:var(--muted);font-size:11px;line-height:1.6}.rule-editor-detail span{min-width:0;overflow-wrap:anywhere}.rule-dialog-footer{display:flex;justify-content:space-between;align-items:center;gap:18px;padding:14px 22px;border-top:1px solid var(--line);background:#0b1116}.rule-editor-message{margin:0;color:var(--muted);font-size:12px;line-height:1.6;min-width:0}.rule-editor-message[data-error="true"]{color:var(--danger)}.rule-dialog-footer .inline-actions{flex-shrink:0}.rule-config-dialog button:disabled{opacity:.5;cursor:wait;transform:none}.rule-config-dialog button:focus-visible,.rule-config-dialog select:focus-visible{outline:2px solid var(--brand2);outline-offset:3px}.rule-dialog-footer .btn{font-size:12px;padding:9px 13px}.rules-table .status{white-space:nowrap}
@media(max-width:1100px){.rules-table th,.rules-table td{padding-left:13px;padding-right:13px}.rules-table th:nth-child(1){width:21%}.rules-table th:nth-child(3){width:23%}.rules-table th:nth-child(6){width:21%}}
@media(max-width:760px){.rules-table{min-width:780px}.rule-config-dialog{width:calc(100% - 24px);max-height:calc(100dvh - 24px)}.rule-dialog-body{grid-template-columns:1fr;gap:18px;padding:16px}.rule-dialog-head{padding:16px}.rule-dialog-footer{padding:12px 16px;align-items:flex-start;flex-wrap:wrap}.rule-dialog-footer .inline-actions{margin-left:auto}.rule-target-options{max-height:140px}.rule-preview-stage{max-height:270px}.rule-editor-detail{margin-top:12px}.rules-catalog-head{align-items:flex-start}.rules-catalog-message{max-width:65%}}

.event-timestamp{min-width:230px;white-space:nowrap;font-variant-numeric:tabular-nums}.event-timezone-help{margin:0 0 12px;color:var(--muted);font-size:12px;line-height:1.6}.system-settings-grid .timezone-field{margin:0 0 18px}.storage-card{margin-top:18px;padding:14px;background:#0b1116;border:1px solid var(--line);border-radius:8px}.storage-card-head{display:flex;justify-content:space-between;align-items:center;gap:10px}.storage-card-head strong{font-size:13px}.storage-card-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:12px}.storage-card-stat{min-width:0}.storage-card-stat strong{display:block;color:var(--ink);font-size:14px;font-variant-numeric:tabular-nums}.storage-card-stat span{display:block;color:var(--muted);font-size:11px;margin-top:3px}.storage-card-actions{display:flex;align-items:center;gap:10px;margin-top:12px}.storage-card-message{margin:0;color:var(--muted);font-size:11px;line-height:1.5}.storage-card-message[data-error="true"]{color:var(--danger)}@media(max-width:1000px){.storage-card-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
/* Event browser: bounded pages, explicit date filters, and a separate time rail. */
.event-filters{padding:16px 18px;overflow:visible}.event-filter-dates{display:flex;align-items:flex-end;gap:10px;flex-wrap:wrap;margin-bottom:13px}.event-filter-field{display:flex;flex-direction:column;gap:6px;color:var(--muted);font-size:11px}.event-filter-field input{min-width:140px;max-width:100%;padding:9px 10px;border:1px solid var(--line2);border-radius:7px;background:#0b1116;color:var(--ink);font-variant-numeric:tabular-nums;color-scheme:dark}.event-filter-field input[type="date"]{min-width:165px}.event-filter-field input:focus-visible,.event-timeline-track:focus-visible,.event-filters select:focus-visible{outline:2px solid var(--brand2);outline-offset:3px}.event-filter-field input:disabled{opacity:.45}.event-date-actions{display:flex;gap:6px;margin-right:auto}.event-filter-dates .btn,.event-toolbar .btn{font-size:12px;padding:9px 11px}.event-range-separator{padding-bottom:9px;color:var(--muted)}.event-full-day{align-self:flex-end}.event-filters .event-toolbar{margin-bottom:10px}.event-filters .event-toolbar select{font-size:12px;min-width:150px;max-width:100%}.event-filters .event-toolbar select:first-child{min-width:180px}.event-filters .event-timezone-help{margin:0 0 6px;font-size:11px}.event-storage-summary{margin:0;color:var(--muted);font-size:11px;line-height:1.7;font-variant-numeric:tabular-nums}.event-filter-message{margin:7px 0 0;color:var(--muted);font-size:12px;line-height:1.6}.event-filter-message:empty{display:none}.event-filter-message[data-error="true"]{color:var(--danger)}.event-browser-layout{display:grid;grid-template-columns:minmax(0,1fr) 210px;gap:20px;align-items:start}.event-results{min-width:0}.event-results-heading{display:flex;gap:14px;justify-content:space-between;align-items:center;margin-bottom:14px;scroll-margin-top:145px;outline:none}.event-results-heading strong{font-weight:600;font-size:15px;font-variant-numeric:tabular-nums}.event-results-heading p{margin:5px 0 0;color:var(--muted);font-size:11px;line-height:1.5}.event-results-heading .btn{font-size:11px;padding:6px 8px}.event-results .event-grid{grid-template-columns:repeat(auto-fill,minmax(235px,1fr));gap:13px}.event-results .event-card-time{font-size:11px;white-space:normal}.event-results .event-card-body{gap:6px}.event-results .event-card-title{margin-top:3px}.event-results .event-card-meta{margin-top:3px}.event-pagination{display:flex;align-items:center;justify-content:space-between;gap:14px;margin-top:20px;padding:14px 0;border-top:1px solid var(--line);color:var(--muted);font-size:12px;font-variant-numeric:tabular-nums}.event-pagination .btn{padding:8px 12px;font-size:12px}.event-pagination .btn:disabled{opacity:.35;cursor:default;transform:none}.event-results[aria-busy="true"] .event-grid{opacity:.45;pointer-events:none}.event-results[aria-busy="true"] .event-pagination{pointer-events:none}.event-card-skeleton{aspect-ratio:4/3;border:1px solid var(--line);border-radius:10px;background:linear-gradient(110deg,#0d141a 20%,#182129 45%,#0d141a 70%);background-size:250% 100%;animation:event-loading 1.6s linear infinite}.event-timeline{position:sticky;top:125px;min-width:0;border:1px solid var(--line);border-radius:10px;padding:14px 12px;background:#0b1116}.event-timeline-heading{display:flex;align-items:center;justify-content:space-between;gap:8px}.event-timeline h3{font-size:13px;font-weight:650;margin:0}.event-timeline-reset{padding:3px 0;background:none;border:0;color:var(--brand2);font-size:11px;cursor:pointer}.event-timeline-reset:focus-visible{outline:2px solid var(--brand2);outline-offset:3px}.event-timeline-date{margin:8px 0 3px;color:var(--ink);font-size:12px;font-variant-numeric:tabular-nums}.event-timeline-count{margin:0;color:var(--muted);font-size:11px;line-height:1.5}.event-timeline-hover{display:block;min-height:46px;padding:9px 0 7px;color:var(--brand2);font:11px/1.45 ui-monospace,SFMono-Regular,Menlo,monospace;white-space:pre-line}.event-timeline-track{position:relative;height:clamp(260px,49vh,570px);margin:9px 0 12px;cursor:crosshair;touch-action:none;user-select:none;border-radius:5px}.event-timeline-track:before{content:"";position:absolute;top:0;bottom:0;left:53px;width:1px;background:var(--line2)}.event-timeline-track[aria-disabled="true"]{opacity:.5;cursor:default;touch-action:auto}.event-timeline-labels>span{position:absolute;left:0;color:var(--muted);font:10px ui-monospace,SFMono-Regular,Menlo,monospace;transform:translateY(-50%);pointer-events:none}.event-timeline-bars{position:absolute;inset:0 4px 0 59px;pointer-events:none}.event-timeline-bars>span{position:absolute;left:0;min-height:1px;border-radius:1px;background:var(--brand);opacity:.7}.event-timeline-bars>span[data-count="0"]{width:2px!important;background:var(--line);opacity:.55}.event-timeline-selection{position:absolute;left:48px;right:0;min-height:3px;background:rgba(255,122,24,.2);border-top:1px solid var(--brand2);border-bottom:1px solid var(--brand2);pointer-events:none}.event-timeline-cursor{position:absolute;left:48px;right:0;height:1px;background:var(--ink);pointer-events:none;box-shadow:0 0 6px rgba(255,255,255,.3)}.event-timeline-hint{margin:0;color:var(--muted);font-size:10px;line-height:1.65}.event-timeline-message{margin:7px 0 0;color:var(--muted);font-size:11px;line-height:1.6}.event-timeline-message[data-error="true"]{color:var(--danger)}@keyframes event-loading{to{background-position:-150% 0}}@media(prefers-reduced-motion:reduce){.event-card-skeleton{animation:none}.event-card{transition:none}}@media(max-width:1000px){.event-browser-layout{grid-template-columns:minmax(0,1fr) 175px;gap:14px}.event-timeline{padding:12px 9px}.event-results .event-grid{grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}}@media(max-width:720px){.event-browser-layout{grid-template-columns:1fr}.event-timeline{position:static;grid-row:1;padding:12px 14px}.event-timeline-track{height:170px;min-height:0;margin-left:0}.event-timeline-hover{min-height:0;padding:5px 0}.event-timeline-hint{font-size:11px}.event-filter-dates{gap:8px}.event-date-actions{margin-right:0}.event-filter-field{flex:1;min-width:120px}.event-filter-field input{width:100%;min-width:0}.event-filter-field input[type="date"]{min-width:135px}.event-filter-dates .event-full-day{margin-left:auto}.event-filters{padding:13px}.event-filters .event-toolbar select,.event-filters .event-toolbar select:first-child{flex:1;min-width:125px}.event-results .event-grid{grid-template-columns:repeat(auto-fill,minmax(215px,1fr))}.event-pagination{flex-wrap:wrap}.event-pagination .inline-actions{margin-left:auto}}@media(max-width:480px){.event-results .event-grid{grid-template-columns:1fr}.event-results-heading{align-items:flex-start}.event-filter-dates .event-range-separator{display:none}}
</style>
<section id="login" class="login"><div class="brandmark"><span class="branddot"></span>EDGE AI VISION</div><h1>Edge AI Vision</h1><p class="sub">运行在 RDK X5 上的局域网边缘视觉控制台</p><form onsubmit="login(event)"><div class="field"><label>用户名</label><input id="u" autocomplete="username"></div><div class="field"><label>密码</label><input id="p" type="password" autocomplete="current-password"></div><button class="btn primary" style="width:100%">进入控制台</button><p id="loginerr" class="err"></p></form></section>
<main id="app" class="shell hidden"><header class="topbar"><div class="top-left"><div class="brandmark"><span class="branddot"></span></div><div><h1 class="top-title">Edge AI Vision</h1><p class="top-meta">RDK X5 · 硬件解码 · BPU 推理 · 局域网部署</p></div></div><div class="top-right"><nav class="tabs"><button class="tab active" data-tab="preview">预览</button><button class="tab" data-tab="events">事件</button><button class="tab" data-tab="rules">规则</button><button class="tab" data-tab="devices">设备</button><button class="tab" data-tab="linkage">联动</button><button class="tab" data-tab="system">系统</button></nav><div class="top-actions"><button class="btn" onclick="refreshAll()">刷新</button><button class="btn" onclick="logout()">退出</button></div></div></header>
<section id="preview" class="panel active"><div id="previewGrid" class="preview-grid home-grid"></div></section>
<section id="devices" class="panel"><div class="section-head"><div><h2 class="section-title">设备管理</h2><p class="section-desc">添加、连接和管理局域网内的视频设备</p></div><div class="inline-actions"><button class="btn primary device-add-btn" onclick="openRtsp()">添加 RTSP 摄像机</button><button class="btn primary device-add-btn" onclick="openOnvif()">添加 ONVIF 摄像机</button></div></div><div class="panel-card"><p id="deviceOrderStatus" class="device-order-status" role="status" aria-live="polite">按住左侧拖动条调整顺序，画面预览将同步更新</p><div id="deviceList" class="device-list" role="list"></div></div></section>
<section id="rules" class="panel"><div class="section-head"><div><h2 class="section-title">规则配置</h2><p class="section-desc">管理所有摄像机的触发规则，新建条目显示在最上方</p></div><button id="newRuleButton" type="button" class="btn primary" onclick="newRule()">＋ 新增条目</button></div><div class="panel-card rules-catalog"><div class="rules-catalog-head"><span id="rulesCount" class="rules-catalog-count">正在读取规则…</span><p id="rulesPageMessage" class="rules-catalog-message" role="status" aria-live="polite"></p></div><div class="rules-table-wrap"><table class="rules-table"><thead><tr><th scope="col">规则名称</th><th scope="col">摄像机</th><th scope="col">触发事件 / 目标</th><th scope="col">置信度阈值</th><th scope="col">状态</th><th scope="col" style="text-align:right">操作</th></tr></thead><tbody id="rulesList"><tr><td colspan="6" class="rules-empty">正在读取规则…</td></tr></tbody></table></div></div></section>
<section id="events" class="panel">
  <div class="section-head"><div><h2 class="section-title">事件记录</h2><p class="section-desc">按日期浏览完整记录，沿时间轴定位事件</p></div><div class="inline-actions"><a id="eventExportCsv" class="btn" href="/api/events/export?format=csv" download="aix5-events.csv" title="导出当前筛选的全部事件为 CSV">导出</a></div></div>
  <form id="eventFilters" class="panel-card event-filters" onsubmit="event.preventDefault();loadEvents()">
    <div class="event-filter-dates"><label class="event-filter-field" for="eventDate"><span>事件日期</span><input id="eventDate" type="date" required onchange="eventFiltersChanged('date')"></label><div class="event-date-actions"><button type="button" class="btn" onclick="showTodayEvents()">今天</button><button type="button" class="btn ghost" onclick="showAllEventDates()">全部日期</button></div><label class="event-filter-field" for="eventStartTime"><span>开始时间</span><input id="eventStartTime" type="time" step="1" onchange="eventFiltersChanged('time')"></label><span class="event-range-separator" aria-hidden="true">—</span><label class="event-filter-field" for="eventEndTime"><span>结束时间</span><input id="eventEndTime" type="time" step="1" onchange="eventFiltersChanged('time')"></label><button type="button" class="btn ghost event-full-day" onclick="showFullDayEvents()">查看全天</button></div>
    <div class="event-toolbar"><select id="eventCam" aria-label="筛选设备" onchange="eventFiltersChanged('category')"><option value="">全部设备</option></select><select id="eventType" aria-label="筛选事件类型" onchange="eventFiltersChanged('category')"><option value="">全部事件</option><option value="target_detected">目标检测</option><option value="target_entered_zone">进入区域</option><option value="target_absent">目标缺失</option></select><select id="eventTarget" aria-label="筛选目标" onchange="eventFiltersChanged('category')"><option value="">全部目标</option><option value="body">人体</option><option value="head">人头</option><option value="face">人脸</option><option value="hand">人手</option></select><button id="eventApply" type="submit" class="btn primary">应用筛选</button></div>
    <p id="eventTimezoneHelp" class="event-timezone-help"></p><p id="eventStorageSummary" class="event-storage-summary">正在读取已保存的事件数量…</p><p id="eventFilterMessage" class="event-filter-message" role="status" aria-live="polite"></p>
  </form>
  <div class="event-browser-layout">
    <div class="event-results"><div id="eventResultsHeading" class="event-results-heading" tabindex="-1"><div><strong id="eventResultsCount">正在读取事件…</strong><p id="eventResultsRange">每页 60 条，按时间倒序显示</p></div><button id="eventClearRange" class="btn ghost hidden" type="button" onclick="showFullDayEvents()">清除时段</button></div><div id="eventRows" class="event-grid" aria-live="polite"><div class="event-empty">正在读取事件…</div></div><nav class="event-pagination" aria-label="事件分页"><span id="eventPageInfo">第 1 页</span><div class="inline-actions"><button id="eventPreviousPage" type="button" class="btn" onclick="changeEventPage(-1)" disabled>上一页</button><button id="eventNextPage" type="button" class="btn" onclick="changeEventPage(1)" disabled>下一页</button></div></nav></div>
    <aside class="event-timeline" aria-labelledby="eventTimelineTitle"><div class="event-timeline-heading"><h3 id="eventTimelineTitle">当天时间轴</h3><button type="button" class="event-timeline-reset" onclick="showFullDayEvents()">全天</button></div><p id="eventTimelineDate" class="event-timeline-date">正在读取…</p><p id="eventTimelineCount" class="event-timeline-count"></p><output id="eventTimelineHover" class="event-timeline-hover" aria-live="polite">移动鼠标查看时段</output><div id="eventTimelineTrack" class="event-timeline-track" role="slider" tabindex="0" aria-label="定位事件时段" aria-valuemin="0" aria-valuemax="1" aria-valuenow="0" aria-valuetext="正在读取时间轴" aria-disabled="true" aria-describedby="eventTimelineHint"><div id="eventTimelineLabels" class="event-timeline-labels" aria-hidden="true"></div><div id="eventTimelineSelection" class="event-timeline-selection hidden" aria-hidden="true"></div><div id="eventTimelineBars" class="event-timeline-bars" aria-hidden="true"></div><div id="eventTimelineCursor" class="event-timeline-cursor hidden" aria-hidden="true"></div></div><p id="eventTimelineHint" class="event-timeline-hint">点击或拖动定位时段，方向键移动，回车确认。</p><p id="eventTimelineMessage" class="event-timeline-message" role="status"></p></aside>
  </div>
</section>
<section id="linkage" class="panel"><div class="section-head"><div><h2 class="section-title">ONVIF 联动</h2><p class="section-desc">通过 ONVIF 将各路视频和规则事件接入 Home Assistant</p></div></div><div class="panel-card"><div class="notice">在 Home Assistant 中添加 <b>Edge-AI-IPC</b>，即可读取各路 H.264 视频、AAC 音频和规则事件，无需额外消息代理。</div><div class="split" style="margin-top:16px"><div class="panel-card" style="margin:0"><h3>在 Home Assistant 中添加</h3><ol class="onvif-ha-steps"><li>打开“设置 → 设备与服务 → 添加集成”，选择 <b>ONVIF</b>。</li><li>填写主机 <code id="onvifGatewayHost">—</code>，端口 <code id="onvifGatewayPort">—</code>。</li><li>使用本系统“系统设置”中的用户名和密码完成连接。</li><li>启用需要的视频通道；每条规则对应一个事件传感器。</li><li>在 Home Assistant 中启用配套的 <b>Edge AI ONVIF Rule Sync</b>，关联该设备，即可自动同步规则名称及删除。安装步骤见项目 README。</li></ol><p class="setting-help">ONVIF 服务：<code id="onvifGatewayUrl">—</code></p><p class="setting-help">视频自动使用 AIX5 的 RTSP 端口 <b id="onvifRtspPort">—</b>，添加 ONVIF 时填写上面的 HTTP 端口。</p><p class="setting-help">网页声音使用 Opus，Home Assistant 使用 AAC；无音频输入的通道仅输出视频。</p></div><div class="panel-card" style="margin:0"><div class="settings-card-head"><div><h3>服务状态</h3><p class="sub">设备与事件服务、各路视频输出</p></div></div><div class="onvif-service-status" aria-live="polite"><div><span id="onvifServiceDot" class="status-dot"></span><b id="onvifServiceState">正在读取 ONVIF 状态…</b></div><p id="onvifStatusDetail" class="setting-help">正在读取订阅状态…</p><div><span id="onvifRtspDot" class="status-dot"></span><b id="onvifRtspState">正在读取视频输出状态…</b></div><p id="onvifRtspDetail" class="setting-help"></p><div id="onvifStreamState" class="onvif-stream-list"></div><div class="inline-actions"><button class="btn" type="button" onclick="loadOnvifStatus()">刷新状态</button><a class="btn" href="/api/system/status" target="_blank">查看状态 API</a></div></div></div></div></div><div class="panel-card"><h3>规则传感器</h3><div id="onvifEventState" class="device-list"><div class="empty">正在读取 ONVIF 事件状态…</div></div><p class="setting-help">每条规则对应一个传感器，名称与规则一致。新增、改名和删除自动同步；停用保留传感器并清除告警，只有正式规则触发才置为 true。</p></div></section>
<section id="system" class="panel">
  <div class="section-head"><div><h2 class="section-title">系统设置</h2><p class="section-desc">查看运行状态，设置预览、事件保留、时区和登录账号</p></div></div>
  <div class="system-settings-layout">
    <nav class="system-settings-nav" aria-label="系统设置分类">
      <button type="button" class="system-settings-nav-item active" data-system-section="systemSettingsInfo"><strong>系统信息</strong><span>运行状态与网络</span></button>
      <button type="button" class="system-settings-nav-item" data-system-section="systemSettingsGeneral"><strong>通用设置</strong><span>预览、存储与时间</span></button>
      <button type="button" class="system-settings-nav-item" data-system-section="systemSettingsLargeModel"><strong>大模型设置</strong><span>事件描述与识别频率</span></button>
      <button type="button" class="system-settings-nav-item" data-system-section="systemSettingsAccount"><strong>账号设置</strong><span>登录账号与密码</span></button>
      <button type="button" class="system-settings-nav-item" data-system-section="systemSettingsRemote"><strong>远程访问</strong><span>DDNS 与 DNS 记录</span></button>
    </nav>
    <div class="system-settings-content">
      <section id="systemSettingsInfo" class="system-settings-section active">  <div class="metrics" id="systemMetrics"></div>
  <details class="panel-card system-runtime"><summary>运行详情<span>服务与摄像头状态</span></summary><pre id="systemText" class="json"></pre></details>
    <section class="panel-card network-status-card" aria-labelledby="networkStatusTitle"><div class="settings-card-head"><div><h3 id="networkStatusTitle">当前网络地址</h3><p class="sub">显示当前设备网卡上的 IPv4 和 IPv6 地址，地址变化后刷新即可查看。</p></div><button id="refreshNetworkButton" type="button" class="btn" onclick="loadNetworkStatus()">刷新地址</button></div><div id="networkAddresses" class="network-addresses"><div class="network-empty">正在读取网络地址…</div></div></section></section>
      <section id="systemSettingsGeneral" class="system-settings-section">    <form id="systemPreferencesForm" class="panel-card system-preferences" onsubmit="saveSystemPreferences(event)">
      <div class="settings-card-head"><div><h3>预览、存储与时间</h3><p class="sub">设置会保存在当前设备，重启后仍然有效</p></div></div>
      <fieldset class="settings-fieldset"><legend>画面预览分辨率</legend><div class="resolution-options">
        <label class="resolution-option"><input type="radio" name="previewResolution" value="1920x1080"><span><strong>1920 × 1080</strong><small>高清 · 更多画面细节</small></span><span class="resolution-badge">1080p</span></label>
        <label class="resolution-option"><input type="radio" name="previewResolution" value="960x540"><span><strong>960 × 540</strong><small>标准 · 较低资源占用</small></span><span class="resolution-badge">540p</span></label>
      </div><p class="setting-help">应用于网页预览与 Home Assistant 视频；清晰度受输入限制，网页全屏使用源尺寸。</p></fieldset>
      <label class="hardware-fallback-label"><input id="allowSoftwareFallback" type="checkbox"><span>硬件编解码不支持时回退到软件处理</span></label><p class="setting-help">默认关闭。关闭时视频仅使用硬件编解码，不支持则报错。开启后可能增加 CPU 占用；音频统一解码以兼容浏览器。</p><div class="field retention-field"><label for="retentionDays">本地事件与图片保留时间</label><select id="retentionDays"><option value="3">3 天</option><option value="7">7 天</option><option value="30">30 天</option></select><p id="retentionHelp" class="setting-help"></p></div>
      <div class="field timezone-field"><label for="systemTimezone">系统时区</label><select id="systemTimezone" aria-describedby="systemTimezoneHelp"></select><p id="systemTimezoneHelp" class="setting-help">默认东八区。事件记录按所选时区显示，保存后立即更新。</p></div><section class="storage-card" aria-labelledby="storageCardTitle"><div class="storage-card-head"><strong id="storageCardTitle">文件占用</strong><button id="cleanupStorageButton" type="button" class="btn" onclick="cleanupStorage()">清理垃圾文件</button></div><div id="storageStats" class="storage-card-grid"><div class="storage-card-stat"><strong>读取中…</strong><span>事件截图</span></div></div><div class="storage-card-actions"><p id="storageMessage" class="storage-card-message" role="status" aria-live="polite">仅统计应用数据目录，不会清理当前事件、账号或数据库。</p></div></section>
      <div class="settings-actions"><p id="systemSettingsMsg" class="settings-message" role="status" aria-live="polite"></p><button id="saveSystemPreferencesBtn" class="btn primary" type="submit">保存设置</button></div>
    </form></section>
      <section id="systemSettingsLargeModel" class="system-settings-section">
        <form id="largeModelForm" class="panel-card" onsubmit="saveLargeModelSettings(event)">
          <div class="settings-card-head"><div><h3>大模型设置</h3><p class="sub">InternVL3 1B · 根据事件截图生成简短标题</p></div></div>
          <label class="hardware-fallback-label"><input id="largeModelEnabled" type="checkbox"><span>启用大模型识别</span></label>
          <p class="setting-help">关闭后停止当前大模型识别，暂停待处理任务；重新开启后继续。人体检测、事件记录和截图照常运行，关闭期间的新事件保留规则标题。</p>
          <div class="field"><label for="largeModelInterval">最小检测间隔（秒）</label><input id="largeModelInterval" type="number" min="0" max="86400" step="1" required aria-describedby="largeModelIntervalHelp"><p id="largeModelIntervalHelp" class="setting-help">所有摄像机共用此间隔，两次大模型任务的开始时间至少相隔设定秒数。期间事件正常保存并排队；0 表示仅串行处理，不额外等待。</p></div>
          <div class="field"><label for="largeModelPrompt">提示词</label><textarea id="largeModelPrompt" rows="6" maxlength="4096" required aria-describedby="largeModelPromptHelp largeModelPromptCount" oninput="updateLargeModelPromptCount()"></textarea><p id="largeModelPromptHelp" class="setting-help">用于所有事件截图，包括目标持续缺失事件。建议要求简短中文描述，只描述清楚可见的内容；保存后从下一次识别开始生效。</p><div class="inline-actions"><button id="largeModelResetPrompt" type="button" class="btn" onclick="resetLargeModelPrompt()">恢复默认提示词</button><span id="largeModelPromptCount" class="setting-help"></span></div></div>
          <p id="largeModelStatus" class="setting-help" role="status">正在读取大模型状态…</p>
          <div class="settings-actions"><p id="largeModelMessage" class="settings-message" role="status" aria-live="polite"></p><button id="largeModelSave" type="submit" class="btn primary">保存大模型设置</button></div>
        </form>
      </section>
      <section id="systemSettingsAccount" class="system-settings-section">    <form id="accountSettingsForm" class="panel-card account-settings" onsubmit="saveAccountSettings(event)">
      <div class="settings-card-head"><div><h3>登录账号</h3><p class="sub">仅维护一个登录账号，可同时修改用户名和密码</p></div></div>
      <div class="field"><label for="accountUsername">用户名</label><input id="accountUsername" required maxlength="80" autocomplete="username"></div>
      <div class="field"><label for="accountCurrentPassword">当前密码</label><input id="accountCurrentPassword" type="password" required maxlength="256" autocomplete="current-password" placeholder="保存账号前验证当前密码"></div>
      <div class="account-password-fields"><div class="field"><label for="accountNewPassword">新密码</label><input id="accountNewPassword" type="password" minlength="8" maxlength="256" autocomplete="new-password" placeholder="留空则保留当前密码"></div><div class="field"><label for="accountConfirmPassword">确认新密码</label><input id="accountConfirmPassword" type="password" maxlength="256" autocomplete="new-password" placeholder="再次输入新密码"></div></div>
      <p class="setting-help">新密码至少 8 位。保存后当前页面继续登录，其他登录会话失效。</p>
      <div class="settings-actions"><p id="accountSettingsMsg" class="settings-message" role="status" aria-live="polite"></p><button id="saveAccountSettingsBtn" class="btn primary" type="submit">保存账号</button></div>
    </form></section>
      <section id="systemSettingsRemote" class="system-settings-section">    <form id="remoteAccessForm" class="panel-card remote-access-card" onsubmit="saveRemoteAccess(event)"><div class="settings-card-head"><div><h3>远程访问与 DDNS</h3><p class="sub">参考 ddns-go 的配置方式，将动态公网 IPv4 / IPv6 同步到 DNS 记录。</p></div></div><div class="remote-access-grid"><label class="hardware-fallback-label field-full"><input id="remoteAccessEnabled" type="checkbox" onchange="updateRemoteAccessForm()"><span>启用远程访问地址自动更新</span></label><div class="field"><label for="remoteAccessProvider">DNS 服务商</label><select id="remoteAccessProvider" onchange="updateRemoteAccessProvider()"><option value="cloudflare">Cloudflare</option><option value="dnspod">DNSPod</option><option value="alidns">阿里云 DNS</option><option value="tencentcloud">腾讯云 DNS</option><option value="huaweicloud">华为云 DNS</option><option value="baiducloud">百度云 DNS</option></select></div><div class="field"><label for="remoteAccessInterval">更新间隔</label><select id="remoteAccessInterval"><option value="300">每 5 分钟检查</option></select></div><div class="field field-full"><label for="remoteAccessHostname">域名</label><input id="remoteAccessHostname" maxlength="253" placeholder="例如 camera.example.com" autocomplete="off"><p class="setting-help">填写要更新的完整主机名；程序会分别更新该主机名的 A 和 AAAA 记录。</p></div><div class="field"><label for="remoteAccessIpv4">上报 IPv4（A）地址</label><select id="remoteAccessIpv4"></select></div><div class="field"><label for="remoteAccessIpv6">上报 IPv6（AAAA）地址</label><select id="remoteAccessIpv6"></select></div><div class="field"><label id="remoteAccessKeyIdLabel" for="remoteAccessKeyId">Access Key ID</label><input id="remoteAccessKeyId" type="text" maxlength="512" autocomplete="off" placeholder="Access Key ID"></div><div class="field"><label id="remoteAccessKeySecretLabel" for="remoteAccessKeySecret">Access Key Secret</label><input id="remoteAccessKeySecret" type="password" maxlength="2048" autocomplete="new-password" placeholder="留空则保留已保存凭据"></div><div class="field field-full"><p id="remoteAccessCredentialHelp" class="remote-access-credential-help">不同服务商使用不同的 Access Key ID / Secret 格式，凭据仅加密保存在本机。</p></div></div><div id="remoteAccessStatus" class="remote-access-status" role="status" aria-live="polite">远程访问未启用。</div><div class="remote-access-actions"><p id="remoteAccessMessage" class="settings-message" role="status" aria-live="polite"></p><div class="inline-actions"><button id="remoteAccessUpdateButton" type="button" class="btn" onclick="updateRemoteAccessNow()">立即更新</button><button id="remoteAccessSaveButton" type="submit" class="btn primary">保存远程访问设置</button></div></div></form></section>
    </div>
  </div>
</section>
</main>
<dialog id="eventImageDialog" class="event-image-dialog" aria-labelledby="eventImageTitle" aria-describedby="eventImageDescription">
  <header class="event-image-header"><div><h2 id="eventImageTitle">事件截图</h2><p id="eventImageDescription"></p></div><button id="eventImageClose" type="button" class="event-image-close" aria-label="关闭事件大图" onclick="closeEventImage()" autofocus>×</button></header>
  <div id="eventImageStage" class="event-image-stage" aria-busy="false"><p id="eventImageStatus" class="event-image-status" role="status" aria-live="polite"></p></div>
</dialog>
<dialog id="ruleEditor" class="dialog rule-config-dialog" aria-labelledby="ruleEditorTitle"><form id="ruleEditorForm" class="rule-config-form" onsubmit="saveRule(event)" novalidate><header class="rule-dialog-head"><div><h2 id="ruleEditorTitle">新增规则条目</h2><p>选择摄像机、触发事件和目标，满足条件后上报告警。</p></div><button type="button" class="rule-dialog-close" aria-label="关闭规则编辑" onclick="closeRuleEditor()">×</button></header><div class="rule-dialog-body"><div class="rule-form-column"><div class="field"><label for="ruleName">规则名称</label><input id="ruleName" required maxlength="80" placeholder="例如：有人进入门口"></div><div class="field"><label for="ruleCam">摄像机</label><select id="ruleCam" required onchange="changeRuleCamera()"></select><p id="ruleCameraModel" class="rule-camera-model">正在读取当前算法…</p></div><div class="field"><label for="ruleEventType">触发事件</label><select id="ruleEventType" onchange="updateRuleEventMode()"><option value="target_detected">检测到目标 · 整个画面</option><option value="target_entered_zone">进入指定区域</option></select></div><div class="field"><label for="ruleAbsenceSeconds">目标持续缺失触发</label><select id="ruleAbsenceSeconds"><option value="0">不触发</option><option value="60">持续缺失 1 分钟</option><option value="300">持续缺失 5 分钟</option><option value="600">持续缺失 10 分钟</option><option value="1800">持续缺失 30 分钟</option><option value="3600">持续缺失 1 小时</option></select><p class="rule-input-help">在画面或指定区域连续没有目标达到设定时间后触发一次。</p></div><fieldset class="rule-target-field"><legend>触发目标 <span class="muted">（可多选）</span></legend><div id="ruleTargetOptions" class="rule-target-options"><span class="rule-input-help">正在读取可用类别…</span></div></fieldset><div class="field"><div class="rule-threshold-head"><label for="ruleConf">置信度阈值</label><button type="button" id="ruleResetThreshold" class="rule-default-reset" onclick="resetRuleThreshold()">恢复算法默认</button></div><div class="rule-threshold-controls"><input id="ruleConf" type="number" min="0.1" max="0.99" step="any" required><span id="ruleThresholdDefault" class="rule-threshold-default">正在读取算法默认值…</span></div><p id="ruleThresholdHelp" class="rule-input-help">仅对当前规则生效。</p></div><div class="rule-form-pair"><div class="field"><label for="ruleCool">冷却时间（秒）</label><input id="ruleCool" type="number" min="1" max="86400" step="any" required value="60"></div><div class="field"><label for="ruleHits">连续命中（帧）</label><input id="ruleHits" type="number" min="1" max="10" step="1" required value="2"></div></div><label class="rule-enable-check"><input id="ruleEnabled" type="checkbox" checked>启用这条规则</label></div><div class="rule-preview-column"><div class="rule-preview-heading"><strong id="rulePreviewTitle">摄像机画面</strong><button id="ruleRefreshSnapshot" type="button" class="btn" onclick="loadRuleSnapshot()">刷新画面</button></div><div id="rulePreviewStage" class="rule-preview-stage" data-mode="target_detected"><img id="zoneImage" alt="所选摄像机的最新画面" class="hidden"><canvas id="zoneCanvas" aria-label="在画面上绘制触发区域"></canvas><div id="ruleSnapshotStatus" class="rule-snapshot-status">选择摄像机后显示画面</div></div><div id="ruleZoneToolbar" class="rule-zone-toolbar hidden"><div class="field"><select id="zoneMode" aria-label="区域绘制方式" onchange="changeZoneMode()"><option value="polygon">绘制多边形</option><option value="rectangle">绘制矩形</option></select></div><button type="button" class="btn" onclick="undoZonePoint()">撤销一点</button><button type="button" class="btn" onclick="clearZone()">清除区域</button></div><p id="ruleZoneHelp" class="rule-zone-help">检测整个画面中选定的目标，无需绘制区域。</p><div class="rule-editor-detail"><span>同一规则的多个目标共用置信度阈值。</span><span>只有规则启用且满足触发条件时，才上报事件。</span></div></div></div><footer class="rule-dialog-footer"><p id="ruleEditorMessage" class="rule-editor-message" role="status" aria-live="polite"></p><div class="inline-actions"><button type="button" id="ruleCancelButton" class="btn" onclick="closeRuleEditor()">取消</button><button type="submit" id="ruleSaveButton" class="btn primary">保存条目</button></div></footer></form></dialog>
<dialog id="rtspDialog" class="dialog"><form method="dialog" onsubmit="addCamera(event)"><h2>添加 RTSP 摄像机</h2><div class="field"><label>设备名称</label><input id="camName" value="测试摄像头" required></div><div class="field"><label>RTSP 地址</label><input id="camUrl" placeholder="rtsp://用户名:密码@地址:554/stream/sub" required></div><div class="field"><label>传输方式</label><select id="camTransport"><option>tcp</option><option>udp</option></select></div><div class="dialog-actions"><button type="button" class="btn" onclick="rtspDialog.close()">取消</button><button type="submit" class="btn primary">保存并连接</button></div></form></dialog>
<dialog id="onvifDialog" class="dialog compact-dialog"><div><h2>添加 ONVIF 摄像机</h2><p id="onvifHint" class="sub">选择摄像机右侧的“添加”，输入账号密码后查看通道和码流。</p><div id="onvifProgress" class="onvif-progress"><div class="onvif-progress-head"><span id="onvifProgressText">准备扫描</span><b id="onvifProgressPct">0%</b></div><div class="onvif-progress-track"><div id="onvifProgressFill"></div></div></div><div id="onvifResults" class="onvif-results"></div><div class="dialog-actions"><button type="button" class="btn" onclick="scanOnvif()">重新扫描</button><button type="button" class="btn" onclick="onvifDialog.close()">关闭</button></div></div></dialog>
<dialog id="onvifAuthDialog" class="dialog compact-dialog"><form onsubmit="probeOnvif(event)"><h2>连接 ONVIF 摄像机</h2><p class="sub">请输入该设备的 ONVIF 账号密码，验证后读取通道和主码流、子码流。</p><div class="edit-grid"><div class="field"><label>设备地址</label><input id="probeHost" required readonly></div><div class="field"><label>端口</label><input id="probePort" value="8080" required></div><div class="field"><label>用户名</label><input id="probeUser" value="admin"></div><div class="field"><label>密码</label><input id="probePass" type="password" autocomplete="current-password"></div></div><p id="onvifAuthMsg" class="sub"></p><div class="dialog-actions"><button type="button" class="btn" onclick="onvifAuthDialog.close()">取消</button><button type="submit" class="btn primary">读取通道</button></div></form></dialog>
<dialog id="onvifFlowDialog" class="dialog onvif-flow-dialog" aria-labelledby="onvifFlowTitle"><div class="onvif-flow-head"><div><h2 id="onvifFlowTitle">正在处理 ONVIF 摄像机</h2><p id="onvifFlowSubtitle" class="sub">请稍候，系统会逐步显示当前进度。</p></div><button type="button" class="onvif-flow-close" aria-label="取消并关闭" title="取消并关闭" onclick="cancelOnvifFlow()">×</button></div><div class="onvif-flow-content"><div id="onvifFlowDevice" class="onvif-flow-device"><span>目标设备</span><strong>—</strong></div><ol id="onvifFlowSteps" class="onvif-flow-steps"><li class="onvif-flow-step" data-onvif-flow-stage="scan"><span class="onvif-flow-step-index">1</span><span class="onvif-flow-step-copy"><strong>扫描局域网设备</strong><small>发现可用的 ONVIF 摄像机</small></span><span class="onvif-flow-step-state">等待中</span></li><li class="onvif-flow-step" data-onvif-flow-stage="auth"><span class="onvif-flow-step-index">2</span><span class="onvif-flow-step-copy"><strong>验证设备账号</strong><small>连接 ONVIF 服务并验证用户名密码</small></span><span class="onvif-flow-step-state">等待中</span></li><li class="onvif-flow-step" data-onvif-flow-stage="profiles"><span class="onvif-flow-step-index">3</span><span class="onvif-flow-step-copy"><strong>读取视频 Profile</strong><small>读取通道、分辨率、编码和 RTSP 地址</small></span><span class="onvif-flow-step-state">等待中</span></li><li class="onvif-flow-step" data-onvif-flow-stage="save"><span class="onvif-flow-step-index">4</span><span class="onvif-flow-step-copy"><strong>保存并连接设备</strong><small>将选定的视频流加入设备列表</small></span><span class="onvif-flow-step-state">等待中</span></li></ol><div class="onvif-flow-progress"><span id="onvifFlowStatusLabel">当前阶段</span><span><b id="onvifFlowPercent">0%</b> · <b id="onvifFlowElapsed">已用时 0 秒</b></span></div><div class="onvif-flow-progress-track" aria-hidden="true"><div id="onvifFlowProgressFill"></div></div><p id="onvifFlowStatus" class="onvif-flow-status" role="status" aria-live="polite">准备开始…</p><div class="dialog-actions"><button id="onvifFlowCancel" type="button" class="btn" onclick="cancelOnvifFlow()">取消操作</button><button id="onvifFlowDone" type="button" class="btn primary hidden" onclick="finishOnvifFlow()">关闭</button></div></div></dialog>
<dialog id="profileDialog" class="dialog"><form method="dialog" onsubmit="addProfile(event)"><h2>选择视频 Profile</h2><div class="field"><label>设备名称</label><input id="profileCamName" required></div><div class="field"><label>Profile</label><select id="profileSelect"></select></div><button class="btn primary">添加设备</button></form></dialog>
<script>
const $=s=>document.querySelector(s),rtspDialog=$('#rtspDialog'),onvifDialog=$('#onvifDialog'),onvifAuthDialog=$('#onvifAuthDialog'),onvifFlowDialog=$('#onvifFlowDialog'),profileDialog=$('#profileDialog');let cameras=[],labelsCatalog=[],currentRulePoints=[],editingRuleId=null,editingRuleSnapshot=null,rectStart=null,refreshTimer=null,eventDescriptionTimer=null,onvifProfiles=[];let onvifDevices=[],onvifSelectedDevice=null,onvifScanVersion=0,onvifFlow=null;
function showLogin(){closeEventImage();if(refreshTimer){clearInterval(refreshTimer);refreshTimer=null}if(eventDescriptionTimer){clearInterval(eventDescriptionTimer);eventDescriptionTimer=null}stopWebrtcAll();$('#app').classList.add('hidden');$('#login').classList.remove('hidden')}
async function api(u,o){let r=await fetch(u,o);if(r.status===401){showLogin();throw Error('登录失效，请重新登录')}if(!r.ok){let message=await r.text();try{const detail=JSON.parse(message).detail;if(typeof detail==='string')message=detail;else if(Array.isArray(detail))message=detail.map(item=>item.msg).join('；')}catch{}const error=Error(message||'请求失败，请重试');error.status=r.status;throw error}return r.json()}
async function enterApp(){$('#login').classList.add('hidden');$('#app').classList.remove('hidden');await refreshAll();if(!refreshTimer)refreshTimer=setInterval(pollAll,3000);if(!eventDescriptionTimer)eventDescriptionTimer=setInterval(pollEventDescriptions,10000)}
async function login(e){e.preventDefault();try{await api('/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:$('#u').value,password:$('#p').value})});$('#p').value='';$('#loginerr').textContent='';await enterApp()}catch(x){$('#loginerr').textContent='登录失败，请检查账号密码'}}
async function logout(){await fetch('/api/auth/logout',{method:'POST'});location.reload()}
document.querySelectorAll('.tab').forEach(b=>b.onclick=()=>{document.querySelectorAll('.tab,.panel').forEach(x=>x.classList.remove('active'));b.classList.add('active');$('#'+b.dataset.tab).classList.add('active');if(b.dataset.tab==='preview')ensureWebrtc();if(b.dataset.tab==='rules')setupRules();if(b.dataset.tab==='events')loadEvents();if(b.dataset.tab==='linkage')loadOnvifStatus();if(b.dataset.tab==='system')loadSystem()})
document.querySelectorAll('.system-settings-nav-item').forEach(button=>button.onclick=()=>{document.querySelectorAll('.system-settings-nav-item,.system-settings-section').forEach(node=>node.classList.remove('active'));button.classList.add('active');$('#'+button.dataset.systemSection).classList.add('active')})
function onvifEscape(value){return String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
const ONVIF_FLOW_STAGES=['scan','auth','profiles','save'];
function onvifFlowIsCurrent(token){return onvifFlow===token&&!token.cancelled}
function onvifFlowStageNode(stage){return document.querySelector('[data-onvif-flow-stage="'+stage+'"]')}
function setOnvifFlowStage(stage,state,label){
  const node=onvifFlowStageNode(stage);if(!node)return;
  node.classList.remove('active','done','error');if(state)node.classList.add(state);
  const stateNode=node.querySelector('.onvif-flow-step-state');if(stateNode)stateNode.textContent=label||({active:'进行中',done:'已完成',error:'失败',pending:'等待中'}[state]||'等待中');
}
function setOnvifFlowProgress(percent,label){
  const value=Math.max(0,Math.min(100,percent));const fill=$('#onvifFlowProgressFill');if(fill)fill.style.width=value+'%';
  const percentNode=$('#onvifFlowPercent');if(percentNode)percentNode.textContent=Math.round(value)+'%';const status=$('#onvifFlowStatusLabel');if(status)status.textContent=label||'当前阶段';
}
function setOnvifFlowStatus(message,type=''){
  const node=$('#onvifFlowStatus');if(!node)return;node.className='onvif-flow-status'+(type?' '+type:'');node.textContent=message;
}
function beginOnvifFlow(kind,device,options={}){
  if(onvifFlow)cancelOnvifFlow();
  const token={kind,device:device||'—',controller:new AbortController(),startedAt:Date.now(),cancelled:false,finished:false,stage:null,button:options.button||null};
  onvifFlow=token;
  $('#onvifFlowTitle').textContent=options.title||'正在处理 ONVIF 摄像机';
  $('#onvifFlowSubtitle').textContent=options.subtitle||'请稍候，系统会逐步显示当前进度。';
  $('#onvifFlowDevice').querySelector('strong').textContent=token.device;
  ONVIF_FLOW_STAGES.forEach(stage=>setOnvifFlowStage(stage,'pending'));
  setOnvifFlowProgress(0,'准备开始');setOnvifFlowStatus('准备开始…');
  $('#onvifFlowCancel').classList.remove('hidden');$('#onvifFlowCancel').disabled=false;$('#onvifFlowCancel').textContent='取消操作';
  $('#onvifFlowDone').classList.add('hidden');
  if(!onvifFlowDialog.open)onvifFlowDialog.showModal();
  token.timer=setInterval(()=>{if(!onvifFlowIsCurrent(token))return;$('#onvifFlowElapsed').textContent='已用时 '+Math.max(0,Math.floor((Date.now()-token.startedAt)/1000))+' 秒'},250);
  return token;
}
function activateOnvifFlowStage(token,stage,detail,percent){
  if(!onvifFlowIsCurrent(token))return false;
  token.stage=stage;setOnvifFlowStage(stage,'active');setOnvifFlowProgress(percent,detail||'当前阶段');setOnvifFlowStatus(detail||'正在处理…');return true;
}
function completeOnvifFlow(token,message){
  if(!onvifFlowIsCurrent(token))return;
  if(token.stage)setOnvifFlowStage(token.stage,'done');setOnvifFlowProgress(100,'已完成');setOnvifFlowStatus(message||'ONVIF 操作已完成。','success');token.finished=true;
  if(token.timer){clearInterval(token.timer);token.timer=null}$('#onvifFlowCancel').classList.add('hidden');$('#onvifFlowDone').classList.remove('hidden');
  // Keep the result visible briefly so a fast operation still communicates its outcome.
  setTimeout(()=>{if(onvifFlow===token&&!token.cancelled)finishOnvifFlow()},650);
}
function failOnvifFlow(token,message){
  if(!onvifFlowIsCurrent(token))return;
  if(token.stage)setOnvifFlowStage(token.stage,'error','失败');setOnvifFlowProgress(100,'需要处理');setOnvifFlowStatus(message||'ONVIF 操作失败，请检查设备和网络。','error');token.finished=true;
  if(token.timer){clearInterval(token.timer);token.timer=null}$('#onvifFlowCancel').classList.add('hidden');$('#onvifFlowDone').classList.remove('hidden');if(onvifDialog.open)$('#onvifHint').textContent=message||'ONVIF 操作失败，请重试。';
}
function finishOnvifFlow(){
  const token=onvifFlow;if(!token){if(onvifFlowDialog.open)onvifFlowDialog.close();return}
  token.cancelled=true;token.controller.abort();if(token.timer)clearInterval(token.timer);if(!token.finished&&token.button){token.button.disabled=false;token.button.textContent=token.button.dataset.onvifOriginalLabel||'添加'}
  if(onvifFlow===token)onvifFlow=null;if(onvifFlowDialog.open)onvifFlowDialog.close();
}
function cancelOnvifFlow(){
  const token=onvifFlow;if(!token){if(onvifFlowDialog.open)onvifFlowDialog.close();return}
  const wasFinished=token.finished;token.cancelled=true;token.controller.abort();if(token.timer)clearInterval(token.timer);if(!wasFinished&&token.button){token.button.disabled=false;token.button.textContent=token.button.dataset.onvifOriginalLabel||'添加'}
  if(token.kind==='scan'){onvifScanVersion++;$('#onvifProgress')?.classList.add('hidden');}
  if(onvifFlow===token)onvifFlow=null;if(onvifFlowDialog.open)onvifFlowDialog.close();
  if(!wasFinished&&onvifDialog.open){const hint=token.kind==='scan'?'扫描已取消，可点击“重新扫描”再次查找设备。':token.kind==='probe'?'验证已取消，可重新选择设备并输入账号密码。':'添加已取消，可重新选择需要接入的 Profile。';$('#onvifHint').textContent=hint}
}
onvifFlowDialog.addEventListener('cancel',event=>{event.preventDefault();cancelOnvifFlow()});
function openRtsp(){rtspDialog.showModal()}
function openOnvif(){if(!onvifDialog.open)onvifDialog.showModal();scanOnvif()}
async function addCamera(e){e.preventDefault();const form=e.target,button=form.querySelector('button[type="submit"]')||form.querySelector('button');try{if(button){button.disabled=true;button.dataset.label=button.textContent;button.textContent='连接中…'}await api('/api/cameras',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:$('#camName').value.trim(),rtsp_url:$('#camUrl').value.trim(),transport:$('#camTransport').value,model_id:'body',enabled_labels:['body','head','face','hand']})});rtspDialog.close();form.reset();$('#camName').value='测试摄像头';await refreshAll()}catch(err){alert(err?.message||'添加 RTSP 摄像头失败')}finally{if(button){button.disabled=false;button.textContent=button.dataset.label||'保存并连接'}}}
const audioEnabled=new Set(),audioPlayAttempts=new WeakMap(),audioRecoveryAt=new Map(),audioRecoveryPending=new Set();
function cameraVideo(id){return document.querySelector('[data-webrtc-video="'+id+'"]')}
function hasLiveCameraAudio(video){return !!video?.srcObject?.getAudioTracks().some(track=>track.readyState==='live')}
function currentCameraPlayer(id,video,pc){return cameraVideo(id)===video&&rtcPeers[id]===pc}
async function playCameraVideo(id,video,pc=rtcPeers[id]){
  if(!currentCameraPlayer(id,video,pc))return;
  const attempt=(audioPlayAttempts.get(video)||0)+1;audioPlayAttempts.set(video,attempt);
  video.muted=!audioEnabled.has(id);
  const current=()=>currentCameraPlayer(id,video,pc)&&audioPlayAttempts.get(video)===attempt;
  try{await video.play()}catch(error){
    if(!current()||error?.name==='AbortError')return;
    // A reconnect can lose the browser's permission for audible autoplay.
    // Keep the picture playing, and require a new click to enable sound.
    audioEnabled.delete(id);video.muted=true;
    const camera=cameras.find(c=>c.id===id);if(camera)refreshAudioControls(camera);
    try{await video.play()}catch{}
  }
  if(current()){const camera=cameras.find(c=>c.id===id);if(camera)refreshAudioControls(camera)}
}
function recoverMissingCameraAudio(camera,video){
  const id=camera.id,pc=rtcPeers[id],now=Date.now();
  if(camera.status!=='running'||!camera.audio_present||camera.audio_status!=='running'||!video||hasLiveCameraAudio(video)||pc?.connectionState!=='connected'||audioRecoveryPending.has(id))return;
  // Give negotiation time to deliver its tracks; never reconnect every meter poll.
  if(now-(pc.previewStartedAt||0)<5000||now-(audioRecoveryAt.get(id)||0)<10000)return;
  audioRecoveryAt.set(id,now);audioRecoveryPending.add(id);
  startWebrtc(id,pc.previewMode||'grid').finally(()=>audioRecoveryPending.delete(id));
}
function audioMarkup(camera){
  return `<div class="camera-audio" data-audio-camera="${camera.id}"><button class="audio-toggle" type="button" aria-label="开启声音" title="开启声音" aria-pressed="false" onclick="toggleCameraAudio('${camera.id}')"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path class="audio-muted-mark" d="m17 9 5 6m0-6-5 6"/><path class="audio-playing-mark" d="M17 8a7 7 0 0 1 0 8m3-11a11 11 0 0 1 0 14"/></svg></button><div class="audio-meter" role="meter" aria-label="音频输入等级" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span class="audio-meter-fill"></span></div><span class="audio-level-text">检测音频…</span></div>`;
}
function refreshAudioControls(camera){
  const row=document.querySelector('[data-audio-camera="'+camera.id+'"]');if(!row)return;
  const video=cameraVideo(camera.id),running=!!camera.audio_present&&camera.audio_status==='running',playable=running&&hasLiveCameraAudio(video)&&rtcPeers[camera.id]?.connectionState==='connected',enabled=playable&&audioEnabled.has(camera.id)&&!video.muted&&!video.paused;
  const button=row.querySelector('.audio-toggle'),meter=row.querySelector('.audio-meter'),fill=row.querySelector('.audio-meter-fill'),text=row.querySelector('.audio-level-text');
  const level=running?Math.max(0,Math.min(100,camera.audio_level||0)):0;
  fill.style.width=level+'%';meter.setAttribute('aria-valuenow',String(level));
  button.disabled=!playable;button.classList.toggle('audio-on',enabled);button.setAttribute('aria-pressed',String(enabled));
  button.setAttribute('aria-label',enabled?'关闭声音':'开启声音');button.title=playable?(enabled?'关闭声音':'开启声音'):running?'音频连接中…':'当前无可播放音频';
  text.textContent=camera.audio_status==='absent'?'无音频输入':camera.audio_status==='error'?'音频连接异常':running?Math.round(camera.audio_dbfs??-60)+' dBFS · '+(camera.audio_codec||'音频').toUpperCase():'检测音频…';
  recoverMissingCameraAudio(camera,video);
}
async function toggleCameraAudio(id){
  const video=cameraVideo(id),pc=rtcPeers[id];if(!video||!hasLiveCameraAudio(video)||pc?.connectionState!=='connected')return;
  if(audioEnabled.has(id)){audioEnabled.delete(id);audioPlayAttempts.set(video,(audioPlayAttempts.get(video)||0)+1);video.muted=true}else{audioEnabled.add(id);video.volume=1;await playCameraVideo(id,video,pc)}
  const camera=cameras.find(c=>c.id===id);if(camera)refreshAudioControls(camera);
}
let audioPollBusy=false;
async function pollAudioLevels(){
  if(audioPollBusy||$('#app').classList.contains('hidden'))return;audioPollBusy=true;
  try{const status=await api('/api/audio/status');for(const audio of status){const camera=cameras.find(c=>c.id===audio.id);if(camera){Object.assign(camera,audio);refreshAudioControls(camera)}}}catch{}finally{audioPollBusy=false}
}
setInterval(pollAudioLevels,500);

const rtcPeers={},rtcVersions={};let fullscreenCameraId=null;
function resizeOverlay(id){const video=document.querySelector('[data-webrtc-video="'+id+'"]'),canvas=document.querySelector('[data-overlay-camera="'+id+'"]');if(!video||!canvas)return;canvas.width=video.videoWidth||960;canvas.height=video.videoHeight||540;const scale=Math.min(video.clientWidth/canvas.width,video.clientHeight/canvas.height);canvas.style.width=canvas.width*scale+'px';canvas.style.height=canvas.height*scale+'px';canvas.style.left='50%';canvas.style.top='50%';canvas.style.transform='translate(-50%,-50%)'}
function drawDetectionOverlay(id,payload){
  const video=document.querySelector('[data-webrtc-video="'+id+'"]'),canvas=document.querySelector('[data-overlay-camera="'+id+'"]');if(!video||!canvas)return;resizeOverlay(id);const ctx=canvas.getContext('2d');ctx.clearRect(0,0,canvas.width,canvas.height);const sw=payload.width||canvas.width,sh=payload.height||canvas.height,sx=canvas.width/sw,sy=canvas.height/sh;
  const skeleton=[[0,1],[0,2],[1,3],[2,4],[0,5],[0,6],[5,7],[7,9],[6,8],[8,10],[5,6],[5,11],[6,12],[11,12],[11,13],[13,15],[12,14],[14,16]];
  for(const d of payload.detections||[]){const b=d.bbox||[];if(b.length!==4)continue;const x=b[0]*sx,y=b[1]*sy,w=(b[2]-b[0])*sx,h=(b[3]-b[1])*sy;const tracked=Number.isFinite(Number(d.track_id))&&Number(d.track_id)>0;const color=tracked?'hsl('+((Number(d.track_id)*57)%360)+' 86% 58%)':'#26ba7e';ctx.strokeStyle=color;ctx.lineWidth=Math.max(2,canvas.width/480);ctx.strokeRect(x,y,w,h);const label=(d.label_zh||d.label||'目标')+(tracked?' · ID '+d.track_id:'')+' '+Math.round((d.confidence||0)*100)+'%';ctx.font=`${Math.max(14,canvas.width/64)}px PingFang SC,Microsoft YaHei,sans-serif`;const tw=ctx.measureText(label).width;const labelHeight=Math.max(23,canvas.width/54);ctx.fillStyle=color;ctx.fillRect(x,y-labelHeight,tw+14,labelHeight);ctx.fillStyle='#fff';ctx.fillText(label,x+7,y-7);
    const points=(d.keypoints||[]).map(point=>({x:point.x*sx,y:point.y*sy,score:Number(point.score)||0}));if(points.length){ctx.strokeStyle=color;ctx.lineWidth=Math.max(2,canvas.width/720);for(const [a,bp] of skeleton){if(!points[a]||!points[bp]||points[a].score<.3||points[bp].score<.3)continue;ctx.beginPath();ctx.moveTo(points[a].x,points[a].y);ctx.lineTo(points[bp].x,points[bp].y);ctx.stroke()}for(const point of points){if(point.score<.3)continue;ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(point.x,point.y,Math.max(3,canvas.width/360),0,Math.PI*2);ctx.fill();ctx.fillStyle=color;ctx.beginPath();ctx.arc(point.x,point.y,Math.max(2,canvas.width/520),0,Math.PI*2);ctx.fill()}}
  }
}
function bindDetectionChannel(id,channel,current=()=>true){if(channel.label!=='detections')return;channel.onmessage=m=>{if(!current())return;try{drawDetectionOverlay(id,JSON.parse(m.data))}catch(x){}}}
async function startWebrtc(id,mode='grid',retry=0){
  const video=cameraVideo(id);if(!video)return;
  const version=(rtcVersions[id]||0)+1;rtcVersions[id]=version;
  if(rtcPeers[id]){try{await rtcPeers[id].close()}catch{}}
  if(rtcVersions[id]!==version||cameraVideo(id)!==video)return;
  const pc=new RTCPeerConnection({iceServers:[]}),stream=new MediaStream();rtcPeers[id]=pc;pc.previewStartedAt=Date.now();pc.previewMode=mode;video.srcObject=stream;
  const current=()=>currentCameraPlayer(id,video,pc);
  pc.addTransceiver('video',{direction:'recvonly'});pc.addTransceiver('audio',{direction:'recvonly'});
  const detections=pc.createDataChannel('detections');pc.previewChannel=detections;bindDetectionChannel(id,detections,current);
  pc.ontrack=e=>{
    if(!current())return;stream.addTrack(e.track);
    const updateVideoSize=()=>{if(!current())return;resizeOverlay(id);const camera=cameras.find(c=>c.id===id),meta=video.closest('[data-camera-id]')?.querySelector('.js-meta');if(camera&&meta)meta.textContent=previewMeta(camera)};
    video.onloadedmetadata=updateVideoSize;video.onresize=updateVideoSize;
    e.track.onended=()=>{if(current()){const camera=cameras.find(c=>c.id===id);if(camera)refreshAudioControls(camera)}};
    playCameraVideo(id,video,pc);
  };
  pc.ondatachannel=e=>{if(current())bindDetectionChannel(id,e.channel,current)};
  pc.onconnectionstatechange=()=>{
    if(['failed','closed'].includes(pc.connectionState)){try{pc.close()}catch{}if(rtcPeers[id]===pc)delete rtcPeers[id]}
    if(current()){const camera=cameras.find(c=>c.id===id);if(camera)refreshAudioControls(camera)}
  };
  try{
    const offer=await pc.createOffer();await pc.setLocalDescription(offer);if(!current()){await pc.close();return}
    const r=await api('/api/cameras/'+id+'/webrtc/offer',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sdp:pc.localDescription.sdp,type:pc.localDescription.type,mode})});
    if(!current()){await pc.close();return}await pc.setRemoteDescription(r);
  }catch(e){
    if(!current()){try{await pc.close()}catch{}return}
    try{await pc.close()}catch{}
    if(rtcVersions[id]!==version||cameraVideo(id)!==video||(rtcPeers[id]&&rtcPeers[id]!==pc))return;
    if(rtcPeers[id]===pc)delete rtcPeers[id];
    if(e.status===409&&retry<4){await new Promise(resolve=>setTimeout(resolve,250*(retry+1)));if(rtcVersions[id]===version&&cameraVideo(id)===video)return startWebrtc(id,mode,retry+1);return}
    const holder=video.closest('.video-stage')?.parentElement||video.parentElement;video.remove();const img=document.createElement('img');img.src='/api/cameras/'+id+'/mjpeg';img.alt='JPEG 预览（无音频播放）';img.dataset.mjpegCamera=id;holder.prepend(img);
    const camera=cameras.find(c=>c.id===id);if(camera)refreshAudioControls(camera);
  }
}
async function restartWebrtc(id,mode='grid'){
  const pc=rtcPeers[id];
  if(pc?.connectionState==='connected'&&pc.previewChannel?.readyState==='open'){
    pc.previewMode=mode;pc.previewChannel.send(JSON.stringify({type:'preview_mode',mode}));return;
  }
  if(pc){try{await pc.close()}catch(e){}delete rtcPeers[id]}
  await startWebrtc(id,mode);
}
function previewCodec(camera){const raw=String(camera.codec??'').toUpperCase();if(raw==='2'||raw.includes('265')||raw.includes('HEVC'))return 'H.265';if(raw==='1'||raw.includes('264')||raw.includes('AVC'))return 'H.264';return raw&&raw!=='UNKNOWN'?'编码 '+raw:'编码未知'}
function previewMeta(camera){
  const video=document.querySelector('[data-webrtc-video="'+camera.id+'"]'),image=document.querySelector('[data-mjpeg-camera="'+camera.id+'"]');
  const width=video?.videoWidth||image?.naturalWidth,height=video?.videoHeight||image?.naturalHeight;
  if(camera.encode_error)return camera.encode_error;
  return previewCodec(camera)+' · '+(width&&height?width+'×'+height:'连接中')+' · '+Math.round(camera.decode_fps||camera.source_fps||0)+' FPS'+(image?' · JPEG':'')+(camera.decode_backend==='software'?' · 软解':'');
}
function stopWebrtcAll(){Object.keys(rtcVersions).forEach(id=>{rtcVersions[id]++;try{rtcPeers[id]?.close()}catch{}delete rtcPeers[id]})}
function ensureWebrtc(){cameras.filter(c=>c.status==='running').forEach(c=>{const video=document.querySelector('[data-webrtc-video="'+c.id+'"]');if(!video)return;if(!rtcPeers[c.id]||['failed','closed'].includes(rtcPeers[c.id].connectionState))startWebrtc(c.id);else playCameraVideo(c.id,video,rtcPeers[c.id])})}
document.addEventListener('visibilitychange',()=>{if(document.hidden)stopWebrtcAll();else ensureWebrtc()});window.addEventListener('beforeunload',stopWebrtcAll)

async function loadCameras(){if(cameraDragId||cameraOrderSaving)return;const version=++cameraListVersion,latest=await api('/api/cameras');if(version!==cameraListVersion||cameraDragId||cameraOrderSaving)return;cameras=latest;const runningIds=new Set(cameras.filter(c=>c.status==='running').map(c=>c.id));Object.keys(rtcPeers).filter(id=>!runningIds.has(id)).forEach(id=>{try{rtcPeers[id].close()}catch(e){}delete rtcPeers[id]});let multi=cameras.length>=2;let cells=[...cameras];while(multi&&cells.length<4)cells.push(null);$('#previewGrid').classList.toggle('multi-grid',multi);$('#previewGrid').style.gridTemplateColumns=multi?'repeat(2,minmax(0,1fr))':'1fr';syncEventCameraOptions();$('#previewGrid').innerHTML=cells.length?cells.map(c=>c?`<article class="preview-card hero-preview" data-camera-id="${c.id}"><div class="preview-media">${c.status==='running'?`<div class="video-stage"><video class="webrtc-video" data-webrtc-video="${c.id}" autoplay playsinline muted></video><canvas class="overlay-canvas" data-overlay-camera="${c.id}"></canvas></div>`:'<span class="muted">等待视频流…</span>'}<button class="fullscreen-btn" title="全屏查看" aria-label="全屏查看" onclick="toggleFullscreen(event,'${c.id}')"><span class="fullscreen-glyph">⛶</span></button></div><div class="preview-body"><div class="preview-row"><span class="device-name" title="${onvifEscape(c.name)}">${onvifEscape(c.name)}</span><span class="preview-meta js-meta">${previewMeta(c)}</span>${audioMarkup(c)}<span class="status js-status" title="${c.status==='running'?'运行正常':'设备异常'}"><span class="status-dot ${c.status==='running'?'ok':'bad'}"></span><span class="sr-only">${c.status==='running'?'运行正常':'设备异常'}</span></span></div></div></article>`:'<article class="preview-card preview-empty"><div class="empty-slot">WAITING FOR DEVICE</div></article>').join(''):'<div class="empty">还没有添加摄像头。请到“设备管理”添加 RTSP 或 ONVIF 设备。</div>';cameras.filter(c=>c.status==='running').forEach(c=>startWebrtc(c.id));cameras.forEach(refreshAudioControls);$('#deviceList').innerHTML=cameras.length?cameras.map(c=>`<div class="device-item" data-device-id="${c.id}" role="listitem"><button type="button" class="drag-handle" draggable="true" data-drag-camera="${c.id}" aria-label="拖动调整${onvifEscape(c.name)}的顺序" aria-describedby="deviceOrderStatus" title="按住拖动排序，也可用上下方向键调整"><svg viewBox="0 0 16 24" fill="currentColor" aria-hidden="true"><circle cx="5" cy="6" r="1.5"/><circle cx="11" cy="6" r="1.5"/><circle cx="5" cy="12" r="1.5"/><circle cx="11" cy="12" r="1.5"/><circle cx="5" cy="18" r="1.5"/><circle cx="11" cy="18" r="1.5"/></svg></button><div class="device-main"><div class="device-icon">AI</div><div><div class="device-title">${onvifEscape(c.name)}</div><div class="device-sub">${onvifEscape(c.rtsp_url||'RTSP')} · ${c.width||'-'}×${c.height||'-'} · ${c.decode_backend||'解码'} · AI 显示 ${c.enabled_labels?.length||0} 项</div></div></div><div class="device-actions"><span class="status js-status"><span class="status-dot ${c.status==='running'?'ok':'bad'}"></span>${c.status}</span><button class="btn" onclick="toggleCameraEnabled('${c.id}')">${c.enabled?'停用':'启用'}</button><button class="btn icon-btn" onclick="reconnect('${c.id}')"><span class="icon icon-reconnect"></span>重连</button><button class="btn icon-btn" onclick="editLabels('${c.id}')"><span class="icon icon-ai"></span>AI 显示</button><button class="btn icon-btn" onclick="editCamera('${c.id}')"><span class="icon icon-edit"></span>编辑</button><button class="btn danger icon-btn" onclick="removeCam('${c.id}')"><span class="icon icon-trash"></span>删除</button></div></div>`).join(''):'<div class="empty">暂无设备</div>';syncRuleCameraOptions()}
async function loadMetrics(){let x=await api('/api/system/status');let cpu=Number(x.system.cpu_percent||0),mem=Number(x.system.memory_percent||0),disk=Number(x.system.disk_percent||0);let html=`<div class="metric"><div class="metric-label">CPU 使用率</div><div class="metric-value">${cpu.toFixed(1)}%</div><div class="metric-foot">应用与推理负载</div></div><div class="metric"><div class="metric-label">内存使用率</div><div class="metric-value">${mem.toFixed(1)}%</div><div class="metric-foot">板端可用内存</div></div><div class="metric"><div class="metric-label">存储使用率</div><div class="metric-value">${disk.toFixed(1)}%</div><div class="metric-foot">事件和配置空间</div></div><div class="metric"><div class="metric-label">BPU 状态</div><div class="metric-value">${x.system.bpu_ratio??'-'}</div><div class="metric-foot">H.264 观看者 ${x.system.webrtc_viewers??0} 个</div></div>`;if($('#metrics'))$('#metrics').innerHTML=html;if($('#systemMetrics'))$('#systemMetrics').innerHTML=html;if($('#systemText'))$('#systemText').textContent=JSON.stringify(x,null,2);renderLargeModelStatus(x.system.event_description)}
async function refreshAll(){await Promise.all([loadCameras(),loadMetrics()])}
let eventDescriptionPolling=false;
async function pollEventDescriptions(){
  if(!$('#events')?.classList.contains('active')||eventRecords===null||eventBusy||eventDescriptionPolling)return;
  const ids=eventRecords.filter(e=>['pending','processing','paused'].includes(e.ai_status)).map(e=>e.id);if(!ids.length)return;
  const version=eventListVersion;eventDescriptionPolling=true;
  try{
    const updates=await api('/api/events/titles?ids='+encodeURIComponent(ids.join(',')));
    if(version!==eventListVersion||eventRecords===null)return;
    for(const update of updates){
      const event=eventRecords.find(e=>e.id===update.id);if(!event)continue;Object.assign(event,update);
      const card=[...document.querySelectorAll('[data-event-id]')].find(node=>node.dataset.eventId===event.id);
      if(card){card.querySelector('.event-card-title > span').textContent=event.ai_title||event.rule_name||'事件';card.querySelector('.event-card-ai-status').textContent=eventAiStatus(event)}
      const dialog=$('#eventImageDialog');if(dialog.open&&dialog.dataset.eventId===event.id)$('#eventImageTitle').textContent=event.ai_title||event.rule_name||'事件截图';
    }
  }catch{}finally{eventDescriptionPolling=false}
}
async function pollAll(){if(cameraDragId||cameraOrderSaving)return;const version=cameraListVersion;try{if($('#system').classList.contains('active'))await loadMetrics();let latest=await api('/api/cameras');if(version!==cameraListVersion||cameraDragId||cameraOrderSaving)return;const oldIds=cameras.map(c=>c.id).join(','),newIds=latest.map(c=>c.id).join(',');let needReload=oldIds.split(',').sort().join(',')!==newIds.split(',').sort().join(',');latest.forEach(c=>{document.querySelectorAll('[data-camera-id="'+c.id+'"], [data-device-id="'+c.id+'"]').forEach(card=>{let s=card.querySelector('.js-status');if(s){s.innerHTML='<span class="status-dot '+(c.status==='running'?'ok':'bad')+'"></span>'+(card.hasAttribute('data-device-id')?c.status:'<span class="sr-only">'+(c.status==='running'?'运行正常':'设备异常')+'</span>')}let m=card.querySelector('.js-meta');if(m)m.textContent=previewMeta(c)});const video=document.querySelector('[data-webrtc-video="'+c.id+'"]');if(c.status==='running'&&!video&&!document.querySelector('[data-mjpeg-camera="'+c.id+'"]'))needReload=true;if(c.status==='running'&&video&&!rtcPeers[c.id])startWebrtc(c.id);if(c.status!=='running'&&(video||document.querySelector('[data-mjpeg-camera="'+c.id+'"]')))needReload=true;if(c.status!=='running'&&rtcPeers[c.id]){try{rtcPeers[c.id].close()}catch(e){}delete rtcPeers[c.id]}});const orderChanged=oldIds!==newIds;cameras=latest;cameras.forEach(refreshAudioControls);if(needReload)await loadCameras();else if(orderChanged)applyCameraOrder(latest.map(c=>c.id))}catch(e){}}
async function reconnect(id){await api('/api/cameras/'+id+'/reconnect',{method:'POST'});pollAll()}
async function toggleFullscreen(event,id){event.preventDefault();event.stopPropagation();let box=document.querySelector('[data-camera-id=\"'+id+'\"] .preview-media');if(!box)return;if(document.fullscreenElement){fullscreenCameraId=null;await document.exitFullscreen?.();await restartWebrtc(id,'grid')}else{fullscreenCameraId=id;await box.requestFullscreen?.();await restartWebrtc(id,'fullscreen')}};document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement&&fullscreenCameraId){let id=fullscreenCameraId;fullscreenCameraId=null;restartWebrtc(id,'grid')}});async function removeCam(id){if(confirm('确认删除设备？')){await api('/api/cameras/'+id,{method:'DELETE'});refreshAll()}}
async function toggleCameraEnabled(id){const c=cameras.find(x=>x.id===id);if(!c)return;try{await api('/api/cameras/'+id,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({enabled:!c.enabled})});await refreshAll()}catch(err){alert(err.message)}}
async function scanOnvif(){
  if(onvifFlow)cancelOnvifFlow();
  const version=++onvifScanVersion,token=beginOnvifFlow('scan','局域网 ONVIF 设备',{title:'扫描 ONVIF 设备',subtitle:'正在发现局域网中的设备，设备较多时可能需要几十秒。'});
  const box=onvifDialog.querySelector('#onvifResults'),progress=$('#onvifProgress'),fill=$('#onvifProgressFill'),label=$('#onvifProgressText'),pctEl=$('#onvifProgressPct');
  $('#onvifHint').textContent='正在扫描设备，请在弹窗中查看详细进度。';progress.classList.remove('hidden');fill.style.width='20%';pctEl.textContent='';label.textContent='正在扫描局域网…';box.innerHTML='<div class="notice">正在发现 ONVIF 摄像机…</div>';
  activateOnvifFlowStage(token,'scan','发送 WS-Discovery 广播，等待摄像机响应…',18);
  try{
    const d=await api('/api/onvif/discover',{method:'POST',signal:token.controller.signal});
    if(!onvifFlowIsCurrent(token)||version!==onvifScanVersion)return;
    onvifDevices=Array.isArray(d)?d:[];
    box.innerHTML=onvifDevices.length?onvifDevices.map((x,index)=>`<div class="onvif-device onvif-device-click"><div class="onvif-device-info"><b class="onvif-device-name">${onvifEscape(x.name||x.model||'未命名 ONVIF 摄像机')}</b><div class="onvif-device-detail">IP：${onvifEscape(x.host)}${x.port?' · 端口 '+onvifEscape(x.port):''}${x.model&&x.model!==x.name?' · '+onvifEscape(x.model):''}</div></div><button type="button" class="btn onvif-add-button" onclick="selectOnvif(${index})">添加</button></div>`).join(''):'<div class="empty">没有发现 ONVIF 摄像机，请检查设备是否在线并已启用 ONVIF。</div>';
    fill.style.width='100%';label.textContent=`扫描完成，发现 ${onvifDevices.length} 台摄像机`;pctEl.textContent='';progress.classList.add('hidden');
    setOnvifFlowStage('scan','done','扫描完成');completeOnvifFlow(token,`扫描完成，发现 ${onvifDevices.length} 台 ONVIF 摄像机。`);
  }catch(err){
    if(!onvifFlowIsCurrent(token)||version!==onvifScanVersion||err?.name==='AbortError')return;
    progress.classList.add('hidden');box.innerHTML='<div class="notice warn">扫描失败：'+onvifEscape(err.message||'未知错误')+'</div>';failOnvifFlow(token,'扫描失败：'+(err.message||'未知错误'));
  }
}
function selectOnvif(index){
  const device=onvifDevices[index];if(!device)return;
  onvifSelectedDevice=device;$('#probeHost').value=device.host;$('#probePort').value=device.port||80;$('#onvifAuthMsg').textContent='';onvifAuthDialog.showModal();
}
function renderOnvifProfiles(x){
  const box=$('#onvifResults'),groups={};onvifProfiles.forEach((p,i)=>{let key=(p.name||'通道 '+(i+1)).replace(/主码流|子码流|main|sub/ig,'').trim()||('通道 '+(i+1));(groups[key]??=[]).push({...p,index:i})});
  box.innerHTML='<div class="onvif-device"><div class="onvif-device-head"><div class="onvif-device-info"><b class="onvif-device-name">'+onvifEscape(onvifSelectedDevice?.name||x.device?.Model||'ONVIF 摄像机')+'</b><div class="onvif-device-detail">IP：'+onvifEscape(x.host||$('#probeHost').value)+' · '+onvifEscape(x.device?.Model||'')+'</div></div><span class="status"><span class="status-dot ok"></span>'+onvifProfiles.length+' 路 Profile</span></div><div class="stream-list">'+Object.entries(groups).map(([g,items])=>items.map(p=>`<div class="stream-row"><div><div class="stream-name">${onvifEscape(g)} · ${onvifEscape(p.name||'视频流')}</div><div class="stream-meta">${p.width&&p.height?p.width+'×'+p.height+' · ':''}${onvifEscape(p.encoding||'RTSP')}${p.fps?' · '+p.fps+' FPS':''} · ${onvifEscape(String(p.rtsp_url||'').replace(/(rtsp[s]?:\/\/)[^/]*@/,'$1'))}</div></div><button type="button" class="btn onvif-add-button" title="添加到设备列表" onclick="addOnvifProfile(${p.index},this)">添加</button></div>`).join('')).join('')+'</div></div>';
  if(!onvifProfiles.length)box.insertAdjacentHTML('beforeend','<div class="notice warn">设备已连接，但没有返回可用的视频 Profile。</div>');
}
async function probeOnvif(e){
  e?.preventDefault?.();const box=$('#onvifResults'),msg=$('#onvifAuthMsg'),host=$('#probeHost').value.trim(),port=Number($('#probePort').value)||80;
  if(!host){if(msg)msg.textContent='请输入设备地址';return}
  const token=beginOnvifFlow('probe',onvifSelectedDevice?.name||host,{title:'验证并读取 ONVIF Profile',subtitle:'正在连接设备。验证账号后还会读取通道和视频流参数。'});
  onvifAuthDialog.close();$('#onvifHint').textContent='正在读取设备信息，请在弹窗中查看验证和 Profile 阶段。';
  setOnvifFlowStage('scan','done','设备已发现');
  activateOnvifFlowStage(token,'auth','正在验证 ONVIF 用户名和密码…',38);
  try{
    const x=await api('/api/onvif/probe',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({host,port,username:$('#probeUser').value,password:$('#probePass').value}),signal:token.controller.signal});
    if(!onvifFlowIsCurrent(token))return;
    setOnvifFlowStage('auth','done','账号验证通过');activateOnvifFlowStage(token,'profiles','正在读取设备 Profile、编码和 RTSP 地址…',64);
    onvifProfiles=Array.isArray(x.profiles)?x.profiles:[];renderOnvifProfiles(x);$('#onvifHint').textContent='已完成验证，请选择需要接入的视频 Profile。';
    setOnvifFlowStage('profiles','done','已读取 '+onvifProfiles.length+' 路 Profile');completeOnvifFlow(token,'验证成功，已读取 '+onvifProfiles.length+' 路视频 Profile。');
  }catch(err){
    if(!onvifFlowIsCurrent(token)||err?.name==='AbortError')return;
    failOnvifFlow(token,'连接或读取 Profile 失败：'+(err.message||'ONVIF 认证失败'));$('#onvifHint').textContent='读取失败，请关闭弹窗后重新选择设备或检查账号密码。';
  }
}
async function addOnvifProfile(index,button){
  const p=onvifProfiles[index];if(!p||button?.disabled)return;const name=(p.name||'ONVIF 摄像机').trim()||'ONVIF 摄像机';
  if(button){button.disabled=true;button.dataset.onvifOriginalLabel=button.textContent;button.textContent='添加中…'}
  const token=beginOnvifFlow('add',name,{title:'添加 ONVIF 视频流',subtitle:'正在保存选定 Profile，并启动视频连接。',button});
  $('#onvifHint').textContent='正在添加 '+name+'，请在弹窗中查看保存状态。';activateOnvifFlowStage(token,'scan','设备已发现',25);setOnvifFlowStage('scan','done','设备已发现');setOnvifFlowStage('auth','done','账号已验证');setOnvifFlowStage('profiles','done','Profile 已读取');activateOnvifFlowStage(token,'save','正在保存并连接视频流…',84);
  try{
    await api('/api/cameras',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name,rtsp_url:p.rtsp_url,transport:'tcp'}),signal:token.controller.signal});
    if(!onvifFlowIsCurrent(token))return;
    $('#onvifResults').insertAdjacentHTML('afterbegin','<div class="notice">已添加：'+onvifEscape(name)+'</div>');if(button){button.textContent='已添加';button.disabled=true}await refreshAll();
    setOnvifFlowStage('save','done','设备已保存并开始连接');completeOnvifFlow(token,'添加完成，设备已加入设备管理。');
  }catch(e){
    if(!onvifFlowIsCurrent(token)||e?.name==='AbortError')return;
    if(button){button.disabled=false;button.textContent=button.dataset.onvifOriginalLabel||'添加'}failOnvifFlow(token,'添加失败：'+(e.message||'无法保存视频流'));
  }
}
let cameraDragId=null,cameraDragOriginal=[],cameraDragDropped=false,cameraOrderSaving=false,cameraListVersion=0;
function orderedDeviceIds(){return [...document.querySelectorAll('#deviceList [data-device-id]')].map(row=>row.dataset.deviceId)}
function applyCameraOrder(ids){
  for(const [container,attribute] of [[$('#deviceList'),'data-device-id'],[$('#previewGrid'),'data-camera-id']]){
    const anchor=container.querySelector('.preview-empty');
    for(const id of ids){const node=[...container.children].find(item=>item.getAttribute(attribute)===id);if(node){if(container.moveBefore)container.moveBefore(node,anchor);else container.insertBefore(node,anchor)}}
  }
  for(const select of [$('#ruleCam'),$('#eventCam')]){const selected=select.value;for(const id of ids){const option=[...select.options].find(item=>item.value===id);if(option)select.appendChild(option)}select.value=selected}
  document.querySelectorAll('#previewGrid video').forEach(video=>playCameraVideo(video.dataset.webrtcVideo,video));
}
async function saveCameraOrder(ids,focusId=null){
  if(cameraOrderSaving||ids.join(',')===cameras.map(c=>c.id).join(','))return;
  const previous=cameras.map(c=>c.id),status=$('#deviceOrderStatus');cameraOrderSaving=true;cameraListVersion++;
  document.querySelectorAll('.drag-handle').forEach(button=>button.disabled=true);
  status.textContent='正在保存设备顺序…';status.dataset.error='false';
  try{
    cameras=await api('/api/cameras/order',{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({camera_ids:ids})});
    applyCameraOrder(cameras.map(c=>c.id));status.textContent='顺序已保存，画面预览已同步更新';
  }catch(error){applyCameraOrder(previous);status.textContent='排序保存失败：'+error.message;status.dataset.error='true'}
  finally{cameraOrderSaving=false;document.querySelectorAll('.drag-handle').forEach(button=>button.disabled=false);if(focusId)document.querySelector('[data-drag-camera="'+focusId+'"]')?.focus()}
}
const sortableDevices=$('#deviceList');
sortableDevices.addEventListener('dragstart',event=>{
  const handle=event.target.closest('.drag-handle');if(!handle||cameraOrderSaving){event.preventDefault();return}
  const row=handle.closest('[data-device-id]');cameraDragId=row.dataset.deviceId;cameraListVersion++;cameraDragOriginal=orderedDeviceIds();cameraDragDropped=false;
  event.dataTransfer.effectAllowed='move';event.dataTransfer.setData('text/plain',cameraDragId);event.dataTransfer.setDragImage(row,24,24);row.classList.add('dragging');
});
sortableDevices.addEventListener('dragover',event=>{
  if(!cameraDragId)return;event.preventDefault();event.dataTransfer.dropEffect='move';
  const moving=document.querySelector('[data-device-id="'+cameraDragId+'"]'),target=event.target.closest('[data-device-id]');
  if(!moving||!target||moving===target)return;
  const bounds=target.getBoundingClientRect(),anchor=event.clientY>bounds.top+bounds.height/2?target.nextElementSibling:target;
  if(anchor!==moving)sortableDevices.insertBefore(moving,anchor);
});
sortableDevices.addEventListener('drop',event=>{
  if(!cameraDragId)return;event.preventDefault();const ids=orderedDeviceIds();cameraDragDropped=true;cameraDragId=null;
  sortableDevices.querySelector('.dragging')?.classList.remove('dragging');saveCameraOrder(ids);
});
sortableDevices.addEventListener('dragend',()=>{
  if(!cameraDragDropped&&cameraDragOriginal.length)applyCameraOrder(cameraDragOriginal);
  sortableDevices.querySelector('.dragging')?.classList.remove('dragging');cameraDragId=null;cameraDragOriginal=[];cameraDragDropped=false;
});
sortableDevices.addEventListener('keydown',event=>{
  const handle=event.target.closest('.drag-handle');if(!handle||!['ArrowUp','ArrowDown'].includes(event.key))return;
  event.preventDefault();if(cameraOrderSaving)return;
  const ids=cameras.map(c=>c.id),index=ids.indexOf(handle.dataset.dragCamera),next=index+(event.key==='ArrowUp'?-1:1);
  if(index<0||next<0||next>=ids.length)return;[ids[index],ids[next]]=[ids[next],ids[index]];saveCameraOrder(ids,handle.dataset.dragCamera);
});

async function editLabels(id){
  if(!labelsCatalog.length)labelsCatalog=await api('/api/detection-labels');
  const camera=cameras.find(c=>c.id===id);if(!camera)return;
  const enabled=new Set(camera.enabled_labels||['person','cat','dog']),groups={};
  labelsCatalog.forEach(item=>(groups[item.group||'其他目标']??=[]).push(item));
  const dialog=document.createElement('dialog');dialog.className='dialog ai-label-dialog';dialog.id='aiLabelsDialog';dialog.setAttribute('aria-labelledby','aiLabelsTitle');
  const cards=Object.entries(groups).map(([name,items],index)=>`<section class="ai-group" data-group-index="${index}" data-option-count="${items.length}"><div class="ai-group-head"><h3>${onvifEscape(name)}</h3><label class="ai-group-all"><input type="checkbox" class="ai-group-toggle" aria-label="${onvifEscape(name)}全选">全选</label><span class="ai-group-count"></span></div><div class="ai-options">${items.map(item=>`<label class="ai-option"><input type="checkbox" value="${onvifEscape(item.id)}" ${enabled.has(item.id)?'checked':''}><span>${onvifEscape(item.name)}</span></label>`).join('')}</div></section>`).join('');
  dialog.innerHTML=`<form><header class="ai-label-header"><div><h2 id="aiLabelsTitle">AI 显示内容</h2><p class="sub">选择视频画面显示及事件规则可用的目标类别</p></div><span class="ai-camera-name">${onvifEscape(camera.name)}</span></header><div class="ai-columns">${cards}</div><footer class="ai-label-footer"><div class="ai-global-controls"><label class="ai-select-all"><input id="aiSelectAll" type="checkbox" aria-label="全选所有类别">全选</label><span id="aiSelectedCount" role="status"></span><span class="ai-label-message" role="alert"></span></div><div class="inline-actions"><button type="button" class="btn ai-label-cancel">取消</button><button type="submit" class="btn primary ai-label-save">保存 AI 显示</button></div></footer></form>`;
  document.body.appendChild(dialog);
  const options=[...dialog.querySelectorAll('.ai-option input')],all=dialog.querySelector('#aiSelectAll'),save=dialog.querySelector('.ai-label-save'),cancel=dialog.querySelector('.ai-label-cancel'),message=dialog.querySelector('.ai-label-message');
  let saving=false;
  function syncSelection(){
    const selected=options.filter(input=>input.checked).length;all.checked=selected===options.length;all.indeterminate=selected>0&&selected<options.length;
    for(const group of dialog.querySelectorAll('.ai-group')){const inputs=[...group.querySelectorAll('.ai-option input')],count=inputs.filter(input=>input.checked).length,toggle=group.querySelector('.ai-group-toggle');toggle.checked=count===inputs.length;toggle.indeterminate=count>0&&count<inputs.length;group.querySelector('.ai-group-count').textContent=count+' / '+inputs.length}
    dialog.querySelector('#aiSelectedCount').textContent='已选 '+selected+' / '+options.length+' 项';message.textContent=selected?'':'至少选择一个类别后保存';save.disabled=saving||selected===0;
  }
  dialog.addEventListener('change',event=>{
    const input=event.target;
    if(input===all)options.forEach(option=>option.checked=all.checked);
    else if(input.classList.contains('ai-group-toggle'))input.closest('.ai-group').querySelectorAll('.ai-option input').forEach(option=>option.checked=input.checked);
    syncSelection();
  });
  function layoutGroups(){
    const body=dialog.querySelector('.ai-columns'),width=body.clientWidth,columns=width>=850?4:width>=640?3:width>=400?2:1,gap=12,columnWidth=(width-(columns-1)*gap)/columns;
    const rowHeight=parseFloat(getComputedStyle(dialog).getPropertyValue('--ai-row-height'))||28;
    const sections=[...dialog.querySelectorAll('.ai-group')];
    const buckets=Array.from({length:columns},()=>({height:0,groups:[]}));
    for(const section of sections){const count=Number(section.dataset.optionCount),itemColumns=count>16&&columnWidth>=270?3:columnWidth>=180?2:1;section.querySelector('.ai-options').style.gridTemplateColumns=`repeat(${itemColumns},minmax(0,1fr))`;section.dataset.layoutHeight=Math.ceil(count/itemColumns)*(rowHeight+4)+48}
    sections.sort((a,b)=>Number(b.dataset.layoutHeight)-Number(a.dataset.layoutHeight));
    for(const section of sections){const bucket=buckets.reduce((best,item)=>item.height<best.height?item:best,buckets[0]);bucket.groups.push(section);bucket.height+=Number(section.dataset.layoutHeight)+10}
    const fragment=document.createDocumentFragment();for(const bucket of buckets){const column=document.createElement('div');column.className='ai-column';bucket.groups.sort((a,b)=>Number(a.dataset.groupIndex)-Number(b.dataset.groupIndex)).forEach(section=>column.appendChild(section));fragment.appendChild(column)}
    body.replaceChildren(fragment);body.style.setProperty('--ai-column-count',columns);
  }
  const resizeObserver=new ResizeObserver(()=>layoutGroups());
  dialog.onclose=()=>{resizeObserver.disconnect();dialog.remove()};cancel.onclick=()=>dialog.close();dialog.addEventListener('cancel',event=>{if(saving)event.preventDefault()});
  dialog.showModal();layoutGroups();resizeObserver.observe(dialog);syncSelection();
  dialog.querySelector('form').onsubmit=async event=>{
    event.preventDefault();const selected=options.filter(input=>input.checked).map(input=>input.value);if(!selected.length||saving)return;
    saving=true;save.disabled=true;save.textContent='正在保存…';cancel.disabled=true;dialog.querySelectorAll('input').forEach(input=>input.disabled=true);message.textContent='';
    try{await api('/api/cameras/'+id+'/labels',{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({enabled_labels:selected})});dialog.close();await refreshAll()}
    catch(error){saving=false;cancel.disabled=false;dialog.querySelectorAll('input').forEach(input=>input.disabled=false);syncSelection();save.textContent='保存 AI 显示';message.textContent='保存失败：'+error.message}
  };
}

async function editCamera(id){const c=cameras.find(x=>x.id===id);if(!c)return;const models=await api('/api/models');let dlg=document.createElement('dialog');dlg.className='dialog compact-dialog';dlg.innerHTML=`<form method="dialog"><h2>编辑设备</h2><div class="edit-grid"><div class="field"><label>设备名称</label><input id="editCamName" value="${onvifEscape(c.name||'')}" required></div><div class="field"><label>传输方式</label><select id="editCamTransport"><option value="tcp" ${c.transport==='tcp'?'selected':''}>tcp</option><option value="udp" ${c.transport==='udp'?'selected':''}>udp</option></select></div><div class="field" style="grid-column:1/-1"><label>RTSP 地址</label><input id="editCamUrl" value="${onvifEscape(c.rtsp_url||'')}" required></div><div class="field"><label>识别模型</label><select id="editModel">${models.filter(m=>m.id==='body').map(m=>`<option value="${m.id}" ${m.id===(c.model_id||'yolo11n')?'selected':''} ${!m.available?'disabled':''}>${onvifEscape(m.name)}${m.available?'':'（未安装）'}</option>`).join('')}</select></div><div class="field"><label>分析帧率</label><input id="editAnalysisFps" type="number" min="1" max="10" step="1" value="${c.analysis_fps||5}"></div><div class="field"><label>视频播放帧率</label><input value="跟随摄像头原始帧率" readonly></div></div><div class="dialog-actions"><button type="button" class="btn" onclick="this.form.closest('dialog').close()">取消</button><button type="submit" class="btn primary">保存修改</button></div></form>`;document.body.appendChild(dlg);dlg.onclose=()=>dlg.remove();dlg.showModal();dlg.querySelector('form').onsubmit=async e=>{e.preventDefault();try{await api('/api/cameras/'+id,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:$('#editCamName').value.trim(),rtsp_url:$('#editCamUrl').value.trim(),transport:$('#editCamTransport').value,enabled:c.enabled,model_id:$('#editModel').value,analysis_fps:+$('#editAnalysisFps').value,preview_fps:c.preview_fps||5,enabled_labels:['body','head','face','hand']})});dlg.close();dlg.remove();refreshAll()}catch(err){alert(err.message||'保存设备失败')}}}
let rulesCatalog=[],rulesListVersion=0,ruleEditorGeneration=0,ruleOptionsController=null,ruleOptions=null,ruleEditorCameraId='',ruleEditorLoading=false,ruleSaving=false,ruleSnapshotReady=false,pendingRuleDelete=null;
const ruleEditorDialog=$('#ruleEditor');
function setRulesPageMessage(message,error=false){const node=$('#rulesPageMessage');node.textContent=message;node.dataset.error=String(error)}
function setRuleEditorMessage(message,error=false){const node=$('#ruleEditorMessage');node.textContent=message;node.dataset.error=String(error)}
function clearRuleEditorValidation(){if(!ruleSaving&&!ruleEditorLoading&&$('#ruleEditorMessage').dataset.error==='true')setRuleEditorMessage('修改完成后可再次保存。')}
$('#ruleEditorForm').addEventListener('input',clearRuleEditorValidation);
function ruleLabelName(id){return labelsCatalog.find(label=>label.id===id)?.name||id}
function renderRules(){
  $('#rulesCount').textContent=rulesCatalog.length+' 条规则 · 全部摄像机';
  $('#rulesList').innerHTML=rulesCatalog.length?rulesCatalog.map(rule=>{
    const camera=cameras.find(item=>item.id===rule.camera_id),zone=rule.zone||[],deleting=pendingRuleDelete===rule.id;
    return `<tr data-rule-id="${onvifEscape(rule.id)}"><td><strong class="rules-row-title">${onvifEscape(rule.name)}</strong><span class="rules-row-sub">冷却 ${onvifEscape(rule.cooldown_seconds)} 秒 · 连续 ${onvifEscape(rule.min_hits)} 帧</span></td><td>${onvifEscape(rule.camera_name||camera?.name||'摄像机已移除')}</td><td>${zone.length?'进入指定区域':'检测到目标'}<span class="rules-row-sub">${(rule.target_labels||[]).map(ruleLabelName).map(onvifEscape).join('、')}${zone.length?' · '+zone.length+' 点区域':''}${rule.absence_seconds?' · 缺失 '+({60:'1分钟',300:'5分钟',600:'10分钟',1800:'30分钟',3600:'1小时'}[rule.absence_seconds]||Math.round(rule.absence_seconds/60)+'分钟'):''}</span></td><td><span class="rules-row-number">${Number(rule.confidence_threshold).toFixed(2)}</span></td><td><span class="status"><span class="status-dot ${rule.enabled?'ok':''}"></span>${rule.enabled?'已启用':'已停用'}</span></td><td><div class="rules-row-actions">${deleting?`<span class="rules-delete-question">确认删除这条规则？</span><button type="button" class="btn" onclick="cancelRuleDelete()">取消</button><button type="button" class="btn danger" onclick="deleteRule('${rule.id}',true)">确认删除</button>`:`<button type="button" class="btn" onclick="editRule('${rule.id}')">编辑</button><button type="button" class="btn danger" onclick="deleteRule('${rule.id}')">删除</button>`}</div></td></tr>`;
  }).join(''):'<tr><td colspan="6" class="rules-empty"><strong>还没有规则条目</strong>点击右上角“新增条目”，为摄像机配置触发事件。</td></tr>';
}
async function setupRules(){await loadRules()}
async function loadRules(){
  const version=++rulesListVersion;
  try{
    const [rules,labels]=await Promise.all([api('/api/rules'),labelsCatalog.length?Promise.resolve(labelsCatalog):api('/api/detection-labels')]);
    if(version!==rulesListVersion)return;labelsCatalog=labels;rulesCatalog=rules;renderRules();
  }catch(error){if(version!==rulesListVersion)return;setRulesPageMessage('规则读取失败：'+error.message,true);if(!rulesCatalog.length)$('#rulesList').innerHTML='<tr><td colspan="6" class="rules-empty">规则暂时无法读取，请重新打开此页面。</td></tr>'}
}
function syncRuleCameraOptions(){
  const select=$('#ruleCam');if(!select)return;const selected=ruleEditorDialog.open?ruleEditorCameraId:select.value;
  select.innerHTML=cameras.map(camera=>`<option value="${onvifEscape(camera.id)}">${onvifEscape(camera.name)}${camera.enabled?'':'（已停用）'}</option>`).join('');
  if(selected&&cameras.some(camera=>camera.id===selected))select.value=selected;
  else if(ruleEditorDialog.open&&selected){select.add(new Option('当前摄像机已移除',selected));select.value=selected;ruleOptions=null;setRuleEditorMessage('当前摄像机已被移除，请关闭后重新创建规则。',true)}
  select.disabled=ruleSaving||!!editingRuleId;updateRuleEditorControls();
}
function updateRuleEditorControls(){
  const missing=!cameras.some(camera=>camera.id===ruleEditorCameraId);
  $('#ruleSaveButton').disabled=ruleSaving||ruleEditorLoading||!ruleOptions||missing;
  $('#ruleCancelButton').disabled=ruleSaving;ruleEditorDialog.querySelector('.rule-dialog-close').disabled=ruleSaving;
  $('#ruleCam').disabled=ruleSaving||!!editingRuleId;
  for(const input of ruleEditorDialog.querySelectorAll('input,select'))if(input.id!=='ruleCam')input.disabled=ruleSaving||ruleEditorLoading;
  $('#ruleResetThreshold').disabled=ruleSaving||ruleEditorLoading||!ruleOptions;
  $('#ruleRefreshSnapshot').disabled=ruleSaving||!ruleEditorCameraId;
  $('#ruleSaveButton').textContent=ruleSaving?'正在保存…':'保存条目';
}
function selectedRuleTargets(){return [...document.querySelectorAll('#ruleTargetOptions input:checked')].map(input=>input.value)}
function renderRuleTargets(options,selected){
  const selectedSet=new Set(selected),items=options.enabled_labels.map(item=>typeof item==='string'?{id:item,name:ruleLabelName(item)}:item);
  for(const id of selected)if(!items.some(item=>item.id===id))items.push({id,name:ruleLabelName(id),legacy:true});
  $('#ruleTargetOptions').innerHTML=items.length?items.map(item=>`<label class="rule-target-option"><input type="checkbox" value="${onvifEscape(item.id)}" ${selectedSet.has(item.id)?'checked':''}><span>${onvifEscape(item.name||ruleLabelName(item.id))}</span>${item.legacy?'<small>未启用</small>':''}</label>`).join(''):'<span class="rule-input-help">该摄像机没有启用可选类别，请先在设备管理中配置 AI 显示。</span>';
}
async function loadRuleOptions(cameraId,{preserve=false}={}){
  ruleOptionsController?.abort();const controller=new AbortController();ruleOptionsController=controller;const generation=ruleEditorGeneration;
  ruleOptions=null;ruleEditorLoading=true;$('#ruleCameraModel').textContent='正在读取摄像机算法与可用类别…';$('#ruleThresholdDefault').textContent='正在读取算法默认值…';$('#ruleTargetOptions').innerHTML='<span class="rule-input-help">正在读取可用类别…</span>';setRuleEditorMessage('正在读取规则配置…');updateRuleEditorControls();
  try{
    const options=await api('/api/cameras/'+encodeURIComponent(cameraId)+'/rule-options',{signal:controller.signal});
    if(generation!==ruleEditorGeneration||ruleEditorCameraId!==cameraId||!ruleEditorDialog.open||controller.signal.aborted)return;
    ruleOptions=options;const defaultValue=Number(options.default_confidence_threshold??options.confidence_threshold),minimum=Number(options.min_confidence_threshold??defaultValue),maximum=Number(options.max_confidence_threshold??.99);
    if(!Number.isFinite(defaultValue)||!Number.isFinite(minimum))throw Error('当前算法没有返回有效的默认阈值');
    $('#ruleCameraModel').textContent='当前算法：'+(options.model_name||options.model_id||'未知')+(editingRuleId?' · 编辑时保留所属摄像机':'');
    const originals=preserve?editingRuleSnapshot?.target_labels||[]:[],available=options.enabled_labels.map(item=>typeof item==='string'?item:item.id);
    renderRuleTargets(options,preserve?originals:[available.includes('person')?'person':available[0]].filter(Boolean));
    if(!preserve)$('#ruleConf').value=String(defaultValue);
    const legacy=preserve&&Number(editingRuleSnapshot?.confidence_threshold)<minimum;
    $('#ruleConf').min=String(legacy?Math.min(minimum,Number(editingRuleSnapshot.confidence_threshold)):minimum);$('#ruleConf').max=String(maximum);
    $('#ruleThresholdDefault').textContent='算法默认 '+defaultValue.toFixed(2)+' · 可设置 '+minimum.toFixed(2)+'–'+maximum.toFixed(2);
    $('#ruleThresholdHelp').textContent=legacy?'当前规则保留原阈值 '+Number(editingRuleSnapshot.confidence_threshold).toFixed(2)+'；修改后需不低于算法阈值 '+minimum.toFixed(2)+'。':'仅对当前规则生效；阈值越高，目标确认越严格。';
    setRuleEditorMessage('配置就绪，可选择目标并保存。');
  }catch(error){
    if(generation!==ruleEditorGeneration||controller.signal.aborted)return;ruleOptions=null;$('#ruleCameraModel').textContent='算法配置读取失败';setRuleEditorMessage('读取失败：'+error.message,true);
  }finally{if(generation===ruleEditorGeneration&&ruleEditorCameraId===cameraId&&!controller.signal.aborted){ruleEditorLoading=false;updateRuleEditorControls()}}
}
function initializeRuleEditor(rule=null){
  if(ruleSaving)return false;ruleOptionsController?.abort();ruleEditorGeneration++;editingRuleId=rule?.id||null;editingRuleSnapshot=rule?structuredClone(rule):null;ruleEditorCameraId=rule?.camera_id||cameras[0]?.id||'';ruleOptions=null;ruleEditorLoading=false;ruleSnapshotReady=false;pendingRuleDelete=null;
  $('#ruleEditorTitle').textContent=rule?'编辑规则条目':'新增规则条目';$('#ruleName').value=rule?.name||'';$('#ruleConf').value=rule?.confidence_threshold??'';$('#ruleCool').value=rule?.cooldown_seconds??60;$('#ruleHits').value=rule?.min_hits??2;$('#ruleEnabled').checked=rule?.enabled??true;$('#ruleEventType').value=rule?.zone?.length?'target_entered_zone':'target_detected';$('#ruleAbsenceSeconds').value=String(rule?.absence_seconds||0);$('#zoneMode').value='polygon';currentRulePoints=structuredClone(rule?.zone||[]);rectStart=null;
  if(!ruleEditorDialog.open)ruleEditorDialog.showModal();syncRuleCameraOptions();updateRuleEventMode();loadRuleSnapshot();loadRuleOptions(ruleEditorCameraId,{preserve:!!rule});$('#ruleName').focus();return true;
}
function newRule(){if(ruleSaving)return;if(!cameras.length){setRulesPageMessage('请先到设备管理添加摄像机，再新增规则。',true);return}initializeRuleEditor()}
function editRule(id){if(ruleSaving)return;const rule=rulesCatalog.find(item=>item.id===id);if(!rule){setRulesPageMessage('规则已发生变化，请重新打开规则配置页面。',true);return}initializeRuleEditor(rule)}
async function changeRuleCamera(){
  if(ruleSaving||editingRuleId)return;ruleEditorCameraId=$('#ruleCam').value;ruleEditorGeneration++;currentRulePoints=[];rectStart=null;updateRuleEventMode();loadRuleSnapshot();await loadRuleOptions(ruleEditorCameraId);
}
function closeRuleEditor(){if(ruleSaving)return;if(ruleEditorDialog.open)ruleEditorDialog.close();resetRuleEditor()}
function resetRuleEditor(){ruleEditorGeneration++;ruleOptionsController?.abort();ruleOptionsController=null;editingRuleId=null;editingRuleSnapshot=null;ruleOptions=null;ruleEditorCameraId='';ruleEditorLoading=false;ruleSnapshotReady=false;currentRulePoints=[];rectStart=null;const image=$('#zoneImage');image.onload=null;image.onerror=null;image.removeAttribute('src');image.classList.add('hidden')}
ruleEditorDialog.addEventListener('cancel',event=>{event.preventDefault();closeRuleEditor()});
ruleEditorDialog.addEventListener('close',()=>{if(!ruleEditorDialog.open)resetRuleEditor()});
function resetRuleThreshold(){if(!ruleOptions||ruleSaving)return;$('#ruleConf').value=String(ruleOptions.default_confidence_threshold??ruleOptions.confidence_threshold);setRuleEditorMessage('已恢复当前算法默认阈值，保存后对本规则生效。')}
function loadRuleSnapshot(){
  if(!ruleEditorDialog.open||!ruleEditorCameraId||ruleSaving)return;const cameraId=ruleEditorCameraId,generation=ruleEditorGeneration,image=$('#zoneImage'),status=$('#ruleSnapshotStatus');ruleSnapshotReady=false;image.classList.add('hidden');status.classList.remove('hidden');status.dataset.error='false';status.textContent='正在获取当前摄像机画面…';$('#rulePreviewTitle').textContent=cameras.find(camera=>camera.id===cameraId)?.name||'摄像机画面';
  const source='/api/cameras/'+encodeURIComponent(cameraId)+'/preview.jpg?t='+Date.now();
  image.onload=()=>{if(generation!==ruleEditorGeneration||cameraId!==ruleEditorCameraId||!ruleEditorDialog.open||image.getAttribute('src')!==source)return;ruleSnapshotReady=true;image.classList.remove('hidden');status.classList.add('hidden');resizeCanvas()};
  image.onerror=()=>{if(generation!==ruleEditorGeneration||cameraId!==ruleEditorCameraId||!ruleEditorDialog.open||image.getAttribute('src')!==source)return;ruleSnapshotReady=false;status.dataset.error='true';status.textContent='暂时无法获取画面，请确认摄像机在线后点击“刷新画面”。'};image.src=source;
}
function updateRuleEventMode(){
  const zone=$('#ruleEventType').value==='target_entered_zone';$('#rulePreviewStage').dataset.mode=zone?'target_entered_zone':'target_detected';$('#ruleZoneToolbar').classList.toggle('hidden',!zone);$('#zoneCanvas').classList.toggle('hidden',!zone);updateRuleZoneHelp();resizeCanvas();
}
function updateRuleZoneHelp(){
  const node=$('#ruleZoneHelp');if($('#ruleEventType').value!=='target_entered_zone'){node.textContent='检测整个画面中选定的目标，无需绘制区域。';return}
  const drawing=$('#zoneMode').value==='rectangle'?'点击画面中的两个对角点绘制矩形。':'依次点击画面绘制多边形，至少需要 3 个点。';node.innerHTML=drawing+' <strong>'+(!currentRulePoints.length?'尚未绘制区域':currentRulePoints.length<3?'已选择 '+currentRulePoints.length+' 个点，继续绘制':'已绘制 '+currentRulePoints.length+' 点区域')+'</strong>';
}
function changeZoneMode(){if(ruleSaving)return;rectStart=null;updateRuleZoneHelp()}
function resizeCanvas(){
  if(!ruleEditorDialog.open)return;const canvas=$('#zoneCanvas'),image=$('#zoneImage'),stage=$('#rulePreviewStage');if(!image.naturalWidth||!image.naturalHeight)return;const scale=Math.min(stage.clientWidth/image.naturalWidth,stage.clientHeight/image.naturalHeight),width=Math.round(image.naturalWidth*scale),height=Math.round(image.naturalHeight*scale);canvas.width=width;canvas.height=height;canvas.style.width=width+'px';canvas.style.height=height+'px';canvas.style.left=(stage.clientWidth-width)/2+'px';canvas.style.top=(stage.clientHeight-height)/2+'px';drawZone();
}
function clearZone(){if(ruleSaving)return;currentRulePoints=[];rectStart=null;drawZone();updateRuleZoneHelp()}
function undoZonePoint(){if(ruleSaving)return;currentRulePoints.pop();rectStart=null;drawZone();updateRuleZoneHelp()}
function drawZone(){
  const canvas=$('#zoneCanvas'),ctx=canvas.getContext('2d');ctx.clearRect(0,0,canvas.width,canvas.height);if(!currentRulePoints.length)return;ctx.strokeStyle='#ff9b3d';ctx.fillStyle='rgba(255,122,24,.16)';ctx.lineWidth=2;ctx.beginPath();currentRulePoints.forEach((point,index)=>index?ctx.lineTo(point[0]*canvas.width,point[1]*canvas.height):ctx.moveTo(point[0]*canvas.width,point[1]*canvas.height));if(currentRulePoints.length>=3){ctx.closePath();ctx.fill()}ctx.stroke();currentRulePoints.forEach(point=>{ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(point[0]*canvas.width,point[1]*canvas.height,4,0,Math.PI*2);ctx.fill()});
}
$('#zoneCanvas').addEventListener('pointerdown',event=>{
  if(ruleSaving||ruleEditorLoading||!ruleSnapshotReady||$('#ruleEventType').value!=='target_entered_zone')return;event.preventDefault();const bounds=event.target.getBoundingClientRect(),point=[Math.max(0,Math.min(1,(event.clientX-bounds.left)/bounds.width)),Math.max(0,Math.min(1,(event.clientY-bounds.top)/bounds.height))];
  if($('#zoneMode').value==='rectangle'){if(!rectStart){rectStart=point;currentRulePoints=[point]}else{const a=rectStart,b=point;currentRulePoints=[[a[0],a[1]],[b[0],a[1]],[b[0],b[1]],[a[0],b[1]]];rectStart=null}}
  else if(currentRulePoints.length<32)currentRulePoints.push(point);else{setRuleEditorMessage('区域最多支持 32 个点，可先撤销或清除后重画。',true);return}clearRuleEditorValidation();drawZone();updateRuleZoneHelp();
});
new ResizeObserver(()=>resizeCanvas()).observe($('#rulePreviewStage'));
window.addEventListener('resize',()=>{resizeCanvas();cameras.forEach(camera=>resizeOverlay(camera.id))});
function cancelRuleDelete(){pendingRuleDelete=null;renderRules()}
async function deleteRule(id,confirmed=false){
  if(!confirmed){pendingRuleDelete=id;renderRules();return}const row=document.querySelector('[data-rule-id="'+id+'"]');row?.querySelectorAll('button').forEach(button=>button.disabled=true);rulesListVersion++;
  try{await api('/api/rules/'+encodeURIComponent(id),{method:'DELETE'});rulesListVersion++;rulesCatalog=rulesCatalog.filter(rule=>rule.id!==id);pendingRuleDelete=null;if(editingRuleId===id)closeRuleEditor();renderRules();setRulesPageMessage('规则已删除。')}
  catch(error){setRulesPageMessage('删除失败：'+error.message,true);row?.querySelectorAll('button').forEach(button=>button.disabled=false)}
}
async function saveRule(event){
  event?.preventDefault();if(ruleSaving||ruleEditorLoading||!ruleOptions)return;
  const original=editingRuleSnapshot,cameraId=ruleEditorCameraId,ruleId=editingRuleId,generation=ruleEditorGeneration,name=$('#ruleName').value.trim(),selected=selectedRuleTargets(),threshold=Number($('#ruleConf').value),cooldown=Number($('#ruleCool').value),hits=Number($('#ruleHits').value),absenceSeconds=Number($('#ruleAbsenceSeconds').value)||null,isZone=$('#ruleEventType').value==='target_entered_zone',minimum=Number(ruleOptions.min_confidence_threshold??ruleOptions.default_confidence_threshold),maximum=Number(ruleOptions.max_confidence_threshold??.99);
  let error='';if(!cameras.some(camera=>camera.id===cameraId))error='当前摄像机不存在，请关闭后重新选择。';else if(!name||name.length>80)error='请填写 1–80 字的规则名称。';else if(!selected.length)error='请至少选择一个触发目标。';else if(!$('#ruleConf').value||!Number.isFinite(threshold)||threshold>maximum||(threshold<minimum&&threshold!==original?.confidence_threshold))error='置信度阈值需在 '+minimum.toFixed(2)+'–'+maximum.toFixed(2)+' 之间。';else if(!Number.isFinite(cooldown)||cooldown<1||cooldown>86400)error='冷却时间需在 1–86400 秒之间。';else if(!Number.isInteger(hits)||hits<1||hits>10)error='连续命中帧数需为 1–10 之间的整数。';else if(isZone&&currentRulePoints.length<3)error='请在摄像机画面中绘制至少 3 个点的有效区域。';else if(isZone){const area=Math.abs(currentRulePoints.reduce((sum,point,index)=>{const next=currentRulePoints[(index+1)%currentRulePoints.length];return sum+point[0]*next[1]-next[0]*point[1]},0))/2;if(area<.0001)error='当前区域面积太小，请重新绘制。'}
  if(error){setRuleEditorMessage(error,true);return}
  const targetSet=new Set(selected),targets=[...(original?.target_labels||[]).filter(id=>targetSet.has(id)),...selected.filter(id=>!original?.target_labels?.includes(id))];
  const body={...original,name,target_labels:targets,confidence_threshold:threshold,cooldown_seconds:cooldown,min_hits:hits,clear_seconds:original?.clear_seconds??3,absence_seconds:absenceSeconds,zone:isZone?structuredClone(currentRulePoints):[],enabled:$('#ruleEnabled').checked};
  ruleSaving=true;updateRuleEditorControls();setRuleEditorMessage('正在保存规则…');rulesListVersion++;
  try{
    const saved=await api(ruleId?'/api/rules/'+encodeURIComponent(ruleId):'/api/cameras/'+encodeURIComponent(cameraId)+'/rules',{method:ruleId?'PATCH':'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    if(generation!==ruleEditorGeneration)return;rulesListVersion++;const item={...saved,camera_name:cameras.find(camera=>camera.id===cameraId)?.name};if(ruleId)rulesCatalog=rulesCatalog.map(rule=>rule.id===ruleId?item:rule);else rulesCatalog=[item,...rulesCatalog.filter(rule=>rule.id!==item.id)];renderRules();setRulesPageMessage(ruleId?'规则已更新。':'规则已添加，并显示在列表顶部。');ruleSaving=false;closeRuleEditor();
  }catch(error){if(generation===ruleEditorGeneration)setRuleEditorMessage('保存失败：'+error.message,true)}
  finally{ruleSaving=false;if(generation===ruleEditorGeneration)updateRuleEditorControls()}
}

const COMMON_TIMEZONES=[['Asia/Shanghai','中国 · 东八区（UTC+08:00）'],['UTC','协调世界时（UTC+00:00）'],['Asia/Hong_Kong','香港（UTC+08:00）'],['Asia/Singapore','新加坡（UTC+08:00）'],['Asia/Tokyo','东京（UTC+09:00）'],['Europe/London','伦敦（自动适应夏令时）'],['Europe/Berlin','柏林（自动适应夏令时）'],['America/New_York','纽约（自动适应夏令时）'],['America/Los_Angeles','洛杉矶（自动适应夏令时）'],['Australia/Sydney','悉尼（自动适应夏令时）']];
let eventTimezone='Asia/Shanghai',eventTimezoneRevision=0,eventRecords=null,eventListVersion=0;
const EVENT_PAGE_SIZE=60;
let eventDayInitialized=false,eventAllDates=false,eventTimelineData=null,eventTimelineReadAt=0,eventTimelineFocus=null,eventTimelineDrag=null,eventTimelineKeyboard=0;
let eventPageIndex=0,eventHasMore=false,eventTotal=0,eventBusy=false,eventAbort=null,eventFilterKey='';
function createEventDateFormatter(timezone){return new Intl.DateTimeFormat('zh-CN',{timeZone:timezone,calendar:'gregory',numberingSystem:'latn',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'})}
let eventDateFormatter=createEventDateFormatter(eventTimezone);
function eventTimezoneLabel(timezone){return COMMON_TIMEZONES.find(([id])=>id===timezone)?.[1]||timezone}
function eventDateParts(value){return Object.fromEntries(eventDateFormatter.formatToParts(new Date(value)).filter(part=>part.type!=='literal').map(part=>[part.type,part.value]))}
function eventDateKey(value=Date.now()){const p=eventDateParts(value);return p.year+'-'+p.month+'-'+p.day}
function eventClock(epoch,seconds=false){const p=eventDateParts(epoch*1000);return p.hour+':'+p.minute+(seconds?':'+p.second:'')}
function nextEventDate(date){const value=new Date(date+'T12:00:00Z');value.setUTCDate(value.getUTCDate()+1);return value.toISOString().slice(0,10)}
function populateTimezoneOptions(selected='Asia/Shanghai'){
  const select=$('#systemTimezone'),items=[...COMMON_TIMEZONES];if(!items.some(([id])=>id===selected))items.push([selected,selected]);select.replaceChildren(...items.map(([id,label])=>new Option(label,id)));select.value=selected;
}
function applyEventTimezone(timezone,refreshEvents=true){
  const next=timezone||'Asia/Shanghai',changed=next!==eventTimezone;let formatter,fallback=false;try{formatter=createEventDateFormatter(next)}catch{formatter=createEventDateFormatter('UTC');fallback=true}
  eventTimezone=next;eventDateFormatter=formatter;eventTimezoneRevision++;
  const notice=fallback?'当前浏览器不支持所选时区 '+next+'，暂按协调世界时（UTC+00:00）显示。':'';$('#eventTimezoneHelp').textContent=notice||'日期、时间与时间轴均按 '+eventTimezoneLabel(next)+' · '+next+' 显示';$('#systemTimezoneHelp').textContent='默认东八区。事件记录按所选时区显示，保存后立即更新。'+(notice?' '+notice:'');
  if(changed){eventTimelineData=null;eventTimelineFocus=null;eventTimelineDrag=null;eventPageIndex=0;eventHasMore=false;if(refreshEvents){eventListVersion++;eventAbort?.abort();eventRecords=null;eventDayInitialized=false;$('#eventRows').innerHTML='<div class="event-empty">显示时区已更新，正在重新读取事件…</div>';if($('#events').classList.contains('active'))loadEvents()}}
  if(eventRecords!==null)renderEventRecords();return !fallback;
}
function eventTimestampDate(event){
  const raw=event.timestamp;
  if(typeof raw==='string'&&raw.trim()){
    let iso=raw.trim();
    // Stored legacy timestamps without an offset represent UTC, regardless of browser locale.
    if(/^\d{4}-\d{2}-\d{2}[T ]\d{2}/.test(iso)){iso=iso.replace(' ','T');if(!/(?:Z|[+-]\d{2}:?\d{2})$/i.test(iso))iso+='Z';const parsed=new Date(iso);if(Number.isFinite(parsed.getTime()))return parsed}
  }
  const epoch=typeof raw==='number'?raw:event.created;if(epoch!==null&&epoch!==undefined&&epoch!==''){const value=Number(epoch);if(Number.isFinite(value)){const parsed=new Date(value*1000);if(Number.isFinite(parsed.getTime()))return parsed}}
  return null;
}
function formatEventTimestamp(event){
  const date=eventTimestampDate(event);if(!date)return '时间不可用';const parts=eventDateParts(date);
  return parts.year+'年'+parts.month.padStart(2,'0')+'月'+parts.day.padStart(2,'0')+'日 '+parts.hour.padStart(2,'0')+'时'+parts.minute.padStart(2,'0')+'分'+parts.second.padStart(2,'0')+'秒';
}
function syncEventCameraOptions(){
  const select=$('#eventCam'),selected=select.value;
  select.replaceChildren(new Option('全部设备',''),...cameras.map(camera=>new Option(camera.name,camera.id)));
  if(selected&&!cameras.some(camera=>camera.id===selected))select.add(new Option('已移除设备',selected));
  select.value=selected;
}
function eventCategoryQuery(){const query=new URLSearchParams();for(const [id,key] of [['eventCam','camera_id'],['eventType','event_type'],['eventTarget','target_type']]){const value=$('#'+id).value;if(value)query.set(key,value)}return query}
function eventFilterQuery(){
  const query=eventCategoryQuery();
  if(eventAllDates)return query;
  const date=$('#eventDate').value,start=$('#eventStartTime').value,end=$('#eventEndTime').value;
  if(!/^\d{4}-\d{2}-\d{2}$/.test(date))throw Error('请选择有效的事件日期。');
  const normalized=value=>value.length===5?value+':00':value;
  const from=normalized(start||'00:00:00'),to=end?normalized(end):null;
  if(to&&to<=from)throw Error('结束时间需要晚于开始时间；查看至午夜请留空结束时间。');
  query.set('start',date+'T'+from);query.set('end',(to?date:nextEventDate(date))+'T'+(to||'00:00:00'));
  return query;
}
function eventRangeDescription(){
  if(eventAllDates)return '全部已保留日期 · 按时间倒序显示';
  const date=$('#eventDate').value;
  return date+' · '+($('#eventStartTime').value||'00:00')+' — '+($('#eventEndTime').value||'24:00');
}
function setEventDateControls(){const disabled=eventAllDates;$('#eventDate').disabled=disabled;$('#eventStartTime').disabled=disabled;$('#eventEndTime').disabled=disabled;$('#eventDate').required=!disabled}
function eventFiltersChanged(kind){
  if(kind==='date'||kind==='time'){eventAllDates=false;eventTimelineFocus=null;setEventDateControls()}
  if(kind==='date'){$('#eventStartTime').value='';$('#eventEndTime').value='';eventTimelineData=null}
  return loadEvents();
}
function showTodayEvents(){eventAllDates=false;eventDayInitialized=true;$('#eventDate').value=eventDateKey();$('#eventStartTime').value='';$('#eventEndTime').value='';eventTimelineFocus=null;eventTimelineData=null;setEventDateControls();return loadEvents()}
function showAllEventDates(){eventAllDates=true;eventTimelineFocus=null;setEventDateControls();return loadEvents()}
function showFullDayEvents(){eventAllDates=false;if(!$('#eventDate').value)$('#eventDate').value=eventDateKey();$('#eventStartTime').value='';$('#eventEndTime').value='';eventTimelineFocus=null;setEventDateControls();return loadEvents()}
function updateEventExports(query){const params=new URLSearchParams(query);params.set('format','csv');$('#eventExportCsv').href='/api/events/export?'+params.toString()}
function eventImageUrl(event){return event.screenshot_url||('/api/events/'+encodeURIComponent(event.id)+'/image')}
function eventAiStatus(event){return ['pending','processing'].includes(event.ai_status)?'正在生成画面描述…':event.ai_status==='paused'?'大模型识别已暂停':event.ai_status==='error'?'画面描述暂不可用':''}
function eventBoxList(event){
  const values=Array.isArray(event?.bboxes)&&event.bboxes.length?event.bboxes:(Array.isArray(event?.bbox)?[event.bbox]:[]);
  return values.filter(box=>Array.isArray(box)&&box.length===4&&box.every(value=>Number.isFinite(Number(value))));
}
function drawEventOverlay(image,canvas,event){
  if(!image?.naturalWidth||!image?.naturalHeight||!canvas)return;
  const stage=canvas.parentElement,width=stage.clientWidth,height=stage.clientHeight;
  if(width<=0||height<=0)return;
  const ratio=Math.max(1,window.devicePixelRatio||1);
  canvas.width=Math.max(1,Math.round(width*ratio));canvas.height=Math.max(1,Math.round(height*ratio));
  const context=canvas.getContext('2d');context.setTransform(ratio,0,0,ratio,0,0);context.clearRect(0,0,width,height);
  const sourceWidth=Number(event?.frame_width)||image.naturalWidth,sourceHeight=Number(event?.frame_height)||image.naturalHeight;
  const scale=Math.min(width/sourceWidth,height/sourceHeight),offsetX=(width-sourceWidth*scale)/2,offsetY=(height-sourceHeight*scale)/2;
  context.strokeStyle='#ff3b30';context.lineWidth=Math.max(2,Math.round(Math.min(width,height)/240));context.shadowColor='rgba(0,0,0,.8)';context.shadowBlur=3;
  for(const box of eventBoxList(event)){
    const [x1,y1,x2,y2]=box.map(Number),left=offsetX+x1*scale,top=offsetY+y1*scale,right=offsetX+x2*scale,bottom=offsetY+y2*scale;
    if(right<=left||bottom<=top||right<0||bottom<0||left>width||top>height)continue;
    context.strokeRect(Math.max(0,left),Math.max(0,top),Math.min(width,right)-Math.max(0,left),Math.min(height,bottom)-Math.max(0,top));
  }
  context.shadowBlur=0;
}
function renderEventOverlay(image,event){
  if(!image?.naturalWidth)return;
  const stage=image.closest('.event-thumb-stage,.event-image-stage');
  if(!stage)return;
  stage.style.aspectRatio=image.naturalWidth+' / '+image.naturalHeight;
  requestAnimationFrame(()=>drawEventOverlay(image,stage.querySelector('canvas'),event));
}
function bindEventOverlays(){
  const images=document.querySelectorAll?.('#eventRows .event-thumb')||[];
  images.forEach(image=>{
    if(typeof image.closest!=='function')return;
    const link=image.closest('[data-event-index]'),event=eventRecords?.[Number(link?.dataset.eventIndex)];
    if(!event)return;
    image.addEventListener('load',()=>renderEventOverlay(image,event),{once:true});
    if(image.complete)renderEventOverlay(image,event);
  });
}
function redrawEventOverlays(){
  const images=document.querySelectorAll?.('#eventRows .event-thumb')||[];
  images.forEach(image=>{
    if(typeof image.closest!=='function')return;
    const link=image.closest('[data-event-index]'),event=eventRecords?.[Number(link?.dataset.eventIndex)];
    if(event&&image.complete)drawEventOverlay(image,image.closest('.event-thumb-stage')?.querySelector('canvas'),event);
  });
}
function renderEventRecords(){
  if(eventRecords===null)return;
  const formatLabel=event=>event.event_type==='target_entered_zone'?'进入区域':event.event_type==='target_absent'?'目标缺失':'目标检测';const formatTarget=target=>({body:'人体',head:'人头',face:'人脸',hand:'人手',person:'人'}[target]||target||'未知');
  $('#eventRows').innerHTML=eventRecords.length?eventRecords.map((event,index)=>{
    const image=onvifEscape(eventImageUrl(event)),camera=onvifEscape(event.camera_name||event.camera_id||'未知设备');
    const confidence=event.event_type!=='target_absent'&&event.confidence!=null?Number(event.confidence):NaN;
    const title=event.ai_title||event.rule_name||formatLabel(event);
    return `<article class="event-card" data-event-id="${onvifEscape(event.id)}">
      <button type="button" class="event-image-link" data-event-index="${index}" aria-label="查看${camera}事件大图" aria-haspopup="dialog" aria-controls="eventImageDialog"><div class="event-thumb-stage"><img class="event-thumb" src="${image}" loading="lazy" alt="${camera}事件截图" onerror="this.onerror=null;this.closest('.event-image-link').classList.add('is-missing')"><canvas class="event-overlay" aria-hidden="true"></canvas><span class="event-image-unavailable">截图暂不可用</span></div></button>
      <div class="event-card-body">
        <div class="event-card-time">${onvifEscape(formatEventTimestamp(event))}</div>
        <div class="event-card-title"><span>${onvifEscape(title)}</span>${Number.isFinite(confidence)?`<span class="event-card-confidence" title="检测置信度" aria-label="检测置信度 ${Math.round(confidence*100)}%">${Math.round(confidence*100)}%</span>`:''}</div>
        <p class="event-card-ai-status" role="status">${eventAiStatus(event)}</p>
        <div class="event-card-meta"><span><strong>设备</strong> ${camera}</span><span><strong>目标</strong> ${onvifEscape(formatTarget(event.target_type))}</span></div>
        ${event.rule_name?`<p class="event-card-rule">规则 · ${onvifEscape(event.rule_name)}</p>`:''}
      </div>
    </article>`;
  }).join(''):'<div class="event-empty">当前筛选没有事件。可选择其他日期，或点击“查看全天”“全部日期”。</div>';
  bindEventOverlays();
}
let eventImageVersion=0,eventImageBackdropDown=false;
function openEventImage(index){
  const event=eventRecords?.[index];if(!event)return;
  const dialog=$('#eventImageDialog'),stage=$('#eventImageStage'),status=$('#eventImageStatus'),image=document.createElement('img'),canvas=document.createElement('canvas'),version=++eventImageVersion;
  dialog.dataset.eventId=event.id;
  $('#eventImageTitle').textContent=event.ai_title||event.rule_name||'事件截图';
  $('#eventImageDescription').textContent=(event.camera_name||event.camera_id||'未知设备')+' · '+formatEventTimestamp(event);
  image.id='eventImageFull';image.className='event-image-full';image.alt=(event.camera_name||event.camera_id||'设备')+'事件大图';image.hidden=true;image.decoding='async';canvas.className='event-image-overlay';
  stage.style.aspectRatio='16 / 9';status.hidden=false;status.textContent='正在加载截图…';status.dataset.error='false';stage.setAttribute('aria-busy','true');stage.replaceChildren(image,canvas,status);
  image.onload=()=>{if(version!==eventImageVersion||!dialog.open)return;renderEventOverlay(image,event);image.hidden=false;status.hidden=true;stage.setAttribute('aria-busy','false');renderEventOverlay(image,event)};
  image.onerror=()=>{if(version!==eventImageVersion||!dialog.open)return;status.textContent='截图暂不可用，请关闭后重试。';status.dataset.error='true';stage.setAttribute('aria-busy','false')};
  if(!dialog.open)dialog.showModal();
  image.src=eventImageUrl(event);
}
function closeEventImage(){const dialog=$('#eventImageDialog');if(dialog.open)dialog.close()}
function eventImageOutside(event){const rect=$('#eventImageDialog').getBoundingClientRect();return event.clientX<rect.left||event.clientX>rect.right||event.clientY<rect.top||event.clientY>rect.bottom}
function bindEventImageViewer(){
  $('#eventRows').addEventListener('click',event=>{const button=event.target.closest('button[data-event-index]');if(button)openEventImage(Number(button.dataset.eventIndex))});
  const dialog=$('#eventImageDialog');
  dialog.addEventListener('pointerdown',event=>{eventImageBackdropDown=event.target===dialog&&eventImageOutside(event)});
  dialog.addEventListener('click',event=>{if(eventImageBackdropDown&&event.target===dialog&&eventImageOutside(event))closeEventImage();eventImageBackdropDown=false});
  dialog.addEventListener('close',()=>{if(dialog.open)return;eventImageVersion++;eventImageBackdropDown=false;const image=$('#eventImageFull');if(image){image.onload=image.onerror=null;image.removeAttribute('src');image.remove()}const overlay=$('#eventImageStage .event-image-overlay');if(overlay)overlay.remove();$('#eventImageStatus').textContent='';$('#eventImageStage').setAttribute('aria-busy','false')});
}
function renderEventPagination(){
  const count=eventRecords?.length||0,start=eventPageIndex*EVENT_PAGE_SIZE+1,end=start+count-1;
  $('#eventResultsCount').textContent='匹配 '+eventTotal.toLocaleString()+' 条事件';$('#eventResultsRange').textContent=eventRangeDescription();
  $('#eventPageInfo').textContent='第 '+(eventPageIndex+1)+' 页 · '+(count?'显示 '+start+'—'+end+' 条':'本页无记录')+' · 每页 '+EVENT_PAGE_SIZE+' 条';
  $('#eventPreviousPage').disabled=eventBusy||eventPageIndex===0;$('#eventNextPage').disabled=eventBusy||!eventHasMore;
  $('#eventClearRange').classList.toggle('hidden',eventAllDates||(!$('#eventStartTime').value&&!$('#eventEndTime').value));
}
function renderEventSummary(summary){
  const total=Number(summary.total)||0,oldest=summary.oldest==null?null:formatEventTimestamp({created:summary.oldest}),newest=summary.newest==null?null:formatEventTimestamp({created:summary.newest});
  $('#eventStorageSummary').textContent='设备已保存 '+total.toLocaleString()+' 条 · 截图占用 '+formatStorageBytes(summary.event_bytes)+' · 保留 '+summary.retention_days+' 天 / 容量 '+summary.max_event_storage_mb+' MB，达到任一条件会清理最旧事件。'+(oldest?' 最早 '+oldest+'，最新 '+newest+'。':'');
}
function setEventBusy(busy){eventBusy=busy;document.querySelector('.event-results').setAttribute('aria-busy',String(busy));$('#eventApply').textContent=busy?'正在读取…':'应用筛选';$('#eventPreviousPage').disabled=busy||eventRecords===null||eventPageIndex===0;$('#eventNextPage').disabled=busy||eventRecords===null||!eventHasMore}
async function loadEvents(options={}){
  const version=++eventListVersion;eventAbort?.abort();const controller=eventAbort=new AbortController();setEventBusy(true);$('#eventFilterMessage').textContent='';$('#eventFilterMessage').dataset.error='false';
  if(eventRecords===null)$('#eventRows').innerHTML=Array.from({length:6},()=>'<div class="event-card-skeleton" aria-hidden="true"></div>').join('');
  try{
    const settings=await api('/api/settings',{signal:controller.signal});if(version!==eventListVersion)return;
    const timezoneChanged=settings.timezone!==eventTimezone;applyEventTimezone(settings.timezone||'Asia/Shanghai',false);
    if(!eventDayInitialized){$('#eventDate').value=eventDateKey();eventDayInitialized=true}setEventDateControls();
    const query=eventFilterQuery(),filterKey=eventTimezone+'|'+query.toString();updateEventExports(query);
    const page=(options.page!==undefined&&(options.forcePage||(!timezoneChanged&&filterKey===eventFilterKey)))?options.page:0;
    // Offset paging lets the timeline jump straight to the page that holds a
    // time slot, instead of walking every page from the newest event.
    query.set('limit',String(EVENT_PAGE_SIZE));query.set('offset',String(page*EVENT_PAGE_SIZE));
    const timelineQuery=eventCategoryQuery();timelineQuery.set('date',$('#eventDate').value||eventDateKey());
    eventTimelineDrag=null;$('#eventTimelineTrack').setAttribute('aria-disabled','true');$('#eventTimelineCursor').classList.add('hidden');$('#eventTimelineMessage').textContent='正在读取当天事件分布…';$('#eventTimelineMessage').dataset.error='false';
    const [pageResult,timelineResult,summaryResult]=await Promise.allSettled([api('/api/events/page?'+query.toString(),{signal:controller.signal}),api('/api/events/timeline?'+timelineQuery.toString(),{signal:controller.signal}),api('/api/events/summary',{signal:controller.signal})]);
    if(version!==eventListVersion)return;
    if(pageResult.status==='rejected')throw pageResult.reason;
    const data=pageResult.value;eventRecords=data.items||[];eventTotal=Number(data.total)||0;eventPageIndex=page;eventFilterKey=filterKey;eventHasMore=Boolean(data.has_more);
    renderEventRecords();updateEventExports(eventFilterQuery());renderEventPagination();
    if(summaryResult.status==='fulfilled')renderEventSummary(summaryResult.value);else $('#eventStorageSummary').textContent='总存储数量暂时无法读取，当前筛选结果不受影响。';
    if(timelineResult.status==='fulfilled'){eventTimelineData=timelineResult.value;eventTimelineReadAt=Date.now();eventTimelineKeyboard=0;renderEventTimeline()}
    else{eventTimelineData=null;$('#eventTimelineBars').innerHTML='';$('#eventTimelineLabels').innerHTML='';$('#eventTimelineSelection').classList.add('hidden');$('#eventTimelineCursor').classList.add('hidden');$('#eventTimelineHover').textContent='时间轴暂不可用';$('#eventTimelineCount').textContent='';$('#eventTimelineMessage').textContent='时间轴读取失败，可使用上方日期时间筛选。';$('#eventTimelineMessage').dataset.error='true'}
    if(options.locate)locateEventCards(options.locate);
    else if(options.scroll)$('#eventResultsHeading').scrollIntoView({behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'});
  }catch(error){if(version!==eventListVersion||error?.name==='AbortError')return;eventRecords=null;eventHasMore=false;$('#eventFilterMessage').textContent=error.message||'事件读取失败，请重试。';$('#eventFilterMessage').dataset.error='true';$('#eventRows').innerHTML='<div class="event-grid-empty event-grid-error">无法显示当前筛选结果，请调整条件或重新应用筛选。</div>';$('#eventResultsCount').textContent='事件读取失败';$('#eventPageInfo').textContent='';eventTimelineData=null;$('#eventTimelineTrack').setAttribute('aria-disabled','true');$('#eventTimelineBars').innerHTML='';$('#eventTimelineLabels').innerHTML='';$('#eventTimelineSelection').classList.add('hidden');$('#eventTimelineCursor').classList.add('hidden');$('#eventTimelineMessage').textContent='请调整筛选条件后重新读取时间轴。';$('#eventTimelineHover').textContent='时间轴暂不可用'}
  finally{if(version===eventListVersion)setEventBusy(false)}
}
function changeEventPage(direction){if(eventBusy)return;const next=eventPageIndex+direction;if(next<0||(direction>0&&!eventHasMore))return;return loadEvents({page:next,scroll:true})}
function eventTimelineBounds(){
  if(!eventTimelineData)return null;const data=eventTimelineData,now=Number(data.now)+(Date.now()-eventTimelineReadAt)/1000;
  const today=eventDateKey(now*1000)===data.date,end=today?Math.min(data.end,Math.max(data.start+1,now)):data.end;
  return {start:Number(data.start),end:Number(end),today};
}
function visibleEventBuckets(){const bounds=eventTimelineBounds();return bounds?(eventTimelineData.buckets||[]).filter(bucket=>bucket.start<bounds.end&&bucket.end>bounds.start):[]}
function eventTimelineBucketAt(fraction){const buckets=visibleEventBuckets(),bounds=eventTimelineBounds();if(!buckets.length||!bounds)return -1;const time=bounds.start+Math.max(0,Math.min(1,fraction))*(bounds.end-bounds.start);let index=buckets.findIndex(bucket=>time<bucket.end);return index<0?buckets.length-1:index}
function eventTimelineBucketFromPointer(event){const rect=$('#eventTimelineTrack').getBoundingClientRect();return eventTimelineBucketAt((event.clientY-rect.top)/Math.max(1,rect.height))}
function eventTimelineRangeFor(first,last){const buckets=visibleEventBuckets(),bounds=eventTimelineBounds();if(!buckets.length||!bounds)return null;const a=buckets[Math.max(0,Math.min(first,last))],b=buckets[Math.min(buckets.length-1,Math.max(first,last))];return {date:eventTimelineData.date,start:a.start,end:Math.min(b.end,bounds.end),count:buckets.slice(Math.min(first,last),Math.max(first,last)+1).reduce((total,bucket)=>total+Number(bucket.count||0),0)}}
function paintEventTimelineSelection(range){const bounds=eventTimelineBounds(),node=$('#eventTimelineSelection');if(!range||!bounds||range.date!==eventTimelineData.date){node.classList.add('hidden');return}const span=bounds.end-bounds.start;node.style.top=(Math.max(0,range.start-bounds.start)/span*100)+'%';node.style.height=(Math.max(0,Math.min(bounds.end,range.end)-Math.max(bounds.start,range.start))/span*100)+'%';node.classList.remove('hidden')}
function showEventTimelineHover(index){
  const buckets=visibleEventBuckets(),bounds=eventTimelineBounds();if(index<0||!buckets[index]||!bounds)return;eventTimelineKeyboard=index;
  const range=eventTimelineRangeFor(eventTimelineDrag?.first??index,index);if(!range)return;
  $('#eventTimelineHover').textContent=eventClock(range.start)+' — '+(range.end===eventTimelineData.end?'24:00':eventClock(range.end))+'\n'+range.count.toLocaleString()+' 条事件';
  const track=$('#eventTimelineTrack');track.setAttribute('aria-valuenow',String(index));track.setAttribute('aria-valuetext',$('#eventTimelineHover').textContent.replace('\n','，'));
  const cursor=$('#eventTimelineCursor');cursor.style.top=((buckets[index].start-bounds.start)/(bounds.end-bounds.start)*100)+'%';cursor.classList.remove('hidden');
  if(eventTimelineDrag)paintEventTimelineSelection(range);
}
function renderEventTimeline(){
  const data=eventTimelineData,bounds=eventTimelineBounds();if(!data||!bounds)return;const buckets=visibleEventBuckets(),span=bounds.end-bounds.start,max=Math.max(1,...buckets.map(bucket=>Number(bucket.count)||0));
  $('#eventTimelineTitle').textContent=bounds.today?'今日时间轴':'当日时间轴';$('#eventTimelineDate').textContent=data.date;$('#eventTimelineCount').textContent=Number(data.total||0).toLocaleString()+' 条'+(bounds.today?' · 截至 '+eventClock(bounds.end):'');
  const track=$('#eventTimelineTrack');track.setAttribute('aria-disabled',String(!buckets.length));track.setAttribute('aria-valuemax',String(Math.max(0,buckets.length-1)));track.setAttribute('aria-valuenow','0');track.setAttribute('aria-valuetext',buckets.length?'00:00，方向键移动，回车定位':'没有可定位的时间');
  $('#eventTimelineBars').innerHTML=buckets.map(bucket=>'<span data-count="'+Number(bucket.count||0)+'" style="top:'+((bucket.start-bounds.start)/span*100)+'%;height:'+((Math.min(bucket.end,bounds.end)-bucket.start)/span*100)+'%;width:'+(bucket.count?Math.max(8,Number(bucket.count)/max*100):2)+'%"></span>').join('');
  const ticks=[{time:bounds.start,label:eventClock(bounds.start)}],step=span>12*3600?3*3600:span>6*3600?2*3600:3600;
  for(let time=bounds.start+step;time<bounds.end-span*.04;time+=step)ticks.push({time,label:eventClock(time)});
  ticks.push({time:bounds.end,label:bounds.today?'现在':data.end===bounds.end?'24:00':eventClock(bounds.end)});
  $('#eventTimelineLabels').innerHTML=ticks.map(tick=>'<span style="top:'+((tick.time-bounds.start)/span*100)+'%">'+onvifEscape(tick.label)+'</span>').join('');
  $('#eventTimelineMessage').textContent=data.total?'':'当天没有匹配事件，可选择其他日期或设备。';$('#eventTimelineMessage').dataset.error='false';
  $('#eventTimelineHover').textContent=eventTimelineFocus?'已定位 '+eventClock(eventTimelineFocus.start)+' — '+(eventTimelineFocus.end===data.end?'24:00':eventClock(eventTimelineFocus.end)):'移动鼠标查看时段';$('#eventTimelineCursor').classList.add('hidden');paintEventTimelineSelection(eventTimelineFocus);
}
function locateEventCards(range){
  const cards=[...(document.querySelectorAll?.('#eventRows .event-card')||[])];
  cards.forEach(card=>card.classList.remove('is-located'));
  if(!range||!cards.length)return;
  let target=null;
  eventRecords.forEach((event,index)=>{const stamp=Number(event.created);if(Number.isFinite(stamp)&&stamp>=range.start&&stamp<range.end){cards[index]?.classList.add('is-located');target=target||cards[index]}});
  // An empty slot still needs a visible anchor: use the newest event before it.
  if(!target){const index=eventRecords.findIndex(event=>Number(event.created)<range.start);target=index>=0?cards[index]:cards[0]}
  target?.scrollIntoView({behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'center'});
}
function locateEventTimeline(first,last){
  const range=eventTimelineRangeFor(first,last);if(!range)return;
  // Locating keeps the whole day listed, so the events around the chosen slot
  // stay visible; only the page and scroll position move to that time.
  eventTimelineFocus=range;eventAllDates=false;eventDayInitialized=true;$('#eventDate').value=range.date;$('#eventStartTime').value='';$('#eventEndTime').value='';setEventDateControls();paintEventTimelineSelection(range);
  const newer=visibleEventBuckets().filter(bucket=>bucket.start>=range.end).reduce((total,bucket)=>total+Number(bucket.count||0),0);
  // Never jump past the last page when the histogram and the list disagree.
  const lastPage=Math.max(0,Math.ceil((Number(eventTimelineData.total)||0)/EVENT_PAGE_SIZE)-1);
  return loadEvents({page:Math.min(Math.floor(newer/EVENT_PAGE_SIZE),lastPage),forcePage:true,locate:range});
}
function bindEventTimeline(){
  const track=$('#eventTimelineTrack');
  track.addEventListener('pointermove',event=>{if(track.getAttribute('aria-disabled')==='true')return;showEventTimelineHover(eventTimelineBucketFromPointer(event))});
  track.addEventListener('pointerleave',()=>{if(eventTimelineDrag)return;$('#eventTimelineCursor').classList.add('hidden')});
  track.addEventListener('pointerdown',event=>{if(event.button!==0||track.getAttribute('aria-disabled')==='true')return;event.preventDefault();const index=eventTimelineBucketFromPointer(event);if(index<0)return;track.focus({preventScroll:true});track.setPointerCapture(event.pointerId);eventTimelineDrag={first:index,pointerId:event.pointerId};showEventTimelineHover(index)});
  track.addEventListener('pointerup',event=>{if(!eventTimelineDrag||eventTimelineDrag.pointerId!==event.pointerId)return;const first=eventTimelineDrag.first,last=eventTimelineBucketFromPointer(event);eventTimelineDrag=null;if(track.hasPointerCapture(event.pointerId))track.releasePointerCapture(event.pointerId);locateEventTimeline(first,last)});
  track.addEventListener('pointercancel',()=>{eventTimelineDrag=null;paintEventTimelineSelection(eventTimelineFocus)});
  track.addEventListener('keydown',event=>{if(track.getAttribute('aria-disabled')==='true')return;const buckets=visibleEventBuckets();let index=eventTimelineKeyboard;if(['ArrowDown','ArrowRight'].includes(event.key))index++;else if(['ArrowUp','ArrowLeft'].includes(event.key))index--;else if(event.key==='PageDown')index+=12;else if(event.key==='PageUp')index-=12;else if(event.key==='Home')index=0;else if(event.key==='End')index=buckets.length-1;else if(['Enter',' '].includes(event.key)){event.preventDefault();locateEventTimeline(index,index);return}else if(event.key==='Escape'){eventTimelineDrag=null;paintEventTimelineSelection(eventTimelineFocus);return}else return;event.preventDefault();showEventTimelineHover(Math.max(0,Math.min(buckets.length-1,index)))});
}
async function refreshEventTimeline(){
  if(!$('#events').classList.contains('active')||!eventTimelineData||eventTimelineDrag||eventBusy)return;
  const version=eventListVersion,date=eventTimelineData.date,query=eventCategoryQuery();query.set('date',date);
  try{const data=await api('/api/events/timeline?'+query.toString());if(version!==eventListVersion||eventTimelineDrag||eventBusy)return;eventTimelineData=data;eventTimelineReadAt=Date.now();renderEventTimeline()}catch{if(version===eventListVersion)$('#eventTimelineMessage').textContent='时间轴更新暂未成功，保留上次分布；应用筛选可重试。'}
}
populateTimezoneOptions();applyEventTimezone(eventTimezone);bindEventTimeline();bindEventImageViewer();
setInterval(refreshEventTimeline,60000);
let onvifStatusLoading=false;
async function loadOnvifStatus(){
  if(onvifStatusLoading)return;
  onvifStatusLoading=true;
  try{
    const [settingsResult,eventResult,systemResult]=await Promise.allSettled([api('/api/settings'),api('/api/onvif/events'),api('/api/system/status')]);
    const settings=settingsResult.status==='fulfilled'?settingsResult.value:{};
    let address;try{address=new URL(settings.base_url||location.origin,location.origin)}catch{address=new URL(location.origin)}
    $('#onvifGatewayHost').textContent=address.hostname;
    $('#onvifGatewayPort').textContent=address.port||(address.protocol==='https:'?'443':'80');
    $('#onvifGatewayUrl').textContent=address.href.replace(/\/$/,'')+'/onvif/device_service';
    if(eventResult.status==='fulfilled'){
      const status=eventResult.value,subscriptions=status.subscriptions||[],active=status.active||[];
      $('#onvifServiceDot').className='status-dot ok';$('#onvifServiceState').textContent='ONVIF 事件服务可连接';
      $('#onvifStatusDetail').textContent=`PullPoint 订阅 ${subscriptions.length} 个 · 规则传感器 ${(status.rules||active).length} 个 · 已触发 ${active.length} 个`;
      const sensors=status.rules||active;
      $('#onvifEventState').innerHTML=sensors.length?sensors.map(x=>{const cameraName=x.camera_name||cameras.find(c=>c.id===x.camera_id)?.name||x.camera_id,state=x.enabled===false?'已停用':x.inside?'已触发':'未触发';return `<div class="device-item"><div><b>${onvifEscape(x.rule_name||x.rule_id)}</b><div class="device-sub">${onvifEscape(cameraName)} · ${(x.target_labels||[]).map(label=>onvifEscape(labelsCatalog.find(v=>v.id===label)?.name||label)).join('、')}</div></div><span class="status"><span class="status-dot ${x.inside?'ok':''}"></span>${state}</span></div>`}).join(''):'<div class="empty">尚未配置规则，请先在规则配置中创建</div>';
    }else{
      $('#onvifServiceDot').className='status-dot bad';$('#onvifServiceState').textContent='ONVIF 状态读取失败';
      $('#onvifStatusDetail').textContent=eventResult.reason?.message||'请检查连接后重试';
      $('#onvifEventState').innerHTML='<div class="empty">暂时无法读取规则事件状态</div>';
    }
    const runtime=systemResult.status==='fulfilled'?systemResult.value:null,output=runtime?.system?.rtsp_output;
    if(output){
      const names={running:'运行中',starting:'启动中',waiting:'等待视频',retrying:'正在重连',stopped:'已停止',error:'输出异常'},streams=Object.entries(output.streams||{}),ready=streams.filter(([,state])=>state==='running').length;
      const allReady=output.status==='running'&&ready===streams.length;
      $('#onvifRtspPort').textContent=output.port||'—';
      $('#onvifRtspDot').className='status-dot '+(allReady?'ok':output.status==='error'?'bad':'');
      $('#onvifRtspState').textContent='RTSP 视频服务'+(names[output.status]||output.status||'状态未知');
      $('#onvifRtspDetail').textContent=output.error||`${ready} / ${streams.length} 路视频输出就绪 · H.264 / AAC`;
      const cameraInfo=runtime.cameras||[];
      $('#onvifStreamState').innerHTML=streams.map(([id,state])=>{const camera=cameraInfo.find(c=>c.id===id);return `<div class="onvif-output-row"><strong>${onvifEscape(camera?.name||id)}</strong><span class="status" title="${onvifEscape(camera?.rtsp_output_error||'')}"><span class="status-dot ${state==='running'?'ok':state==='error'?'bad':''}"></span>${onvifEscape(names[state]||state)}</span></div>`}).join('');
    }else{
      $('#onvifRtspDot').className='status-dot bad';$('#onvifRtspState').textContent=runtime?'RTSP 视频服务未启动':'视频状态读取失败';
      $('#onvifRtspDetail').textContent=systemResult.reason?.message||'请检查服务运行状态后重试';
      $('#onvifRtspPort').textContent='—';$('#onvifStreamState').innerHTML='';
    }
  }finally{onvifStatusLoading=false}
}
let systemSettingsLoaded=false,currentAccountUsername='',preferencesSaving=false,accountSaving=false;
function setSettingsMessage(id,text,error=false){const node=$(id);node.textContent=text;node.dataset.error=String(error)}
function updateRetentionHelp(){const settings=window.currentSystemPreferences;if(settings)$('#retentionHelp').textContent='事件记录与对应图片一起清理；容量上限 '+settings.max_event_storage_mb+' MB，达到上限时优先覆盖最旧事件。'}
function networkScopeLabel(scope){return {global:'公网/全局',private:'局域网',link_local:'链路本地'}[scope]||scope}
function renderNetworkAddresses(data){
  const interfaces=data?.interfaces||[];
  $('#networkAddresses').innerHTML=interfaces.length?interfaces.map(item=>{const rows=[...(item.ipv4||[]).map(address=>({kind:'IPv4',...address})),...(item.ipv6||[]).map(address=>({kind:'IPv6',...address}))];return `<article class="network-interface"><div class="network-interface-head"><strong class="network-interface-name">${onvifEscape(item.name)}</strong><span class="network-interface-state">${item.is_up?'已启用':'未启用'}</span></div>${rows.map(address=>`<div class="network-address-row"><span class="network-address-kind">${address.kind}：</span><span class="network-address-value" title="${onvifEscape(address.address)}">${onvifEscape(address.address)} <small>· ${onvifEscape(networkScopeLabel(address.scope))}</small></span></div>`).join('')}</article>`}).join(''):'<div class="network-empty">没有发现可显示的 IPv4 或 IPv6 地址。</div>';
}
async function loadNetworkStatus(){const button=$('#refreshNetworkButton');if(button?.disabled)return;if(button){button.disabled=true;button.textContent='读取中…'}try{renderNetworkAddresses(await api('/api/network/status'))}catch(error){$('#networkAddresses').innerHTML='<div class="network-empty">网络地址读取失败：'+onvifEscape(error.message)+'</div>'}finally{if(button){button.disabled=false;button.textContent='刷新地址'}}}
function remoteAddressOptions(network,version,selected){const values=version===4?(network?.ipv4||[]):(network?.ipv6||[]);const options=[['','自动检测公网地址']];for(const value of values)options.push([value,value]);if(selected&&!values.includes(selected))options.push([selected,selected+'（已保存）']);return options.map(([value,label])=>`<option value="${onvifEscape(value)}" ${value===selected?'selected':''}>${onvifEscape(label)}</option>`).join('')}
function renderRemoteAccess(remote,network=window.networkSnapshot){
  const config=remote||{},select=$('#remoteAccessProvider'),providers=config.providers||{},supported=new Set(config.supported_providers||['cloudflare','dnspod','alidns','tencentcloud','baiducloud','huaweicloud']);if(Object.keys(providers).length){select.innerHTML=Object.entries(providers).filter(([id])=>supported.has(id)).map(([id,name])=>`<option value="${onvifEscape(id)}">${onvifEscape(name)}</option>`).join('')};$('#remoteAccessEnabled').checked=!!config.enabled;select.value=config.provider||'cloudflare';$('#remoteAccessHostname').value=config.hostname||'';$('#remoteAccessIpv4').innerHTML=remoteAddressOptions(network,4,config.ipv4_address||'');$('#remoteAccessIpv6').innerHTML=remoteAddressOptions(network,6,config.ipv6_address||'');$('#remoteAccessInterval').value=String(config.interval_seconds||300);updateRemoteAccessProvider();updateRemoteAccessForm();
  const status=config.status||{};const node=$('#remoteAccessStatus');node.className='remote-access-status '+(status.state==='ok'?'ok':status.state==='error'?'error':'');if(!config.enabled){node.textContent='远程访问未启用。'}else if(status.state==='updating'){node.textContent='正在检查地址并更新 DNS 记录…'}else if(status.state==='ok'){const changed=(status.changed||[]).join('、'),same=(status.unchanged||[]).join('、');node.textContent='最近检查：'+formatEventTimestamp({created:status.last_update})+' · '+(changed?'已更新 '+changed+' 记录。':same?'地址未变化（'+same+'），未提交 DNS 更新。':'没有可上报地址。')}else if(status.state==='error'){node.textContent='更新失败：'+(status.last_error||'请检查域名和凭据。')}else{node.textContent=config.credential_configured?'已配置，每 5 分钟检查一次。':'尚未配置 DNS 凭据。'}
}
function updateRemoteAccessProvider(){const provider=$('#remoteAccessProvider').value;const dnsPod=provider==='dnspod',ali=provider==='alidns',cloud=provider==='cloudflare',tencent=provider==='tencentcloud',baidu=provider==='baiducloud',huawei=provider==='huaweicloud';$('#remoteAccessKeyIdLabel').textContent=cloud?'API Token':dnsPod?'Token ID':tencent?'SecretId':baidu?'Access Key ID':huawei?'Access Key ID':'Access Key ID';$('#remoteAccessKeySecretLabel').textContent=cloud?'备用 Secret（可选）':dnsPod?'Token':tencent?'SecretKey':baidu?'Secret Key':huawei?'Secret Key':'Access Key Secret';$('#remoteAccessCredentialHelp').textContent=ali?'填写阿里云 AccessKey ID 和 AccessKey Secret。':tencent?'填写腾讯云 SecretId 和 SecretKey。':baidu?'填写百度云 Access Key 和 Secret Key。':huawei?'填写华为云 Access Key 和 Secret Key。':dnsPod?'填写 DNSPod Token ID 和 Token。':'填写 Cloudflare API Token；仅需要目标 Zone 的 DNS 编辑权限。'}
function updateRemoteAccessForm(){const enabled=$('#remoteAccessEnabled').checked;['#remoteAccessProvider','#remoteAccessInterval','#remoteAccessHostname','#remoteAccessIpv4','#remoteAccessIpv6','#remoteAccessKeyId','#remoteAccessKeySecret'].forEach(selector=>$(selector).disabled=!enabled)}
async function saveRemoteAccess(event){event.preventDefault();if(!systemSettingsLoaded||preferencesSaving)return;const button=$('#remoteAccessSaveButton');button.disabled=true;$('#remoteAccessMessage').textContent='正在保存…';$('#remoteAccessMessage').dataset.error='false';try{const body={enabled:$('#remoteAccessEnabled').checked,provider:$('#remoteAccessProvider').value,hostname:$('#remoteAccessHostname').value.trim(),ipv4:!!$('#remoteAccessIpv4').value,ipv6:!!$('#remoteAccessIpv6').value,ipv4_address:$('#remoteAccessIpv4').value,ipv6_address:$('#remoteAccessIpv6').value,access_key_id:$('#remoteAccessKeyId').value,access_key_secret:$('#remoteAccessKeySecret').value,interval_seconds:Number($('#remoteAccessInterval').value)};const remote=await api('/api/remote-access',{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});$('#remoteAccessKeyId').value='';$('#remoteAccessKeySecret').value='';renderRemoteAccess(remote);$('#remoteAccessMessage').textContent='远程访问设置已保存。';}catch(error){$('#remoteAccessMessage').textContent='保存失败：'+error.message;$('#remoteAccessMessage').dataset.error='true'}finally{button.disabled=false}}
async function updateRemoteAccessNow(){const button=$('#remoteAccessUpdateButton');if(button.disabled)return;button.disabled=true;button.textContent='正在更新…';try{const remote=await api('/api/remote-access/update',{method:'POST'});renderRemoteAccess(remote);$('#remoteAccessMessage').textContent=remote.status?.state==='disabled'?'请先启用远程访问。':'已执行一次 DNS 更新。';$('#remoteAccessMessage').dataset.error=String(remote.status?.state==='error')}catch(error){$('#remoteAccessMessage').textContent='更新失败：'+error.message;$('#remoteAccessMessage').dataset.error='true'}finally{button.disabled=false;button.textContent='立即更新'}}
function formatStorageBytes(value){const bytes=Math.max(0,Number(value)||0);if(bytes<1024)return bytes+' B';const units=['KB','MB','GB','TB'];let n=bytes/1024,index=0;while(n>=1024&&index<units.length-1){n/=1024;index++}return n.toFixed(n>=100?0:n>=10?1:2)+' '+units[index]}
function renderStorageStats(stats){const garbage=Number(stats.garbage_bytes||0);$('#storageStats').innerHTML=`<div class="storage-card-stat"><strong>${formatStorageBytes(stats.events_bytes)}</strong><span>事件截图 · ${stats.events_files||0} 个文件</span></div><div class="storage-card-stat"><strong>${formatStorageBytes(stats.data_bytes)}</strong><span>数据目录总计</span></div><div class="storage-card-stat"><strong>${garbage?formatStorageBytes(garbage):'无'}</strong><span>可清理垃圾 · ${stats.garbage_files||0} 个</span></div>`}
async function loadStorageStatus(){try{renderStorageStats(await api('/api/storage/status'))}catch(error){$('#storageStats').innerHTML='<div class="storage-card-stat"><strong>读取失败</strong><span>请稍后重试</span></div>';$('#storageMessage').textContent='文件占用读取失败：'+error.message;$('#storageMessage').dataset.error='true'}}
async function cleanupStorage(){const button=$('#cleanupStorageButton');if(button.disabled)return;if(!confirm('仅清理应用识别出的临时文件和孤儿事件截图，不会删除当前事件、账号或数据库。继续吗？'))return;button.disabled=true;button.textContent='正在清理…';try{const result=await api('/api/storage/cleanup');$('#storageMessage').textContent=result.deleted_files?`已清理 ${result.deleted_files} 个文件，释放 ${formatStorageBytes(result.deleted_bytes)}。`:'没有发现可清理的垃圾文件。';$('#storageMessage').dataset.error='false';await loadStorageStatus()}catch(error){$('#storageMessage').textContent='清理失败：'+error.message;$('#storageMessage').dataset.error='true'}finally{button.disabled=false;button.textContent='清理垃圾文件'}}
let largeModelSettings=null,largeModelLoaded=false,largeModelSaving=false;
function updateLargeModelPromptCount(){const input=$('#largeModelPrompt');$('#largeModelPromptCount').textContent=Array.from(input.value).length+' / 4096 字'}
function renderLargeModelStatus(status){
  if(!largeModelSettings)return;
  let message=!largeModelSettings.enabled?'大模型识别已关闭。':!status?.available?'模型未安装或运行环境不可用。':status.environment_enabled===false?'运行环境已禁用大模型识别。':status.active_event_id?'正在识别事件截图…':'已开启，等待事件或下一次识别时间。';
  if(status?.last_duration_ms!=null)message+=' 最近一次耗时 '+(status.last_duration_ms/1000).toFixed(1)+' 秒。';
  $('#largeModelStatus').textContent=message;
}
function renderLargeModelSettings(config){
  largeModelSettings=config;$('#largeModelEnabled').checked=!!config.enabled;
  $('#largeModelInterval').value=String(config.min_interval_seconds);$('#largeModelPrompt').value=config.prompt;
  updateLargeModelPromptCount();renderLargeModelStatus(config.status);
}
async function loadLargeModelSettings(){
  if(largeModelSaving)return;largeModelLoaded=false;
  const controls=[...document.querySelectorAll('#largeModelForm input,#largeModelForm textarea,#largeModelForm button')];controls.forEach(node=>node.disabled=true);
  try{renderLargeModelSettings(await api('/api/large-model'));largeModelLoaded=true;setSettingsMessage('#largeModelMessage','')}
  catch(error){setSettingsMessage('#largeModelMessage','设置读取失败：'+error.message,true)}
  finally{controls.forEach(node=>node.disabled=!largeModelLoaded)}
}
function resetLargeModelPrompt(){
  if(!largeModelLoaded||largeModelSaving)return;$('#largeModelPrompt').value=largeModelSettings.default_prompt;updateLargeModelPromptCount();
  setSettingsMessage('#largeModelMessage','已填入默认提示词，保存后生效。');
}
async function saveLargeModelSettings(event){
  event.preventDefault();if(!largeModelLoaded||largeModelSaving)return;
  const interval=Number($('#largeModelInterval').value),prompt=$('#largeModelPrompt').value.trim();
  if(!Number.isInteger(interval)||interval<0||interval>86400||$('#largeModelInterval').value===''){setSettingsMessage('#largeModelMessage','最小检测间隔请输入 0–86400 的整数秒数。',true);return}
  if(!prompt){setSettingsMessage('#largeModelMessage','请输入提示词。',true);return}
  const controls=[...document.querySelectorAll('#largeModelForm input,#largeModelForm textarea,#largeModelForm button')];
  largeModelSaving=true;controls.forEach(node=>node.disabled=true);$('#largeModelSave').textContent='正在保存…';
  try{
    const config=await api('/api/large-model',{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({enabled:$('#largeModelEnabled').checked,min_interval_seconds:interval,prompt})});
    renderLargeModelSettings(config);setSettingsMessage('#largeModelMessage','大模型设置已保存，重启后仍然有效。');
  }catch(error){setSettingsMessage('#largeModelMessage','保存失败：'+error.message,true)}
  finally{largeModelSaving=false;controls.forEach(node=>node.disabled=false);$('#largeModelSave').textContent='保存大模型设置'}
}
async function loadSystem(){
  systemSettingsLoaded=false;const controls=[...document.querySelectorAll('#systemPreferencesForm input,#systemPreferencesForm select,#systemPreferencesForm button,#accountSettingsForm input,#accountSettingsForm button,#remoteAccessForm input,#remoteAccessForm select,#remoteAccessForm button')];controls.forEach(node=>node.disabled=true);
  try{
    const [settings,account,network]=await Promise.all([api('/api/settings'),api('/api/auth/account'),api('/api/network/status'),loadMetrics(),loadLargeModelSettings()]);loadStorageStatus();
    window.currentSystemPreferences=settings;window.networkSnapshot=network;populateTimezoneOptions(settings.timezone||'Asia/Shanghai');applyEventTimezone(settings.timezone||'Asia/Shanghai');renderNetworkAddresses(network);renderRemoteAccess(settings.remote_access,network);
    const resolution=document.querySelector('[name="previewResolution"][value="'+settings.preview_resolution+'"]');if(resolution)resolution.checked=true;
    $('#retentionDays').value=String(settings.retention_days);$('#allowSoftwareFallback').checked=!!settings.allow_software_fallback;currentAccountUsername=account.username;$('#accountUsername').value=account.username;
    $('#accountCurrentPassword').value='';$('#accountNewPassword').value='';$('#accountConfirmPassword').value='';systemSettingsLoaded=true;updateRetentionHelp();
    setSettingsMessage('#systemSettingsMsg','');setSettingsMessage('#accountSettingsMsg','');
  }catch(error){setSettingsMessage('#systemSettingsMsg','设置读取失败：'+error.message,true)}
  finally{controls.forEach(node=>node.disabled=!systemSettingsLoaded);if(systemSettingsLoaded)updateRemoteAccessForm()}
}
async function saveSystemPreferences(event){
  event.preventDefault();if(!systemSettingsLoaded||preferencesSaving)return;
  const resolution=document.querySelector('[name="previewResolution"]:checked')?.value;if(!resolution)return;
  const button=$('#saveSystemPreferencesBtn');preferencesSaving=true;button.disabled=true;button.textContent='正在保存…';
  try{
    const preferences={preview_resolution:resolution,retention_days:Number($('#retentionDays').value),allow_software_fallback:$('#allowSoftwareFallback').checked,timezone:$('#systemTimezone').value};
    await api('/api/settings',{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify(preferences)});
    window.currentSystemPreferences={...window.currentSystemPreferences,...preferences};updateRetentionHelp();applyEventTimezone(preferences.timezone);
    setSettingsMessage('#systemSettingsMsg','设置已保存，预览分辨率与事件显示时区已生效');
  }catch(error){setSettingsMessage('#systemSettingsMsg','保存失败：'+error.message,true)}
  finally{preferencesSaving=false;button.disabled=false;button.textContent='保存设置'}
}
async function saveAccountSettings(event){
  event.preventDefault();if(accountSaving)return;
  const username=$('#accountUsername').value.trim(),password=$('#accountNewPassword').value,confirmation=$('#accountConfirmPassword').value;
  if(!username){setSettingsMessage('#accountSettingsMsg','请输入用户名',true);return}
  if(password!==confirmation){setSettingsMessage('#accountSettingsMsg','两次输入的新密码不一致',true);return}
  if(username===currentAccountUsername&&!password){setSettingsMessage('#accountSettingsMsg','请修改用户名或填写新密码',true);return}
  const button=$('#saveAccountSettingsBtn');accountSaving=true;button.disabled=true;button.textContent='正在保存…';
  try{
    const body={username,current_password:$('#accountCurrentPassword').value};if(password)body.new_password=password;
    const result=await api('/api/auth/account',{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    currentAccountUsername=result.username;$('#accountUsername').value=result.username;$('#u').value=result.username;$('#p').value='';
    $('#accountCurrentPassword').value='';$('#accountNewPassword').value='';$('#accountConfirmPassword').value='';
    setSettingsMessage('#accountSettingsMsg','账号已更新，其他登录会话已失效');
  }catch(error){setSettingsMessage('#accountSettingsMsg','保存失败：'+error.message,true)}
  finally{accountSaving=false;button.disabled=false;button.textContent='保存账号'}
}

fetch('/api/system/status').then(r=>{if(r.ok)return enterApp()}).catch(()=>showLogin());
</script>
"""
