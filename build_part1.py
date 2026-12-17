import pathlib

html = """<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0B1220"><title>Hub IA · Cerebro Central Ecosistema</title>
<style>
:root{--bg:#0B1220;--p:#131C31;--l:#243252;--fg:#E8ECF6;--m:#8C97B3;--a:#F2B84B;--ok:#34D399;--err:#F87171;--sky:#38BDF8}
@media(prefers-color-scheme:light){:root{--bg:#f4f5f9;--p:#fff;--l:#d5d9e6;--fg:#161b2e;--m:#5c6684;--a:#b9770e;--ok:#157a55;--err:#dc2626;--sky:#0284c7}}
*{box-sizing:border-box}html,body{height:100%;margin:0}
body{background:var(--bg);color:var(--fg);font:14px/1.45 "Segoe UI",Roboto,sans-serif;display:flex;flex-direction:column;max-width:860px;margin:auto;padding:max(6px,env(safe-area-inset-top)) 10px max(8px,env(safe-area-inset-bottom))}
.bar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:space-between;padding:4px 0}
.pilots{display:flex;flex-wrap:wrap;gap:6px;font-size:.78rem}
.dot{display:inline-flex;align-items:center;gap:4px;background:var(--p);border:1px solid var(--l);border-radius:99px;padding:2px 8px}
.dot i{width:8px;height:8px;border-radius:50%;background:var(--m);display:inline-block}
.dot.on i{background:var(--ok)}.dot.off i{background:var(--err)}
nav{display:flex;gap:5px;padding:4px 0}nav button{flex:1;padding:7px 4px;font-size:.85rem}
button,select,input,textarea{font:inherit;color:var(--fg);background:var(--p);border:1px solid var(--l);border-radius:8px;padding:8px}
button{cursor:pointer}button.on,button.go{background:var(--a);color:#0B1220;border-color:var(--a);font-weight:700}
button.sky{background:var(--sky);color:#0B1220;border-color:var(--sky);font-weight:700}
button.ok{background:var(--ok);color:#0B1220;border-color:var(--ok);font-weight:700}
.pane{display:none;flex:1;min-height:0;overflow:auto;flex-direction:column;gap:8px}.pane.on{display:flex}
#log{flex:1;overflow:auto;display:flex;flex-direction:column;gap:8px;padding-right:2px}
.msg{white-space:pre-wrap;word-break:break-word;padding:10px 12px;border-radius:12px;max-width:94%;background:var(--p);border:1px solid var(--l)}
.msg.user{align-self:flex-end;background:var(--l)}
.acts{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px}
.mini{padding:4px 8px;font-size:.78rem}
.row{display:flex;gap:6px;flex-wrap:wrap}.row>input,.row>textarea{flex:1;min-width:140px}
textarea{resize:vertical;width:100%}
.card{background:var(--p);border:1px solid var(--l);border-radius:10px;padding:10px}.card h4{margin:0 0 6px}
.card p{margin:0 0 6px;color:var(--m);font-size:.88rem;white-space:pre-wrap;word-break:break-word}
.badge{display:inline-block;background:var(--l);color:var(--sky);font-weight:700;padding:1px 6px;border-radius:6px;margin-right:4px}
a{color:var(--a)}small,#st{color:var(--m)}#mic.on{background:#c0392b;color:#fff}
</style></head><body>

<div class="bar">
  <strong style="color:var(--a)">Hub IA · Cerebro Central</strong>
  <div class="pilots">
    <span class="dot" id="p-sysner"><i></i>Sysner :8088</span>
    <span class="dot" id="p-elite"><i></i>Sebastián :8099</span>
    <span class="dot" id="p-hub"><i></i>Hub :8090</span>
  </div>
</div>

<nav>
  <button data-t="chat" class="on">Chat & Voz</button>
  <button data-t="eco">Ecosistema</button>
  <button data-t="mem">Memoria</button>
  <button data-t="sk">Skills</button>
  <button data-t="key">Claves</button>
</nav>

<section id="chat" class="pane on">
  <div id="log"></div>
  <small id="st"></small>
  <div class="row">
    <button class="mini" id="paste">📋 Pegar</button>
    <button class="mini" id="upbtn">📎 Subir Archivos</button>
    <button class="mini" id="ttsBtn">🔊 Voz OFF</button>
    <button class="mini" id="clrChat">🧹 Limpiar</button>
    <input type="file" id="upfile" multiple hidden>
  </div>
  <div id="fstrip" style="display:flex;flex-wrap:wrap;gap:4px"></div>
  <div class="row">
    <textarea id="in" rows="2" placeholder="Ordena, convierte código o envía archivos a Sysner y Sebastián…"></textarea>
    <button id="mic" title="Dictar por voz">🎤</button>
    <button class="go" id="snd">Enviar</button>
  </div>
</section>

<section id="eco" class="pane">
  <div class="card">
    <h4>1. Buscador Rápido y Carpetas/Archivos Numerados (#01, #02…)</h4>
    <input id="fsearch" placeholder="Filtrar por #01, nombre o contenido…" style="width:100%;margin-bottom:6px">
    <div id="flist"><small>No hay archivos cargados aún.</small></div>
  </div>
  <div class="card">
    <h4>2. Puente Directo al Software de Edición y Compilación</h4>
    <div class="row">
      <input id="projName" value="Proyecto-Hub-503" placeholder="Nombre del proyecto">
      <select id="convFmt">
        <option value="kivy-apk">Convertir a Python + Kivy (APK)</option>
        <option value="react-pwa">Convertir a React + Vite (PWA/Vercel)</option>
        <option value="html-single">Convertir a HTML Único Autocontenido</option>
        <option value="json-bundle">Exportar Paquete JSON Unificado</option>
      </select>
    </div>
    <div class="row" style="margin-top:8px">
      <button class="sky" id="sendSysner">🚀 Enviar a Sysner (:8088 / Vercel)</button>
      <button class="ok" id="sendElite">🧠 Enviar a Sebastián / Elite (:8099)</button>
      <button class="go" id="doConvert">⚙️ Convertir & Descargar</button>
    </div>
    <small id="ecoStatus" style="display:block;margin-top:6px"></small>
  </div>
</section>

<section id="mem" class="pane">
  <div class="row"><input id="mnew" placeholder="Nueva nota o regla científica"><button id="madd">Añadir</button></div>
  <div class="row"><button id="mexp">Exportar</button><button id="mimp">Importar</button></div>
  <input type="file" id="mf" accept=".json" hidden><div id="mlist"></div>
</section>

<section id="sk" class="pane">
  <div class="row"><input id="sq" placeholder="Buscar skills o repos en GitHub…"><button class="go" id="sgo">Buscar</button></div>
  <div id="sres"></div>
</section>

<section id="key" class="pane">
  <div class="card"><h4>Proveedor IA Activo</h4>
    <div class="row"><select id="prov"></select><input id="model" placeholder="Modelo"></div>
    <input id="base" placeholder="URL base (Ollama :11434)" style="margin-top:6px;width:100%">
  </div>
  <div class="card"><h4>URLs del Ecosistema</h4>
    <input id="urlSysner" placeholder="Local Sysner (:8088)" style="width:100%;margin-bottom:6px">
    <input id="urlVercel" placeholder="Nube Sysner (Vercel)" style="width:100%;margin-bottom:6px">
    <input id="urlElite" placeholder="Sebastián / Elite (:8099)" style="width:100%">
  </div>
  <div class="card"><h4>Pegue su .env, llaves o URLs</h4>
    <textarea id="raw" rows="4" placeholder="GEMINI_API_KEY=…&#10;GROQ_API_KEY=…&#10;GITHUB_TOKEN=…"></textarea>
    <div class="row" style="margin-top:6px"><button class="go" id="det">Detectar e integrar</button><button id="wipe">Borrar llaves</button></div>
    <div id="found"></div>
  </div>
</section>
"""

pathlib.Path.home().joinpath("hub/index.html").write_text(html, encoding="utf-8")
print("✅ Parte 1 lista (interfaz visual guardada).")
