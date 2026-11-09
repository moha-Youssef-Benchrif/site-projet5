// ---- mode edition (developpement seulement) ------------------------------
// build.py ne charge ce script que dans index.html, jamais dans dist/site.html.
// Tout ce que l'outil ajoute porte data-edit-ui, et en est retire avant la copie.
(function(){
  const css=document.createElement("style");
  css.setAttribute("data-edit-ui","");
  css.textContent=
    "#editbar{position:fixed;right:16px;bottom:84px;z-index:60;display:flex;gap:6px;"+
    "font:500 .74rem var(--f-sans)}"+
    "#editbar button{border:1px solid rgba(255,255,255,.3);border-radius:999px;padding:7px 12px;"+
    "cursor:pointer;background:rgba(31,26,22,.88);color:#fff;box-shadow:0 6px 18px -6px rgba(0,0,0,.5)}"+
    "#editbar button[aria-pressed=true]{background:#1a8a6c}"+
    "#editbar button:focus-visible{outline:2px solid #fff;outline-offset:2px}"+
    "html.editing body{outline:2px dashed #1a8a6c;outline-offset:-2px}";
  document.head.appendChild(css);

  const bar=document.createElement("div");
  bar.id="editbar";
  bar.setAttribute("data-edit-ui","");
  bar.contentEditable="false";   // la barre reste cliquable quand toute la page est editable
  bar.innerHTML='<button type="button" id="editToggle" aria-pressed="false">Edit: off</button>'+
    '<button type="button" id="editCopy">Copy Updated HTML</button>';
  document.body.appendChild(bar);

  const tog=bar.querySelector("#editToggle"), cp=bar.querySelector("#editCopy");
  tog.addEventListener("click",()=>{
    const on=document.designMode!=="on";
    document.designMode=on?"on":"off";
    document.documentElement.classList.toggle("editing",on);
    tog.setAttribute("aria-pressed",String(on));
    tog.textContent="Edit: "+(on?"on":"off");
  });

  function snapshot(){
    const c=document.documentElement.cloneNode(true);
    c.querySelectorAll("[data-edit-ui]").forEach(n=>n.remove());
    c.classList.remove("editing");
    if(!c.className)c.removeAttribute("class");
    return "<!doctype html>\n"+c.outerHTML;
  }
  // navigator.clipboard exige un contexte sur (http://localhost oui, file:// pas toujours)
  function fallback(txt){
    const t=document.createElement("textarea");
    t.setAttribute("data-edit-ui",""); t.value=txt;
    t.style.cssText="position:fixed;opacity:0;pointer-events:none";
    document.body.appendChild(t); t.select();
    let ok=false; try{ok=document.execCommand("copy");}catch(e){}
    t.remove(); return ok;
  }
  function done(ok){
    cp.textContent=ok?"Copied ✓":"Copy failed";
    setTimeout(()=>{cp.textContent="Copy Updated HTML";},1600);
  }
  cp.addEventListener("click",()=>{
    const txt=snapshot();
    if(navigator.clipboard&&window.isSecureContext)
      navigator.clipboard.writeText(txt).then(()=>done(true),()=>done(fallback(txt)));
    else done(fallback(txt));
  });
})();
