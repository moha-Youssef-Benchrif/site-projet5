const $=id=>document.getElementById(id);
const nf=new Intl.NumberFormat("fr-FR",{maximumFractionDigits:0});
const mad=v=>nf.format(Math.round(v))+" DH";
const mMAD=v=>(v/1e6).toFixed(2).replace(".",",")+" M";
const pct=(v,d=1)=>(v*100).toFixed(d).replace(".",",")+" %";
const dec=(v,d=2)=>v.toFixed(d).replace(".",",");
// phrase d'une bande DSCR, bornes reprises de DSCR_BANDS (jamais recopiees a la main)
const bandPhrase=b=>b.phrase.replace("{min}",dec(b.min||0)).replace("{max}",dec(b.max||0));
const KCLS={ok:"pos",warn:"mid",bad:"neg"};

let active=0;
function params(){return{
  kwc:+$("kwc").value, prodspec:+$("prodspec").value, pr:+$("pr").value/100,
  capex:+$("capex").value, conso:+$("conso").value*1e6, tarif:+$("tarif").value,
  chocp:+$("chocp").value/100, choct:+$("choct").value/100,
  chocc:+$("chocc").value/100, choci:+$("choci").value/10000, chocom:0};}
function liveScen(){const s=Object.assign({},SCEN[active]);
  s.quotite=+$("quotite").value/100; s.taux=+$("taux").value/10000; s.mat=+$("maturite").value; return s;}

function labels(){
  const p=params();
  $("o_kwc").textContent=nf.format(p.kwc)+" kWc";
  $("o_prodspec").textContent=nf.format(p.prodspec)+" kWh/kWc";
  $("o_pr").textContent=pct(p.pr,0);
  $("o_capex").textContent=nf.format(p.capex)+" DH/kWc";
  $("o_conso").textContent=dec(p.conso/1e6,1)+" GWh";
  $("o_tarif").textContent=dec(p.tarif,4)+" DH/kWh";
  $("o_quotite").textContent=pct(+$("quotite").value/100,0);
  $("o_taux").textContent=pct(+$("taux").value/10000,2);
  $("o_maturite").textContent=$("maturite").value+" ans";
  $("o_dscrc").textContent=dec(+$("dscrc").value/100)+"x";
  $("o_chocp").textContent="−"+$("chocp").value+" %";
  $("o_choct").textContent="−"+$("choct").value+" %";
  $("o_chocc").textContent="+"+$("chocc").value+" %";
  $("o_choci").textContent="+"+$("choci").value+" pb";
}

const SVGNS="http://www.w3.org/2000/svg";
function el(t,a){const n=document.createElementNS(SVGNS,t);for(const k in a)n.setAttribute(k,a[k]);return n;}
function clear(sv){while(sv.childNodes.length>1)sv.removeChild(sv.lastChild);}
function txt(x,y,s,o){const n=el("text",Object.assign({x:x,y:y,fill:"var(--ink-3)",
  "font-size":"10.5","font-family":"var(--f-mono)"},o||{}));n.textContent=s;return n;}

function drawDay(res,p){
  const sv=$("ch_day");clear(sv);
  const L=42,Rr=14,T=10,B=28,W=640,H=230,iw=W-L-Rr,ih=H-T-B;
  const m=5, prodAn1=res.prodAn1;
  const pr=[],co=[];
  for(let h=0;h<24;h++){pr.push(PROD[m][h]*prodAn1/30.4);co.push(CONS[m][h]*p.conso/30.4);}
  const mx=Math.max(...pr,...co)*1.12||1;
  const X=h=>L+h*iw/23, Y=v=>T+ih-v/mx*ih;
  for(let i=0;i<=4;i++){const v=mx*i/4,y=Y(v);
    sv.appendChild(el("line",{x1:L,x2:L+iw,y1:y,y2:y,stroke:"var(--grid)","stroke-width":1}));
    sv.appendChild(txt(L-7,y+3.5,nf.format(Math.round(v)),{"text-anchor":"end"}));}
  let a="M"+X(0)+" "+Y(0);
  for(let h=0;h<24;h++)a+=" L"+X(h)+" "+Y(Math.min(pr[h],co[h]));
  a+=" L"+X(23)+" "+Y(0)+" Z";
  sv.appendChild(el("path",{d:a,fill:"var(--accent)","fill-opacity":.22,stroke:"none"}));
  const line=(arr,c,w)=>{let d="";arr.forEach((v,h)=>{d+=(h?" L":"M")+X(h)+" "+Y(v);});
    sv.appendChild(el("path",{d:d,fill:"none",stroke:c,"stroke-width":w,"stroke-linejoin":"round"}));};
  line(co,"var(--cons)",1.8); line(pr,"var(--prod)",2.2);
  [0,4,8,12,16,20,23].forEach(h=>sv.appendChild(txt(X(h),H-10,h+"h",{"text-anchor":"middle"})));
  sv.appendChild(txt(L,H-10,"",{}));
  sv.appendChild(txt(L-7,T+ih+3.5,"0",{"text-anchor":"end"}));
  sv.appendChild(txt(L+iw,T-1,"kWh par heure",{"text-anchor":"end","font-size":"9.5"}));
}

function drawCfads(res,cible){
  const sv=$("ch_cfads");clear(sv);
  const L=52,Rr=14,T=12,B=28,W=640,H=230,iw=W-L-Rr,ih=H-T-B;
  const c=res.y.cfads.slice(1),s=res.y.service.slice(1);
  const mx=Math.max(...c,...s,1)*1.12;
  const X=t=>L+(t-1)*iw/(N-1), Y=v=>T+ih-Math.max(0,v)/mx*ih;
  for(let i=0;i<=4;i++){const v=mx*i/4,y=Y(v);
    sv.appendChild(el("line",{x1:L,x2:L+iw,y1:y,y2:y,stroke:"var(--grid)","stroke-width":1}));
    sv.appendChild(txt(L-7,y+3.5,(v/1e6).toFixed(1).replace(".",","),{"text-anchor":"end"}));}
  let a="M"+X(1)+" "+Y(0);
  c.forEach((v,i)=>{a+=" L"+X(i+1)+" "+Y(v);});
  a+=" L"+X(N)+" "+Y(0)+" Z";
  sv.appendChild(el("path",{d:a,fill:"var(--accent)","fill-opacity":.20}));
  let dc="";c.forEach((v,i)=>{dc+=(i?" L":"M")+X(i+1)+" "+Y(v);});
  sv.appendChild(el("path",{d:dc,fill:"none",stroke:"var(--prod)","stroke-width":2}));
  let ds="";s.forEach((v,i)=>{ds+=(i?" L":"M")+X(i+1)+" "+Y(v);});
  sv.appendChild(el("path",{d:ds,fill:"none",stroke:"var(--cons)","stroke-width":2,
    "stroke-dasharray":"5 3"}));
  [1,5,10,15,20,25].forEach(t=>sv.appendChild(txt(X(t),H-10,"an "+t,{"text-anchor":"middle"})));
  sv.appendChild(txt(L+iw,T-2,"millions de DH",{"text-anchor":"end","font-size":"9.5"}));
}

function drawDscr(res,cible){
  const sv=$("ch_dscr");clear(sv);
  const L=42,Rr=14,T=12,B=28,W=640,H=210,iw=W-L-Rr,ih=H-T-B;
  const d=res.y.dscr.slice(1);
  const vals=d.filter(v=>v!==null);
  const mx=Math.max(cible*1.35,...(vals.length?vals:[2]))*1.05;
  const bw=iw/N*0.66, X=t=>L+(t-1)*iw/N+iw/N/2, Y=v=>T+ih-Math.min(v,mx)/mx*ih;
  for(let i=0;i<=4;i++){const v=mx*i/4,y=Y(v);
    sv.appendChild(el("line",{x1:L,x2:L+iw,y1:y,y2:y,stroke:"var(--grid)","stroke-width":1}));
    sv.appendChild(txt(L-7,y+3.5,dec(v,1),{"text-anchor":"end"}));}
  d.forEach((v,i)=>{ if(v===null)return;
    const h=Math.max(1,T+ih-Y(v)), under=v<cible;
    sv.appendChild(el("rect",{x:X(i+1)-bw/2,y:Y(v),width:bw,height:h,rx:1.5,
      fill:under?"var(--bad)":"var(--ok)","fill-opacity":under?.85:.65}));});
  const yc=Y(cible);
  sv.appendChild(el("line",{x1:L,x2:L+iw,y1:yc,y2:yc,stroke:"var(--ink)","stroke-width":1.4,
    "stroke-dasharray":"6 3"}));
  sv.appendChild(txt(L+iw,yc-6,"covenant "+dec(cible)+"x",{"text-anchor":"end",fill:"var(--ink-2)"}));
  [1,5,10,15,20,25].forEach(t=>sv.appendChild(txt(X(t),H-10,t,{"text-anchor":"middle"})));
  sv.appendChild(txt(L,T-2,"DSCR",{"font-size":"9.5"}));
}

function renderTable(p){
  const rows=[["VAN de base","base"],["Bouclier fiscal sur intérêts","bouclier"],
    ["Bonification de taux","bonif"],["Primes et subventions","prime"],
    ["Frais et structuration","frais"],["APV du montage","total"],
    ["APV hors aide non accordée","horsAide"]];
  const res=SCEN.map(sc=>engine(p,sc));
  const hors=SCEN.map(sc=>engine(p,sansAide(sc)).apv.total);
  const best=classement(p)[0].i;
  const tb=$("apvtab").querySelector("tbody");tb.innerHTML="";
  rows.forEach(([lbl,key],ri)=>{
    const tr=document.createElement("tr");
    const td=document.createElement("td");td.textContent=lbl;tr.appendChild(td);
    res.forEach((r,i)=>{const c=document.createElement("td");
      const v=key==="horsAide"?hors[i]:r.apv[key];
      c.textContent=(v===0&&key==="prime")?"—":mMAD(v);
      if(key==="horsAide"&&i===best)c.style.color="var(--accent)";
      tr.appendChild(c);});
    if(key==="horsAide")tr.className="best";
    tb.appendChild(tr);});
  const aides=SCEN.map((sc,i)=>sc.aide&&!sc.aide.accordee?sc.short+" suppose le prêt « "+sc.aide.nom+
    " », non accordé : sa bonification ("+mMAD(res[i].apv.bonif)+" DH) n’entre pas dans le classement,"+
    " le montage y est réévalué au taux de marché de "+pct(TAUX_MARCHE,2)+".":"").filter(Boolean);
  $("aidenote").textContent=aides.join(" ")+" Meilleur montage hors aide : "+SCEN[best].name+".";
}


// ---- seuils de rupture (dichotomie sur la VAN) -------------------------
function seuil(p,sc,key,lo,hi,croissant){
  const f=v=>engine(Object.assign({},p,{[key]:v}),sc).van;
  if(croissant){ if(f(hi)>0)return null; if(f(lo)<0)return null;
    for(let i=0;i<48;i++){const m=(lo+hi)/2; f(m)>0?lo=m:hi=m;} }
  else { if(f(lo)>0)return null; if(f(hi)<0)return null;
    for(let i=0;i<48;i++){const m=(lo+hi)/2; f(m)>0?hi=m:lo=m;} }
  return (lo+hi)/2;
}
function drawSeuils(p,sc,r){
  const tp=seuil(p,sc,"tarif",0.15,p.tarif,false);
  const cp=seuil(p,sc,"capex",p.capex,30000,true);
  const pp=seuil(p,sc,"chocp",p.chocp,0.95,true);
  const out=[];
  if(tp!==null)out.push(["Tarif plancher",dec(tp,4)+" DH",
    "soit −"+pct(1-tp/p.tarif,0).replace(" %","")+" % sur le tarif actuel"]);
  if(cp!==null)out.push(["CAPEX plafond",nf.format(Math.round(cp))+" DH/kWc",
    "soit +"+pct(cp/p.capex-1,0).replace(" %","")+" % sur le devis retenu"]);
  if(pp!==null)out.push(["Baisse de production tolérée","−"+pct(pp,0),
    "au-delà, la VAN devient négative"]);
  if(!out.length)out.push(["Hors domaine","—","la VAN est déjà négative"]);
  $("seuils").innerHTML=out.map(([a,b,c])=>
    "<div><dt>"+a+"</dt><dd>"+b+"<small>"+c+"</small></dd></div>").join("");
}

// ---- courbe de dimensionnement ----------------------------------------
function drawSizing(p,sc){
  const sv=$("ch_size");clear(sv);
  const L=52,Rr=16,T=12,B=30,W=640,H=230,iw=W-L-Rr,ih=H-T-B;
  const pts=[];let best=null;
  for(let k=750;k<=6000;k+=250){
    const v=engine(Object.assign({},p,{kwc:k}),sc).van;
    pts.push([k,v]); if(!best||v>best[1])best=[k,v];}
  const vs=pts.map(a=>a[1]),mx=Math.max(...vs,0),mn=Math.min(...vs);
  const pad=(mx-mn)*0.12||1;
  const X=k=>L+(k-750)/(6000-750)*iw, Y=v=>T+ih-(v-(mn-pad))/((mx+pad)-(mn-pad))*ih;
  for(let i=0;i<=4;i++){const v=(mn-pad)+((mx+pad)-(mn-pad))*i/4,y=Y(v);
    sv.appendChild(el("line",{x1:L,x2:L+iw,y1:y,y2:y,stroke:"var(--grid)","stroke-width":1}));
    sv.appendChild(txt(L-7,y+3.5,(v/1e6).toFixed(1).replace(".",","),{"text-anchor":"end"}));}
  if(mn<0&&mx>0){const y0=Y(0);
    sv.appendChild(el("line",{x1:L,x2:L+iw,y1:y0,y2:y0,stroke:"var(--ink-3)","stroke-width":1.2}));}
  let d="";pts.forEach(([k,v],i)=>{d+=(i?" L":"M")+X(k)+" "+Y(v);});
  sv.appendChild(el("path",{d:d,fill:"none",stroke:"var(--prod)","stroke-width":2.4,"stroke-linejoin":"round"}));
  sv.appendChild(el("line",{x1:X(best[0]),x2:X(best[0]),y1:Y(best[1]),y2:T+ih,
    stroke:"var(--accent)","stroke-width":1.4}));
  sv.appendChild(el("circle",{cx:X(best[0]),cy:Y(best[1]),r:4.5,fill:"var(--accent)"}));
  const lx=Math.min(X(best[0]),L+iw-96);
  sv.appendChild(txt(lx,Y(best[1])-10,"optimum "+nf.format(best[0])+" kWc",
    {fill:"var(--accent)","font-size":"10.5"}));
  const cur=engine(p,sc).van;
  sv.appendChild(el("circle",{cx:X(p.kwc),cy:Y(cur),r:5,fill:"var(--surface)",
    stroke:"var(--ink)","stroke-width":2}));
  [1000,2000,3000,4000,5000,6000].forEach(k=>
    sv.appendChild(txt(X(k),H-11,nf.format(k),{"text-anchor":"middle"})));
  sv.appendChild(txt(L+iw,T-2,"VAN en millions de DH \u00b7 puissance en kWc",{"text-anchor":"end","font-size":"9.5"}));
}

// ---- ciseau tarifaire --------------------------------------------------
function drawScissors(p,r){
  const sv=$("ch_scis");clear(sv);
  const L=48,Rr=16,T=12,B=30,W=640,H=220,iw=W-L-Rr,ih=H-T-B;
  const tar=[],lc=[];
  for(let t=1;t<=N;t++){tar.push(r.tarifMoyen*Math.pow(1+IDX_TARIF,t-1));lc.push(r.lcoe);}
  const mx=Math.max(...tar)*1.1,mn=0;
  const X=t=>L+(t-1)*iw/(N-1), Y=v=>T+ih-(v-mn)/(mx-mn)*ih;
  for(let i=0;i<=4;i++){const v=mx*i/4,y=Y(v);
    sv.appendChild(el("line",{x1:L,x2:L+iw,y1:y,y2:y,stroke:"var(--grid)","stroke-width":1}));
    sv.appendChild(txt(L-7,y+3.5,dec(v,2),{"text-anchor":"end"}));}
  let a="M"+X(1)+" "+Y(tar[0]);
  tar.forEach((v,i)=>{a+=" L"+X(i+1)+" "+Y(v);});
  for(let i=N-1;i>=0;i--)a+=" L"+X(i+1)+" "+Y(lc[i]);
  a+=" Z";
  sv.appendChild(el("path",{d:a,fill:"var(--ok)","fill-opacity":.16}));
  const ln=(arr,c,w,dash)=>{let d="";arr.forEach((v,i)=>{d+=(i?" L":"M")+X(i+1)+" "+Y(v);});
    const o={d:d,fill:"none",stroke:c,"stroke-width":w};if(dash)o["stroke-dasharray"]=dash;
    sv.appendChild(el("path",o));};
  ln(tar,"var(--cons)",2.2); ln(lc,"var(--prod)",2.2);
  sv.appendChild(txt(X(N)-4,Y(tar[N-1])-8,dec(tar[N-1],2)+" DH",
    {"text-anchor":"end",fill:"var(--cons)","font-size":"10.5"}));
  sv.appendChild(txt(X(N)-4,Y(lc[0])+15,dec(r.lcoe,3)+" DH",
    {"text-anchor":"end",fill:"var(--prod)","font-size":"10.5"}));
  [1,5,10,15,20,25].forEach(t=>sv.appendChild(txt(X(t),H-11,"an "+t,{"text-anchor":"middle"})));
  sv.appendChild(txt(L+iw,T-2,"DH par kWh",{"text-anchor":"end","font-size":"9.5"}));
}

// ---- production par mois ----------------------------------------------
const MOIS=["J","F","M","A","M","J","J","A","S","O","N","D"];
const MOIS_LONG=["janvier","février","mars","avril","mai","juin","juillet","août",
  "septembre","octobre","novembre","décembre"];
function drawMonths(p,r){
  const sv=$("ch_mois");clear(sv);
  const L=52,Rr=16,T=12,B=34,W=640,H=210,iw=W-L-Rr,ih=H-T-B;
  const prodM=[],autoM=[];let worst=0;
  for(let m=0;m<12;m++){let pp=0,aa=0;
    for(let h=0;h<24;h++){const pk=PROD[m][h]*r.prodAn1,ck=CONS[m][h]*p.conso;
      pp+=pk;aa+=Math.min(pk,ck);}
    prodM.push(pp);autoM.push(aa);
    if(pp>0&&(1-aa/pp)>(1-autoM[worst]/prodM[worst]))worst=m;}
  const mx=Math.max(...prodM)*1.1||1;
  const bw=iw/12*0.6, X=m=>L+m*iw/12+iw/12/2, Y=v=>T+ih-v/mx*ih;
  for(let i=0;i<=4;i++){const v=mx*i/4,y=Y(v);
    sv.appendChild(el("line",{x1:L,x2:L+iw,y1:y,y2:y,stroke:"var(--grid)","stroke-width":1}));
    sv.appendChild(txt(L-7,y+3.5,(v/1000).toFixed(0),{"text-anchor":"end"}));}
  prodM.forEach((pp,m)=>{
    sv.appendChild(el("rect",{x:X(m)-bw/2,y:Y(pp),width:bw,height:Math.max(1,T+ih-Y(pp)),
      rx:1.5,fill:"var(--accent)","fill-opacity":.22}));
    sv.appendChild(el("rect",{x:X(m)-bw/2,y:Y(autoM[m]),width:bw,height:Math.max(1,T+ih-Y(autoM[m])),
      rx:1.5,fill:"var(--accent)","fill-opacity":.9}));
    const perte=pp>0?1-autoM[m]/pp:0;
    if(perte>0.08)sv.appendChild(txt(X(m),Y(pp)-6,"−"+Math.round(perte*100)+"%",
      {"text-anchor":"middle",fill:"var(--bad)","font-size":"10"}));
    sv.appendChild(txt(X(m),H-19,MOIS[m],{"text-anchor":"middle"}));});
  const pw=prodM[worst]>0?1-autoM[worst]/prodM[worst]:0;
  sv.appendChild(txt(L,H-4,"Mois le plus pénalisant : "+MOIS_LONG[worst]+", "+
    Math.round(pw*100)+" % de la production non valorisée",
    {"font-size":"10","font-family":"var(--f-sans)",fill:"var(--ink-2)"}));
  sv.appendChild(txt(L+iw,T-2,"MWh par mois",{"text-anchor":"end","font-size":"9.5"}));
}

// ---- Monte Carlo -------------------------------------------------------
let mcDone=false;
function runMC(){
  const p=params(),sc=liveScen(),cible=+$("dscrc").value/100,draws=2000;
  const vans=[];let neg=0,breach=0;
  const u=(a)=>(Math.random()*2-1)*a;
  for(let i=0;i<draws;i++){
    const q=Object.assign({},p,{chocp:p.chocp+u(.08),choct:p.choct+u(.15),
      chocc:p.chocc+u(.12),choci:p.choci+u(.01)});
    const r=engine(q,sc);
    vans.push(r.van); if(r.van<0)neg++; if(r.dscrMin<cible)breach++;}
  vans.sort((a,b)=>a-b);
  const q5=vans[Math.floor(draws*.05)],med=vans[Math.floor(draws*.5)];
  $("mcstats").innerHTML=
    "<span>VAN médiane <b>"+mMAD(med)+" DH</b></span>"+
    "<span>5<sup>e</sup> percentile <b>"+mMAD(q5)+" DH</b></span>"+
    "<span>VAN négative <b>"+pct(neg/draws)+"</b></span>"+
    "<span>DSCR sous le covenant <b>"+pct(breach/draws)+"</b></span>";
  const sv=$("ch_mc");clear(sv);
  const L=46,Rr=16,T=12,B=28,W=640,H=200,iw=W-L-Rr,ih=H-T-B,nb=36;
  const lo=vans[0],hi=vans[draws-1],step=(hi-lo)/nb||1;
  const bins=new Array(nb).fill(0);
  vans.forEach(v=>{bins[Math.min(nb-1,Math.floor((v-lo)/step))]++;});
  const mxb=Math.max(...bins);
  const X=i=>L+i*iw/nb, Y=c=>T+ih-c/mxb*ih;
  bins.forEach((c,i)=>{const v0=lo+i*step;
    sv.appendChild(el("rect",{x:X(i)+0.6,y:Y(c),width:iw/nb-1.2,height:Math.max(1,T+ih-Y(c)),
      fill:v0<0?"var(--bad)":"var(--ok)","fill-opacity":.75}));});
  if(lo<0&&hi>0){const x0=L+(0-lo)/(hi-lo)*iw;
    sv.appendChild(el("line",{x1:x0,x2:x0,y1:T,y2:T+ih,stroke:"var(--ink)","stroke-width":1.4,
      "stroke-dasharray":"5 3"}));
    sv.appendChild(txt(x0+5,T+10,"VAN = 0",{fill:"var(--ink-2)","font-size":"10"}));}
  [0,.25,.5,.75,1].forEach(f=>{const v=lo+(hi-lo)*f;
    sv.appendChild(txt(L+f*iw,H-10,(v/1e6).toFixed(1).replace(".",","),
      {"text-anchor":f===0?"start":(f===1?"end":"middle")}));});
  sv.appendChild(txt(L,T-2,"nombre de tirages",{"font-size":"9.5"}));
  sv.appendChild(txt(L+iw,T-2,draws+" simulations · VAN en millions de DH",
    {"text-anchor":"end","font-size":"9.5"}));
  mcDone=true;
}
$("mcrun").addEventListener("click",()=>{
  const b=$("mcrun");b.disabled=true;b.textContent="Calcul en cours…";
  setTimeout(()=>{runMC();b.disabled=false;b.textContent="Relancer la simulation";},20);});

function render(){
  labels();
  const p=params(), sc=liveScen(), cible=+$("dscrc").value/100;
  const r=engine(p,sc);
  const bd=dscrBand(r.dette>0?r.dscrMin:null);
  const aideNon=sc.aide&&!sc.aide.accordee;
  const k=[
   ["VAN du projet",mMAD(r.van)+" DH",r.van>0?"pos":"neg","actualisée à 7 %"],
   ["TRI du projet",pct(r.tri),r.tri>R?"pos":"neg","sans dette, après impôt"],
   ["DSCR min · "+DSCR_BASE_COURT,bd?dec(r.dscrMin)+"x":"—",bd?KCLS[bd.cls]:"",
     bd?bd.label+" · hors remplacement : "+dec(r.dscrSansRempl)+"x":"sans dette, pas de DSCR"],
   ["LCOE",dec(r.lcoe,3)+" DH",r.lcoe<r.tarifMoyen?"pos":"neg",
     "tarif évité : "+dec(r.tarifMoyen,3)+" DH"],
   ["Autoconsommation",pct(r.tauxAuto),"","couvre "+pct(r.couverture)+" des besoins"],
   ["TRI actionnaire",pct(r.triAct),r.triAct>KE?"pos":"neg","fonds propres : "+mMAD(r.fp)+" DH"],
   ["APV du montage",mMAD(r.apv.total)+" DH",r.apv.total>0?"pos":"neg",
     aideNon?"dont "+mMAD(r.apv.bonif)+" DH d’aide non accordée":"valeur totale créée"],
   ["Payback actualisé",r.payback+" ans","","sur 25 ans de durée de vie"]];
  $("kpis").innerHTML=k.map(([a,b,c,d])=>
    '<div class="kpi"><div class="k">'+a+'</div><div class="v '+c+'">'+b+'</div><div class="n">'+d+'</div></div>').join("");

  const v=$("verdict"),stressed=p.chocp||p.choct||p.chocc||p.choci;
  // le verdict suit les bandes sourcees de DSCR_BANDS ; le covenant saisi est rappele a part
  let cls,ti,te;
  if(!bd){cls="ok";ti="Sans dette";te="Aucun service de la dette : le DSCR ne s’applique pas.";}
  else{
    const cov="Covenant saisi de "+dec(cible)+"x "+(r.dscrMin>=cible?"respecté":"rompu")+".";
    cls=bd.cls;ti=bd.label;
    te="DSCR min de "+dec(r.dscrMin)+"x ("+DSCR_BASE+") : "+bandPhrase(bd)+". "+cov+
      " Les prêteurs testent généralement la couverture au P90.";
    if(stressed){
      const rb=engine(Object.assign({},p,{chocp:0,choct:0,chocc:0,choci:0}),sc);
      ti="Choc imposé — "+bd.label.toLowerCase();
      te="Sous choc imposé, le DSCR min passe de "+dec(rb.dscrMin)+"x à "+dec(r.dscrMin)+"x ("+
        DSCR_BASE_COURT+") : "+bandPhrase(bd)+". "+cov+" Simulation réversible, pas une prévision.";}
  }
  v.className="verdict "+cls;$("vtitle").textContent=ti;$("vtext").textContent=te;
  // pastille de la barre du haut : le verdict reste visible depuis toutes les sections
  $("hdrdot").className="dot "+cls;
  $("hdrtxt").textContent=SCEN[active].name+" · VAN "+mMAD(r.van)+" DH · DSCR min "+
    (bd?dec(r.dscrMin)+"x, "+bd.label.toLowerCase():"—");

  drawDay(r,p);drawCfads(r,cible);drawDscr(r,cible);
  drawSizing(p,sc);drawScissors(p,r);drawMonths(p,r);drawSeuils(p,sc,r);renderTable(p);
  drawHeat(p,r);renderCompare(p);renderCover(r);renderChain(r);drawTornado(p,sc,r.vanAct);lastRes=r;
  if(!$("v9").hidden)renderSoutenance();   // couteux (balayage, dichotomie) : seulement si visible
  if(mcDone){$('mcstats').innerHTML='';clear($('ch_mc'));
    $('mcrun').textContent='Relancer la simulation';mcDone=false;}
}

SCEN.forEach((s,i)=>{$("sc"+s.id).addEventListener("click",()=>{
  active=i;
  SCEN.forEach(x=>$("sc"+x.id).setAttribute("aria-selected",x.id===s.id?"true":"false"));
  $("quotite").value=Math.round(s.quotite*100);
  $("taux").value=Math.round(s.taux*10000);
  $("maturite").value=s.mat;
  render();});});
document.querySelectorAll("input[type=range]").forEach(i=>i.addEventListener("input",render));
