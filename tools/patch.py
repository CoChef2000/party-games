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
    "let SA={l:0,r:0,t:0,b:0};\n"
    "function pt(e){return por?[e.clientY-SA.t,innerWidth-SA.r-e.clientX]:[e.clientX-SA.l,e.clientY-SA.t]}")
rep("const d=window.devicePixelRatio||1;por=innerHeight>innerWidth;W=por?innerHeight:innerWidth;H=por?innerWidth:innerHeight;",
    "const d=window.devicePixelRatio||1;por=innerHeight>innerWidth;\n"
    "  const sa=getComputedStyle($('sa'));SA={t:parseFloat(sa.paddingTop)||0,r:parseFloat(sa.paddingRight)||0,b:parseFloat(sa.paddingBottom)||0,l:parseFloat(sa.paddingLeft)||0};\n"
    "  W=por?innerHeight-SA.t-SA.b:innerWidth-SA.l-SA.r;H=por?innerWidth-SA.l-SA.r:innerHeight-SA.t-SA.b;")
rep("stg.style.transform=por?'translateX('+innerWidth+'px) rotate(90deg)':'none';",
    "stg.style.left=por?'0px':SA.l+'px';stg.style.top=por?'0px':SA.t+'px';\n"
    "  stg.style.transform=por?'translate('+(innerWidth-SA.r)+'px,'+SA.t+'px) rotate(90deg)':'none';")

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
