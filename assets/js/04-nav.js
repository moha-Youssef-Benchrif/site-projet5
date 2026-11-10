
// ---- navigation entre sections ----------------------------------------
const VIEWS=["v0","v1","v2","v3","v7","v4","v5","v8","v9","v6","v10","v11"];
const ORDER=VIEWS;
// le dock (nav.tabsnav) et le rail lateral partagent data-view et aria-current
const NAVBTN="nav.tabsnav button, nav.rail button";
function goTo(id){
  VIEWS.forEach(v=>{$(v).hidden=(v!==id);});
  document.querySelectorAll(NAVBTN).forEach(x=>
    x.setAttribute("aria-current",x.dataset.view===id?"true":"false"));
  // sur mobile le dock defile : garder l'onglet actif visible
  document.querySelector('nav.tabsnav button[aria-current="true"]')
    ?.scrollIntoView({block:"nearest",inline:"center"});
  window.scrollTo({top:0,behavior:"instant"});
  render();
  if(typeof syncHash==="function")syncHash(id);
}
document.querySelectorAll(NAVBTN).forEach(b=>
  b.addEventListener("click",()=>goTo(b.dataset.view)));
$("hdrlive").addEventListener("click",()=>goTo("v4"));

// ---- theme clair / sombre ---------------------------------------------
// sans choix explicite, le CSS suit prefers-color-scheme ; le bouton force l'inverse
const html=document.documentElement;
try{const t=localStorage.getItem("theme"); if(t)html.dataset.theme=t;}catch(e){}
$("theme").addEventListener("click",()=>{
  const dark=html.dataset.theme?html.dataset.theme==="dark":
    matchMedia("(prefers-color-scheme: dark)").matches;
  html.dataset.theme=dark?"light":"dark";
  try{localStorage.setItem("theme",html.dataset.theme);}catch(e){}});

// ---- sommaire ----------------------------------------------------------
const TOC=[
 ["v1","01","La question \u00e0 r\u00e9soudre",
  "Le vrai probl\u00e8me, les quatre sous-questions, les id\u00e9es qui structurent la d\u00e9fense et le cadre juridique v\u00e9rifi\u00e9."],
 ["v2","02","Mots-cl\u00e9s",
  "55 notions en 8 familles, chacune avec sa d\u00e9finition et son r\u00f4le dans le mod\u00e8le. Recherche et filtres."],
 ["v3","03","Hypoth\u00e8ses et sources",
  HYPO.length+" lignes class\u00e9es en r\u00e9elles, hypoth\u00e8ses, fictives ou \u00e0 confirmer, avec leur source et leur date."],
 ["v7","04","La cha\u00eene de calcul",
  "Les douze \u00e9tapes du kWh au dirham, avec les valeurs du mod\u00e8le, les formules et les six erreurs \u00e0 \u00e9viter."],
 ["v4","05","Tableau de bord",
  "Le mod\u00e8le vivant\u00a0: matrice horaire, dette, seuils de rupture, dimensionnement, tornade et Monte Carlo."],
 ["v5","06","Comparaison des montages",
  "D\u00e9composition APV et treize indicateurs c\u00f4te \u00e0 c\u00f4te pour les trois sc\u00e9narios."],
 ["v8","07","Risques et att\u00e9nuations",
  "Huit risques cartographi\u00e9s, qui les porte selon le montage, et les leviers de r\u00e9ajustement."],
 ["v9","08","Soutenance",
  "Le d\u00e9coupage minut\u00e9 des vingt minutes, les six questions du jury avec leur r\u00e9ponse, et les erreurs qui co\u00fbtent des points."],
 ["v6","09","Guide de travail",
  "Mode d\u2019emploi du site, plan en douze semaines, r\u00f4les, architecture Excel, plan du rapport et checklist."],
 ["v10","10","Note m\u00e9thodologique",
  "La note d\u2019annexe sur l\u2019usage de l\u2019outil d\u2019IA, le journal des trois corrections et ce qui reste \u00e0 confirmer."],
 ["v11","11","Diagnostic de financement",
  "Pour un autre site industriel\u00a0: cinq questions, un ordre de grandeur calcul\u00e9 par le mod\u00e8le, les aides v\u00e9rifi\u00e9es et la piste de montage."]];
$("toc").innerHTML=TOC.map(([v,n,t,d])=>
  '<li><button data-go="'+v+'"><span class="n">'+n+'</span>'+
  '<span><span class="t" style="display:block">'+t+'</span>'+
  '<span class="d" style="display:block">'+d+'</span></span>'+
  '<span class="go">\u2192</span></button></li>').join("");
$("toc").addEventListener("click",e=>{
  const b=e.target.closest("[data-go]"); if(b)goTo(b.dataset.go);});
function renderCover(r){
  $("bignums").innerHTML=[
    [mMAD(r.van)+" DH","VAN du projet, actualis\u00e9e \u00e0 7\u00a0%"],
    [pct(r.tri),"TRI du projet, sans dette"],
    [dec(r.lcoe,3)+" DH","LCOE, contre "+dec(r.tarifMoyen,3)+" DH de tarif \u00e9vit\u00e9"],
    [pct(r.tauxAuto),"de la production autoconsomm\u00e9e"]
  ].map(([v,k])=>'<div class="bignum"><div class="v">'+v+'</div><div class="k">'+k+'</div></div>').join("");
}

// ---- lexique -----------------------------------------------------------
const FAMS=[...new Set(GLOSSAIRE.map(g=>g[0]))];
let famSel="Toutes";
function renderGlos(){
  const q=$("q").value.trim().toLowerCase();
  const list=GLOSSAIRE.filter(([f,t,d,r])=>
    (famSel==="Toutes"||f===famSel)&&
    (!q||(t+" "+d+" "+r).toLowerCase().includes(q)));
  $("glos").innerHTML=list.map(([f,t,d,r])=>
    '<div class="term"><div class="fam">'+f+'</div><div class="t">'+t+
    '</div><div class="d">'+d+'</div><div class="r">'+r+'</div></div>').join("")
    ||'<p class="count">Aucun terme ne correspond.</p>';
  $("gcount").textContent=list.length+" terme"+(list.length>1?"s":"")+
    " sur "+GLOSSAIRE.length;
}
$("fams").innerHTML=["Toutes",...FAMS].map(f=>
  '<button class="chip" data-fam="'+f+'" aria-pressed="'+(f==="Toutes")+'">'+f+'</button>').join("");
$("fams").addEventListener("click",e=>{
  const b=e.target.closest(".chip"); if(!b)return;
  famSel=b.dataset.fam;
  $("fams").querySelectorAll(".chip").forEach(c=>
    c.setAttribute("aria-pressed",c===b?"true":"false"));
  renderGlos();});
$("q").addEventListener("input",renderGlos);
renderGlos();

// ---- hypotheses --------------------------------------------------------
const BADGE={"Reel":["b-reel","Réel"],"Hypothese":["b-hyp","Hypothèse"],
  "Fictif":["b-fic","Fictif"],"A verifier":["b-ver","À vérifier"]};
let statSel="Tous";
function renderHypo(){
  const list=HYPO.filter(h=>statSel==="Tous"||h[2]===statSel);
  $("hyptab").querySelector("tbody").innerHTML=list.map(([a,b,c,d,e])=>{
    const [cls,lab]=BADGE[c];
    return "<tr><td>"+a+"</td><td>"+b+'</td><td><span class="badge '+cls+'">'+lab+
      "</span></td><td>"+d+"</td><td>"+e+"</td></tr>";}).join("");
  const n=k=>HYPO.filter(h=>h[2]===k).length;
  $("hcount").textContent=list.length+" ligne"+(list.length>1?"s":"")+" affichée"+
    (list.length>1?"s":"")+" · "+n("Reel")+" vérifiées, "+n("Hypothese")+
    " hypothèses, "+n("Fictif")+" fictives, "+n("A verifier")+" à confirmer";
}
$("stats").innerHTML=["Tous","Reel","Hypothese","Fictif","A verifier"].map(k=>
  '<button class="chip" data-stat="'+k+'" aria-pressed="'+(k==="Tous")+'">'+
  (k==="Tous"?"Tous":BADGE[k][1])+"</button>").join("");
$("stats").addEventListener("click",e=>{
  const b=e.target.closest(".chip"); if(!b)return;
  statSel=b.dataset.stat;
  $("stats").querySelectorAll(".chip").forEach(c=>
    c.setAttribute("aria-pressed",c===b?"true":"false"));
  renderHypo();});
renderHypo();

// ---- matrice horaire 12 x 24 ------------------------------------------
let heatMode="auto", heatCells=null;
const MOIS3=["jan","f\u00e9v","mar","avr","mai","juin","juil","ao\u00fbt","sep","oct","nov","d\u00e9c"];
const HLAB={auto:"kWh autoconsommés",prod:"kWh produits",
  cons:"kWh consommés",exc:"kWh excédentaires"};
function buildHeat(){
  const h=$("heat");let html='<div class="hh"></div>';
  for(let i=0;i<24;i++)html+='<div class="hh">'+(i%3===0?i:"")+"</div>";
  for(let m=0;m<12;m++){html+='<div class="hm">'+MOIS3[m]+"</div>";
    for(let i=0;i<24;i++)html+='<div class="c" data-m="'+m+'" data-h="'+i+'"></div>';}
  h.innerHTML=html;
  heatCells=h.querySelectorAll(".c");
  h.addEventListener("mousemove",e=>{
    const c=e.target.closest(".c");const tip=$("tipheat");
    if(!c){tip.classList.remove("on");return;}
    const box=$("heat").closest(".chart-card").getBoundingClientRect();
    tip.textContent=MOIS_LONG[+c.dataset.m]+", "+c.dataset.h+"h\n"+
      nf.format(Math.round(+c.dataset.v))+" "+HLAB[heatMode]+"\n(cumul du mois pour cette heure)";
    tip.style.left=Math.min(box.width-170,e.clientX-box.left+12)+"px";
    tip.style.top=(e.clientY-box.top+12)+"px";
    tip.classList.add("on");});
  h.addEventListener("mouseleave",()=>$("tipheat").classList.remove("on"));
}
function drawHeat(p,r){
  if(!heatCells)buildHeat();
  let mx=0;const vals=[];
  for(let m=0;m<12;m++)for(let i=0;i<24;i++){
    const pk=PROD[m][i]*r.prodAn1,ck=CONS[m][i]*p.conso,a=Math.min(pk,ck);
    const v=heatMode==="prod"?pk:heatMode==="cons"?ck:heatMode==="auto"?a:pk-a;
    vals.push(v); if(v>mx)mx=v;}
  heatCells.forEach((c,i)=>{
    const v=vals[i],f=mx>0?v/mx:0;
    c.style.background="color-mix(in srgb, var(--accent) "+(f*100).toFixed(1)+
      "%, var(--surface-2))";
    c.dataset.v=v;});
  $("heatmax").textContent=nf.format(Math.round(mx));
  $("heatlab").textContent=HLAB[heatMode]+" \u00b7 cumul du mois pour cette heure";
}
document.querySelectorAll("[data-heat]").forEach(b=>b.addEventListener("click",()=>{
  heatMode=b.dataset.heat;
  document.querySelectorAll("[data-heat]").forEach(x=>
    x.setAttribute("aria-pressed",x===b?"true":"false"));
  render();}));

// ---- info-bulle sur la courbe CFADS ------------------------------------
let lastRes=null;
$("ch_cfads").addEventListener("mousemove",e=>{
  if(!lastRes)return;
  const sv=$("ch_cfads"),b=sv.getBoundingClientRect(),box=sv.closest(".chart-card").getBoundingClientRect();
  const L=52,Rr=14,iw=640-L-Rr,x=(e.clientX-b.left)/b.width*640;
  const t=Math.round((x-L)/iw*(N-1))+1;
  const tip=$("tipcf");
  if(t<1||t>N){tip.classList.remove("on");return;}
  const d=lastRes.y.dscr[t];
  tip.textContent="Année "+t+"\nCFADS   "+mMAD(lastRes.y.cfads[t])+" DH\n"+
    "Service "+mMAD(lastRes.y.service[t])+" DH\nDSCR    "+(d?dec(d)+"x":"—");
  tip.style.left=Math.min(box.width-150,e.clientX-box.left+12)+"px";
  tip.style.top=(e.clientY-box.top+12)+"px";
  tip.classList.add("on");});
$("ch_cfads").addEventListener("mouseleave",()=>$("tipcf").classList.remove("on"));

// ---- tableau de comparaison -------------------------------------------
const CMP=[["CAPEX HT total",r=>mMAD(r.capexHT)+" DH"],["Dette",r=>mMAD(r.dette)+" DH"],
 ["Fonds propres",r=>mMAD(r.fp)+" DH"],["Taux de la dette",r=>pct(r.taux,2)],
 ["VAN du projet",r=>mMAD(r.van)+" DH"],["TRI du projet",r=>pct(r.tri,2)],
 ["VAN actionnaire",r=>mMAD(r.vanAct)+" DH"],["TRI actionnaire",r=>pct(r.triAct,2)],
 ["DSCR min ("+DSCR_BASE_COURT+")",r=>r.dette>0?dec(r.dscrMin)+"x":"—"],
 ["DSCR hors remplacement",r=>r.dette>0?dec(r.dscrSansRempl)+"x":"—"],
 ["LCOE",r=>dec(r.lcoe,3)+" DH"],["Payback actualisé",r=>r.payback+" ans"],
 ["APV du montage",r=>mMAD(r.apv.total)+" DH"],
 ["APV hors aide non accordée",(r,h)=>mMAD(h.apv.total)+" DH"]];
const RANG="APV hors aide non accordée";   // la seule ligne qui classe les montages
function renderCompare(p){
  const res=SCEN.map(sc=>engine(p,sc)), hors=SCEN.map(sc=>engine(p,sansAide(sc)));
  const best=classement(p)[0].i;
  $("cmptab").querySelector("tbody").innerHTML=CMP.map(([lbl,fn],i)=>
    "<tr"+(lbl===RANG?' class="best"':"")+"><td>"+lbl+"</td>"+
    res.map((r,j)=>"<td"+(lbl===RANG&&j===best?' style="color:var(--accent)"':"")+
      ">"+fn(r,hors[j])+"</td>").join("")+"</tr>").join("");
}
$("copy").addEventListener("click",()=>{
  const grab=id=>[...$(id).querySelectorAll("tr")].map(tr=>
    [...tr.children].map(c=>c.textContent.trim()).join("\t")).join("\n");
  const txt=grab("apvtab")+"\n\n"+grab("cmptab");
  const done=ok=>{$("copied").textContent=ok?"Copié dans le presse-papiers.":
    "Copie refusée par le navigateur : sélectionnez le tableau à la main.";
    setTimeout(()=>{$("copied").textContent="";},3500);};
  try{navigator.clipboard.writeText(txt).then(()=>done(true),()=>done(false));}
  catch(e){done(false);}});

