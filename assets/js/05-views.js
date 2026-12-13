
// ---- chaine de calcul : valeurs vivantes ------------------------------
const CHAIN=[
 ["01","Puissance installée","Le point de départ. Contrainte haute : la toiture. Contrainte basse : ce que l’usine peut absorber.",
  r=>nf.format(Math.round(r.p.kwc))+" kWc",r=>"soit "+nf.format(Math.round(r.p.kwc*6.5))+" m² de toiture",0],
 ["02","Production brute","<code>kWc × productible × PR</code>, moins la perte de première année, puis dégressive de 0,5 % par an.",
  r=>nf.format(Math.round(r.prodAn1/1000))+" MWh",r=>"année 1, avant dégradation",0],
 ["03","Croisement horaire","La matrice 12 × 24 prend, heure par heure, le minimum entre ce qui est produit et ce qui est consommé.",
  r=>pct(r.tauxAuto),r=>"autoconsommé, soit "+nf.format(Math.round(r.autoT/1000))+" MWh",1],
 ["04","Valorisation par poste","Chaque kWh autoconsommé vaut le tarif de son poste horaire. Le solaire tombe en heures pleines.",
  r=>dec(r.tarifMoyen,3)+" DH",r=>"tarif évité moyen, hors taxes",0],
 ["05","Économies annuelles","Le produit du projet. En corporate ce n’est pas un chiffre d’affaires : c’est une charge qui disparaît.",
  r=>mMAD(r.ecoAn1)+" DH",r=>"année 1, indexées à 2 % ensuite",0],
 ["06","EBITDA","Économies moins O&M, assurance et, l’année 13, le remplacement des onduleurs.",
  r=>mMAD(r.y.ebitda[1])+" DH",r=>"année 1",0],
 ["07","CFADS","<code>EBITDA − IS payé − ΔBFR</code>. C’est le numérateur du DSCR, jamais l’EBITDA.",
  r=>mMAD(r.y.cfads[1])+" DH",r=>"année 1",1],
 ["08","Service de la dette","Annuité constante après le différé, sur la quotité et la maturité du scénario actif.",
  r=>mMAD(r.annuite)+" DH",r=>"par an, dette de "+mMAD(r.dette)+" DH",0],
 ["09","DSCR minimum","Le rapport des deux, pris à son point le plus bas sur la durée du prêt. C’est le chiffre de la banque.",
  r=>r.dette>0?dec(r.dscrMin)+"x":"—",
  r=>r.dette>0?DSCR_BASE_COURT+" · hors remplacement : "+dec(r.dscrSansRempl)+"x":"sans dette",1],
 ["10","Flux de projet","EBITDA moins l’impôt théorique sans dette, moins l’investissement initial.",
  r=>mMAD(r.van)+" DH",r=>"VAN actualisée à 7 %",0],
 ["11","Flux actionnaire","Les CFADS après service de la dette, moins l’apport en fonds propres de l’année 0.",
  r=>pct(r.triAct),r=>"TRI actionnaire, pour "+mMAD(r.fp)+" DH apportés",0],
 ["12","APV","La VAN de base, augmentée du bouclier fiscal et de la bonification, diminuée des frais de structuration.",
  r=>mMAD(r.apv.total)+" DH",r=>"valeur totale du montage",1]];
function renderChain(r){
  const o=Object.assign({},r); o.p=params();
  $("chain").innerHTML=CHAIN.map(([n,h,p,v,s,key])=>
    '<li'+(key?' class="key"':'')+'><span class="s">'+n+'</span>'+
    '<span><span class="h" style="display:block">'+h+'</span>'+
    '<span class="p" style="display:block">'+p+'</span></span>'+
    '<span class="val">'+v(o)+'<small>'+s(o)+'</small></span></li>').join("");
}

// ---- diagramme en tornade ---------------------------------------------
const TORN=[
 ["Prix de l’électricité","choct",0.30,-0.20,"du prix de l’électricité"],
 ["Production","chocp",0.20,-0.10,"de la production"],
 ["CAPEX","chocc",-0.10,0.25,"du CAPEX"],
 ["Taux d’intérêt","choci",-0.0100,0.0300,"du taux d’intérêt"],
 ["O&M","chocom",-0.20,0.50,"des charges d’exploitation"]];
function drawTornado(p,sc,base){
  // mesure : VAN actionnaire — la seule qui reagit aux cinq variables,
  // la VAN de projet etant calculee sans dette.
  const sv=$("ch_torn");clear(sv);
  const rows=TORN.map(([lbl,key,bad,good,nom])=>{
    const a=engine(Object.assign({},p,{[key]:(p[key]||0)+bad}),sc).vanAct;
    const b=engine(Object.assign({},p,{[key]:(p[key]||0)+good}),sc).vanAct;
    return {lbl,nom,lo:Math.min(a,b),hi:Math.max(a,b),amp:Math.abs(a-b)};})
    .sort((x,y)=>y.amp-x.amp);
  const L=132,Rr=70,T=16,B=30,W=640,H=230,iw=W-L-Rr,ih=H-T-B;
  const lo=Math.min(base,...rows.map(r=>r.lo)),hi=Math.max(base,...rows.map(r=>r.hi));
  const pad=(hi-lo)*0.08||1,mn=lo-pad,mx=hi+pad;
  const X=v=>L+(v-mn)/(mx-mn)*iw, bh=Math.min(22,ih/rows.length-8);
  for(let i=0;i<=4;i++){const v=mn+(mx-mn)*i/4,x=X(v);
    sv.appendChild(el("line",{x1:x,x2:x,y1:T,y2:T+ih,stroke:"var(--grid)","stroke-width":1}));
    sv.appendChild(txt(x,H-11,(v/1e6).toFixed(1).replace(".",","),{"text-anchor":"middle"}));}
  const x0=X(base);
  rows.forEach((r,i)=>{
    const y=T+i*ih/rows.length+(ih/rows.length-bh)/2;
    sv.appendChild(el("rect",{x:Math.min(X(r.lo),x0),y:y,width:Math.abs(x0-X(r.lo)),height:bh,
      fill:"var(--bad)","fill-opacity":.8,rx:2}));
    sv.appendChild(el("rect",{x:x0,y:y,width:Math.max(0,X(r.hi)-x0),height:bh,
      fill:"var(--ok)","fill-opacity":.8,rx:2}));
    sv.appendChild(txt(L-10,y+bh/2+4,r.lbl,{"text-anchor":"end",fill:"var(--ink)",
      "font-family":"var(--f-sans)","font-size":"11.5"}));
    sv.appendChild(txt(L+iw+8,y+bh/2+4,"±"+(r.amp/2e6).toFixed(1).replace(".",","),
      {"font-size":"10.5"}));});
  sv.appendChild(el("line",{x1:x0,x2:x0,y1:T-4,y2:T+ih+4,stroke:"var(--ink)","stroke-width":1.5}));
  sv.appendChild(txt(x0,T-7,"cas de base",{"text-anchor":"middle",fill:"var(--ink-2)","font-size":"10"}));
  sv.appendChild(txt(L+iw+8,T-7,"amplitude",{"font-size":"9.5"}));
  sv.appendChild(txt(L-10,T-7,"VAN actionnaire, M DH",{"text-anchor":"end","font-size":"9.5"}));
  const t=rows[0];
  $("torntxt").textContent="La VAN dépend d’abord "+t.nom+
    "\u00a0: à elle seule, cette variable déplace le résultat de "+mMAD(t.amp)+
    " DH entre ses deux bornes. C’est l’hypothèse à documenter en priorité.";
}

// ---- matrice des risques -----------------------------------------------
const RISQUES=[
 ["Production","Irradiation plus faible, salissure, pannes, dégradation accélérée",
  "Production, économies, CFADS","Dette dimensionnée sur le P90, garantie de performance de l’EPC, contrat O&M avec disponibilité garantie","EPC et exploitant",2,2],
 ["Prix de l’énergie","Gel ou baisse du tarif réglementé",
  "Tarif évité, revenus du PPA","Dimensionnement prudent, choix de l’indexation du PPA","Selon le contrat",2,3],
 ["Contrepartie","Ralentissement ou défaillance de l’usine, unique client",
  "Revenus de la SPV","Clause take-or-pay, garantie de la maison mère","Sponsor",1,3],
 ["Réglementaire","Évolution des règles d’autoproduction ou des frais de réseau",
  "Excédent, frais de réseau","Dimensionnement sur l’autoconsommation, clause de changement de loi","Projet",2,2],
 ["Taux","Hausse des taux sur une dette à taux variable",
  "Intérêts, DSCR","Taux fixe ou couverture, prêt vert bonifié","Emprunteur",2,2],
 ["Change","Équipements importés payés en devises",
  "CAPEX","Contrat EPC libellé en dirhams, achat rapproché","EPC",2,1],
 ["Construction","Retard de chantier, dépassement de budget",
  "CAPEX, date de mise en service","EPC à prix ferme, pénalités de retard","EPC",2,2],
 ["Technologique","Panne d’onduleurs, obsolescence",
  "O&M, CAPEX de remplacement","Provision de renouvellement, garanties constructeur","Propriétaire",3,1]];
const PROBA=["faible","moyenne","élevée"],GRAV=["limitée","modérée","forte"];
function renderRisks(){
  const g=$("riskgrid");let html="";
  for(let sev=3;sev>=1;sev--){
    html+='<div class="ax">gravité<br>'+GRAV[sev-1]+"</div>";
    for(let pr=1;pr<=3;pr++){
      const here=RISQUES.filter(r=>r[5]===pr&&r[6]===sev);
      const score=pr*sev;
      const cls=score>=6?"hot":score>=3?"mid":"cool";
      html+='<div class="cell '+cls+'">'+here.map(r=>'<span class="r"><b>'+r[0]+"</b></span>").join("")+"</div>";}}
  html+='<div class="ax"></div>'+PROBA.map(p=>'<div class="ax">probabilité '+p+"</div>").join("");
  g.innerHTML=html;
  $("risktab").querySelector("tbody").innerHTML=RISQUES.map(r=>
    "<tr><td><b>"+r[0]+"</b><br><span style='color:var(--ink-3);font-size:.76rem'>"+r[1]+
    "</span></td><td>"+r[2]+"</td><td>"+r[3]+"</td><td>"+r[4]+"</td></tr>").join("");
}
renderRisks();

// ---- lien profond et clavier -------------------------------------------
const SLUG={v0:"sommaire",v1:"problematique",v2:"motscles",v3:"hypotheses",
  v7:"methode",v4:"tableaudebord",v5:"comparaison",v8:"risques",
  v9:"soutenance",v6:"guide",v10:"methodologie",v11:"diagnostic"};
const UNSLUG=Object.fromEntries(Object.entries(SLUG).map(([k,v])=>[v,k]));
function syncHash(id){try{history.replaceState(null,"","#"+SLUG[id]);}catch(e){}}
function fromHash(){const h=(location.hash||"").replace("#","");
  if(UNSLUG[h]&&$(UNSLUG[h]).hidden)goTo(UNSLUG[h]);}
window.addEventListener("hashchange",fromHash);
setTimeout(fromHash,0);
document.addEventListener("keydown",e=>{
  if(e.target.matches("input,textarea,select"))return;
  if(e.key!=="ArrowLeft"&&e.key!=="ArrowRight")return;
  const i=ORDER.indexOf(ORDER.find(v=>!$(v).hidden));
  const n=i+(e.key==="ArrowRight"?1:-1);
  if(n>=0&&n<ORDER.length){goTo(ORDER[n]);}});

// ---- soutenance : chiffres recalcules par le moteur ----------------------
// Cas de base : hypotheses courantes, sans choc, conditions de dette de chaque montage.
// Un montage dont l'aide n'est pas accordee est classe hors aide (sansAide, classement).
function renderSoutenance(){
  const p=Object.assign(params(),{chocp:0,choct:0,chocc:0,choci:0});
  const res=SCEN.map(sc=>engine(p,sc)), hors=SCEN.map(sc=>engine(p,sansAide(sc)));
  const A=res[0], rang=classement(p), best=rang[0].i;
  const nom=i=>SCEN[i].short, M=v=>mMAD(v)+" DH";
  const aide=SCEN.findIndex(sc=>sc.aide&&!sc.aide.accordee);
  // dimensionnement : balayage de la puissance, montage A
  let opt=[0,-1e18],neg=null;
  for(let k=500;k<=4000;k+=100){const v=engine(Object.assign({},p,{kwc:k}),SCEN[0]).van;
    if(v>opt[1])opt=[k,v]; if(v<0&&neg===null)neg=k;}
  // annee du DSCR minimum du montage A
  let anA=0,mn=Infinity; A.y.dscr.forEach((v,t)=>{if(v!==null&&v<mn){mn=v;anA=t;}});
  // stress test de la soutenance : production -15 % et tarif -20 % ensemble
  const st=Object.assign({},p,{chocp:.15,choct:.20});
  const sH=SCEN.map(sc=>engine(st,sansAide(sc)).vanAct);
  const pos=sH.map((v,i)=>v>0?nom(i):null).filter(Boolean);
  const bestS=sH.reduce((b,v,i)=>v>sH[b]?i:b,0);
  let stress="Production −15 % et tarif −20 % ensemble : hors aide, "+(pos.length?
    pos.join(" et ")+(pos.length>1?" gardent":" garde")+" une VAN actionnaire positive":
    "aucun montage ne garde une VAN actionnaire positive (le moins touché : "+nom(bestS)+", "+M(sH[bestS])+")");
  if(aide>=0){const vA=engine(st,SCEN[aide]).vanAct;
    stress+=" ; avec le prêt vert, s’il est accordé, "+nom(aide)+" serait à "+(vA>0?"+":"")+M(vA);}
  // le stress doit etre lu sur la VAN du projet (identique pour les trois montages) ET sur le DSCR
  const vS=engine(st,SCEN[0]);
  const stressLecture=vS.van<0?
    "Sous ce stress, la VAN du projet elle-même est négative ("+M(vS.van)+", quel que soit le montage) et le DSCR du montage "+
      nom(0)+" tombe à "+dec(vS.dscrMin)+"x : ne dites pas que le risque n’est que bancaire, il est aussi économique":
    "Sous ce stress, la VAN du projet reste positive ("+M(vS.van)+") mais le DSCR du montage "+nom(0)+" tombe à "+
      dec(vS.dscrMin)+"x : le risque y est d’abord bancaire";
  // lecture du DSCR du montage A : bande sourcee, tarif qui fait franchir le plancher, annee suivante, dette recalee
  const bA=dscrBand(A.dscrMin), plancher=DSCR_BANDS[1].max;
  const fD=tr=>engine(Object.assign({},p,{tarif:tr}),SCEN[0]).dscrMin;
  let seuilD="";
  if(A.dscrMin>=plancher&&fD(0.15)<plancher){let lo=0.15,hi=p.tarif;
    for(let i=0;i<48;i++){const m=(lo+hi)/2; fD(m)>=plancher?hi=m:lo=m;}
    seuilD="Une baisse de "+pct(1-hi/p.tarif,1)+" du tarif (à "+dec(hi,3)+" DH) suffit à passer sous le plancher de "+
      dec(plancher)+"x.";}
  const dN=A.y.dscr[anA+1];
  const rc=engine(p,Object.assign({},SCEN[0],{quotite:.75,mat:12}));
  const tp=seuil(p,SCEN[0],"tarif",0.15,p.tarif,false);
  const reco="le montage "+SCEN[best].name+(aide>=0&&res[aide].apv.total>rang[0].apv?
    " ; le prêt vert ("+nom(aide)+"), s’il est accordé, y ajouterait "+M(res[aide].apv.total-rang[0].apv):"");
  const S={
    tarif:dec(A.tarifMoyen,3), lcoe:dec(A.lcoe,3), reco:reco,
    conso:nf.format(Math.round(p.conso/1000))+" MWh", facture:dec(p.conso*A.tarifMoyen/1e6,1)+" M DH",
    optimum:nf.format(opt[0])+" kWc", kwc:nf.format(p.kwc)+" kWc",
    abandon:pct(Math.max(0,1-A.van/opt[1]),1),
    negatif:neg!==null?"et devient négative dès "+nf.format(neg)+" kWc":"sans devenir négative jusqu’à 4 000 kWc",
    classement:"hors aide non accordée, "+rang.map(x=>nom(x.i)+" ("+M(x.apv)+")").join(", puis ")+
      (aide>=0?" ; "+nom(aide)+" n’atteint "+M(res[aide].apv.total)+" que si le prêt vert est accordé":""),
    dscrB:dec(res[1].dscrMin)+"x", van:dec(A.van/1e6,3)+" M DH",
    dscrA:dec(A.dscrMin)+"x", anA:"année "+anA,
    stressLecture:stressLecture,
    bandeA:bA?bandPhrase(bA):"hors bandes", seuilD:seuilD,
    dscrSuiv:dN!=null&&isFinite(dN)?"l’année suivante, il est déjà à "+dec(dN)+"x":"le service de la dette s’arrête ensuite",
    recal:"75 % de dette sur 12 ans, au taux du montage "+nom(0)+", qui donne un DSCR minimal de "+dec(rc.dscrMin)+
      "x et une VAN actionnaire de "+M(rc.vanAct)+" (contre "+M(A.vanAct)+")",
    dscrC:dec(res[2].dscrMin)+"x", dscrCsans:dec(hors[2].dscrMin)+"x",
    stress:stress,
    seuilT:tp!==null?dec(tp,4)+" DH":"—", seuilP:tp!==null?pct(1-tp/p.tarif,1):"—"};
  document.querySelectorAll("[data-sout]").forEach(n=>{n.textContent=S[n.dataset.sout];});
}

// ---- premier rendu, une fois TOUT le script defini --------------------
render();
