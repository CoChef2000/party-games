#!/usr/bin/env python3
"""Baut index.html und sw.js (im Repo-Stamm ausfuehren): python3 tools/patch.py quelle/original.html index.html"""
import sys
src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding="utf-8").read()
splash = open("splash-links.html", encoding="utf-8").read()

def rep(old, new, count=1):
    global h
    assert h.count(old) == count, (old[:60], h.count(old))
    h = h.replace(old, new)

# 1) Head: Viewport, App-Tags, Manifest, Icons, Startbilder
rep('<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">',
    '<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">\n'
    '<meta name="theme-color" content="#0b0e1a">\n'
    '<meta name="color-scheme" content="dark">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n'
    '<meta name="mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
    '<meta name="apple-mobile-web-app-title" content="Party Games">\n'
    '<meta name="format-detection" content="telephone=no">\n'
    '<link rel="manifest" href="manifest.webmanifest">\n'
    '<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">\n'
    '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n' + splash)

# claude:search-Meta wird auf eigenem Hosting nicht gebraucht
import re
h = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', h, count=1)

# 2) CSS: kein Wischen, kein Gummiband, kein Long-Press-Menue
rep('html,body{margin:0;height:100%;',
    'html,body{margin:0;height:100%;overscroll-behavior:none;-webkit-touch-callout:none;-webkit-text-size-adjust:100%;position:fixed;inset:0;width:100%;')

# 3) Sichere Bereiche (Notch, Home-Balken) beruecksichtigen
rep('<div id="stage">',
    '<div id="sa" style="position:fixed;left:0;top:0;width:0;height:0;visibility:hidden;pointer-events:none;'
    'padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)"></div>\n<div id="stage">')
rep("function pt(e){return por?[e.clientY,innerWidth-e.clientX]:[e.clientX,e.clientY]}",
    "let SA={l:0,r:0,t:0,b:0},IN={l:0,r:0,t:0,b:0},FW=0,FH=0;\n"
    "function pt(e){const r=cv.getBoundingClientRect();return por?[e.clientY-r.top-IN.l,r.right-e.clientX-IN.t]:[e.clientX-r.left-IN.l,e.clientY-r.top-IN.t]}")
# Buehne fuellt immer den ganzen Bildschirm; nur Inhalt und Tasten weichen Notch und Home-Balken aus
rep("const d=window.devicePixelRatio||1;por=innerHeight>innerWidth;W=por?innerHeight:innerWidth;H=por?innerWidth:innerHeight;",
    "const d=window.devicePixelRatio||1,vv=window.visualViewport;\n"
    "  try{if(scrollX||scrollY)scrollTo(0,0)}catch(e){}\n"
    "  const VW=vv?vv.width:innerWidth,VH=vv?vv.height:innerHeight,VX=vv?vv.offsetLeft:0,VY=vv?vv.offsetTop:0;por=VH>VW;\n"
    "  const sa=getComputedStyle($('sa'));SA={t:parseFloat(sa.paddingTop)||0,r:parseFloat(sa.paddingRight)||0,b:parseFloat(sa.paddingBottom)||0,l:parseFloat(sa.paddingLeft)||0};\n"
    "  IN=por?{l:SA.t,r:SA.b,t:SA.r,b:SA.l}:{l:SA.l,r:SA.r,t:SA.t,b:SA.b};\n"
    "  FW=por?VH:VW;FH=por?VW:VH;W=FW-IN.l-IN.r;H=FH-IN.t-IN.b;")
rep("const stg=$('stage');stg.style.width=W+'px';stg.style.height=H+'px';stg.style.transform=por?'translateX('+innerWidth+'px) rotate(90deg)':'none';",
    "const stg=$('stage');stg.style.width=FW+'px';stg.style.height=FH+'px';stg.style.left=VX+'px';stg.style.top=VY+'px';\n"
    "  stg.style.transform=por?'translateX('+VW+'px) rotate(90deg)':'translate(0px,0px)';\n"
    "  for(const k in IN)stg.style.setProperty('--i'+k,IN[k]+'px');")
rep("cv.width=W*d;cv.height=H*d;cv.style.width=W+'px';cv.style.height=H+'px';",
    "cv.width=FW*d;cv.height=FH*d;cv.style.width=FW+'px';cv.style.height=FH+'px';")
rep("  cx.setTransform(d,0,0,d,0,0);", "  cx.setTransform(d,0,0,d,d*IN.l,d*IN.t);")
rep("cx.fillStyle=bg;cx.fillRect(0,0,W,H);", "cx.fillStyle=bg;cx.fillRect(-IN.l,-IN.t,FW,FH);")
rep("</style>",
    "#stage .ov{padding:calc(20px + var(--it,0px)) calc(20px + var(--ir,0px)) calc(20px + var(--ib,0px)) calc(20px + var(--il,0px))}\n"
    "body.sm #stage .ov{padding:calc(8px + var(--it,0px)) calc(14px + var(--ir,0px)) calc(8px + var(--ib,0px)) calc(14px + var(--il,0px))}\n"
    "#back{top:var(--it,0px)}#nskip{bottom:calc(12px + var(--ib,0px))}\n</style>")

# Schrift lokal statt Google Fonts, damit offline alles gleich aussieht
h, n = re.subn(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">.*?rel="stylesheet">',
    '<link rel="preload" href="outfit.woff2" as="font" type="font/woff2" crossorigin>\n<style>'
    '@font-face{font-family:"Outfit";src:url(outfit.woff2) format("woff2");font-weight:100 900;font-display:swap;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212}'
    '@font-face{font-family:"Outfit";src:url(outfit-ext.woff2) format("woff2");font-weight:100 900;font-display:swap;unicode-range:U+0100-024F,U+1E00-1EFF}'
    '</style>', h)
assert n == 1

# Update-Knopf und Offline-Anzeige im Menue
rep('<section class="hero">', '<button class="gold hidden" id="upd" style="margin-bottom:12px">Update laden</button>\n    <section class="hero">')
rep('© 2026 Oliver Kring</p>', '© 2026 Oliver Kring<span id="off"></span> · __VER__</p>')

# 4) App-Verhalten: Offline-Modus, Bildschirm an, Vollbild, Querformat
boot = r"""
/* ---------- App-Huelle: Offline, Bildschirm an, Vollbild ---------- */
(function(){
  const standalone=matchMedia('(display-mode: standalone)').matches||matchMedia('(display-mode: fullscreen)').matches||navigator.standalone===true;
  if('serviceWorker' in navigator&&location.protocol!=='file:'&&!/claude\.(ai|com)|claudeusercontent/.test(location.hostname)){
    const sw=navigator.serviceWorker;let go=false;
    sw.addEventListener('controllerchange',()=>{if(go){go=false;location.reload()}});
    addEventListener('load',()=>sw.register('sw.js',{updateViaCache:'none'}).then(reg=>{
      const b=document.getElementById('upd');
      const offer=()=>{if(reg.waiting&&sw.controller)b.classList.remove('hidden')};
      const watch=w=>{if(w)w.addEventListener('statechange',offer)};
      b.onclick=()=>{if(reg.waiting){go=true;reg.waiting.postMessage('update')}else location.reload()};
      offer();watch(reg.installing);reg.addEventListener('updatefound',()=>watch(reg.installing));
      sw.ready.then(()=>caches.match('outfit.woff2')).then(r=>{if(r)document.getElementById('off').textContent=' · ✓ offline bereit'});
      const check=()=>{if(document.visibilityState==='visible'&&navigator.onLine!==false)reg.update().catch(()=>{})};
      document.addEventListener('visibilitychange',check);addEventListener('online',check);setInterval(check,60000);
      if(navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{});
    }).catch(()=>{}));
  }
  let wl=null;
  async function keepAwake(){try{if(navigator.wakeLock&&document.visibilityState==='visible'&&!(wl&&!wl.released))wl=await navigator.wakeLock.request('screen')}catch(e){}}
  addEventListener('pointerdown',keepAwake,{passive:true});
  document.addEventListener('visibilitychange',keepAwake);
  if(!standalone){
    addEventListener('pointerup',function f(){
      removeEventListener('pointerup',f);
      try{
        const el=document.documentElement;
        if(el.requestFullscreen)el.requestFullscreen({navigationUI:'hide'}).then(()=>{
          if(screen.orientation&&screen.orientation.lock)screen.orientation.lock('landscape').catch(()=>{});
        }).catch(()=>{});
      }catch(e){}
    },{passive:true});
  }
  if(window.visualViewport){visualViewport.addEventListener('resize',resize);visualViewport.addEventListener('scroll',resize)}
  addEventListener('orientationchange',()=>[80,400,900].forEach(t=>setTimeout(resize,t)));
  addEventListener('pageshow',resize);document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')setTimeout(resize,60)});
  document.addEventListener('gesturestart',e=>e.preventDefault());
  document.addEventListener('dblclick',e=>e.preventDefault());
})();
"""
rep("requestAnimationFrame(loop);\nrequestAnimationFrame(pvloop);", "requestAnimationFrame(loop);\nrequestAnimationFrame(pvloop);\n" + boot)
# Versionsnummer aus dem Inhalt: jede Aenderung ergibt automatisch ein Update
import hashlib
tpl = open("tools/sw.template.js", encoding="utf-8").read()
d = hashlib.sha256((h + tpl).encode())
for f in ("manifest.webmanifest", "icon-192.png", "icon-512.png", "apple-touch-icon.png", "favicon-32.png", "outfit.woff2", "outfit-ext.woff2"):
    d.update(open(f, "rb").read())
ver = d.hexdigest()[:7]
open(dst, "w", encoding="utf-8").write(h.replace("__VER__", ver))
open("sw.js", "w", encoding="utf-8").write(tpl.replace("__V__", ver))
print("ok", len(h), ver)
