
// ---- section 11 : diagnostic de financement ------------------------------
// Meme moteur que le tableau de bord : seules la puissance et la consommation changent.
// Aucune aide dans le calcul de base ; AIDES (01-data.js) donne une valeur « si obtenue ».
// Ce script ne participe pas a render() : il peut se charger apres 05-views.js.
let diagObj="facture", diagLast=null;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const SECTEURS={agro:"Agro-industrie",manuf:"Manufacturier",logis:"Logistique",autre:"Autre industrie"};

$("d_objectif").addEventListener("click",e=>{
  const b=e.target.closest("[data-obj]"); if(!b)return;
  diagObj=b.dataset.obj;
  $("d_objectif").querySelectorAll("[data-obj]").forEach(x=>{
    x.setAttribute("aria-checked",String(x===b)); x.setAttribute("aria-pressed",String(x===b));});});

function diagStep(n){
  document.querySelectorAll(".diagsteps li").forEach(li=>{
    if(+li.dataset.step===n)li.setAttribute("aria-current","step");
    else li.removeAttribute("aria-current");});}

function diagInputs(){
  const num=id=>{const v=$(id).value.trim(); return v===""?null:+v;};
  return {secteur:$("d_secteur").value, ville:$("d_ville").value.trim(),
    facture:num("d_facture"), kwc:num("d_kwc"), surface:num("d_surface"), type:$("d_type").value,
    ca:+$("d_ca").value, eff:+$("d_eff").value, objectif:diagObj};}

// eligibilite a priori, sur les seuls criteres publies
function eligible(a,d){
  if(a.secteurs&&!a.secteurs.includes(d.secteur))return [false,"réservé à l’agro-industrie"];
  if(a.caMax&&d.ca>a.caMax)return [false,"chiffre d’affaires au-delà de "+nf.format(a.caMax/1e6)+" MDH"];
  if(a.effMax&&d.eff>a.effMax)return [false,"effectif au-delà de "+nf.format(a.effMax)+" salariés"];
  return [true,a.reserve];}

function valeurAide(a,r){
  if(a.base==="etude")return pct(a.taux,0)+" du coût de l’étude, plafond "+mMAD(a.plafond)+
    " DH (coût de l’étude non renseigné)";
  const assiette=a.base==="dette"?r.dette:r.capexHT;
  let v=assiette*a.taux; const cap=a.plafond&&v>a.plafond; if(cap)v=a.plafond;
  return mad(v)+" ("+pct(v/r.capexHT,1)+" du CAPEX"+(cap?", plafonnée":"")+")"+
    (a.base==="dette"?" sur un prêt de "+mMAD(r.dette)+" DH":"");}

function diagRun(d){
  const p=Object.assign(params(),{chocp:0,choct:0,chocc:0,choci:0});
  p.conso=12*d.facture/DIAG.prixKwhFacture;
  const cap=Math.floor(d.surface/DIAG.m2ParKwc);
  // au-dela d'une production de 1,3 fois la consommation, chaque kWc part au reseau
  const kwhParKwc=p.prodspec*p.pr*(1-PERTE1);
  const haut=Math.min(cap,Math.ceil(1.3*p.conso/kwhParKwc));
  let kwc,mode;
  if(d.kwc){kwc=Math.min(d.kwc,cap); mode=d.kwc>cap?"limitée par la surface":"puissance visée";}
  else{let best=null;
    for(let k=DIAG.kwcPas;k<=haut;k+=DIAG.kwcPas){
      const v=engine(Object.assign({},p,{kwc:k}),SCEN[0]).van; if(!best||v>best[1])best=[k,v];}
    kwc=best?best[0]:0;
    mode=best&&best[0]+DIAG.kwcPas>cap?"limitée par la surface":"optimum de VAN";}
  if(kwc<DIAG.kwcPas)return null;
  p.kwc=kwc;
  return {p:p,r:engine(p,SCEN[0]),mode:mode,cap:cap};}

function kpi(k,v,n,c){return '<div class="kpi"><div class="k">'+k+'</div><div class="v '+(c||"")+'">'+v+
  '</div><div class="n">'+n+'</div></div>';}

function diagRender(d,res){
  const {p,r,mode}=res, facAn=12*d.facture;
  const ville=d.ville?esc(d.ville):"votre site";
  $("d_resume").innerHTML=SECTEURS[d.secteur]+(d.ville?" à "+esc(d.ville):"")+
    " · consommation estimée à "+nf.format(Math.round(p.conso/1000))+" MWh/an d’après la facture (prix moyen supposé "+
    dec(DIAG.prixKwhFacture,4)+" DH/kWh HT) · productible de Tanger"+(/tanger/i.test(d.ville)?"":", à remplacer par une simulation PVGIS pour "+ville)+
    " · profil de charge de l’usine du cas d’étude (2×8, arrêt en août).";
  $("d_kpis").innerHTML=[
    kpi("Puissance retenue",nf.format(p.kwc)+" kWc",mode+" · ≈ "+nf.format(p.kwc*DIAG.m2ParKwc)+" m²"),
    kpi("Production année 1",nf.format(Math.round(r.prodAn1/1000))+" MWh","autoconsommée à "+pct(r.tauxAuto)),
    kpi("Économie année 1",mMAD(r.ecoAn1)+" DH","soit "+pct(r.ecoAn1/facAn)+" de la facture annuelle",r.ecoAn1>0?"pos":""),
    kpi("CAPEX HT",mMAD(r.capexHT)+" DH",nf.format(p.capex)+" DH/kWc, études incluses"),
    kpi("TRI du projet",pct(r.tri),"sans dette ni aide",r.tri>R?"pos":"neg"),
    kpi("VAN du projet",mMAD(r.van)+" DH","actualisée à "+pct(R,0),r.van>0?"pos":"neg"),
    kpi("LCOE",dec(r.lcoe,3)+" DH","contre "+dec(r.tarifMoyen,3)+" DH évités",r.lcoe<r.tarifMoyen?"pos":"neg"),
    kpi("Payback actualisé",r.payback+" ans","sur 25 ans de durée de vie")].join("");

  const el=AIDES.map(a=>[a,eligible(a,d)]);
  $("d_aides").querySelector("tbody").innerHTML=el.map(([a,[ok,why]])=>{
    const [cls,lab]=BADGE[a.statut];
    return "<tr><td><b>"+a.nom+"</b><br><span class='tnote'>"+a.organisme+"</span></td>"+
      "<td>"+a.texte+"</td>"+
      "<td>"+(ok?"<span class='el el-oui'>✓ Éligible a priori</span>":"<span class='el el-non'>✕ Non éligible</span>")+
        (why?"<br><span class='tnote'>"+why+"</span>":"")+"</td>"+
      "<td>"+(ok?valeurAide(a,r):"—")+"</td>"+
      "<td><span class='badge "+cls+"'>"+(a.statut==="Reel"?"✓ ":"? ")+lab+"</span></td></tr>";}).join("");

  // piste de montage selon l'objectif ; les chiffres viennent du montage A (credit classique)
  const bd=dscrBand(r.dette>0?r.dscrMin:null), ok=el.filter(([,e])=>e[0]).map(([a])=>a.nom);
  let piste;
  if(d.objectif==="zerocapex")piste=
    "<h3>Piste prioritaire : PPA ou tiers-investissement</h3>"+
    "<p class='tnote'>Un investisseur finance, possède et exploite la centrale ; vous achetez le kWh produit, sans CAPEX. "+
    "L’économie dépend de l’écart entre votre tarif évité ("+dec(r.tarifMoyen,3)+" DH HT) et le prix proposé.</p>"+
    "<label class='field' style='margin-top:10px'>Prix du kWh proposé par l’investisseur (DH HT)"+
    "<input id='d_ppa' type='number' min='0' step='0.01' inputmode='decimal' placeholder='à demander à l’investisseur'></label>"+
    "<p class='tnote' id='d_ppaout'></p>"+
    "<p class='tnote'>GEFF III : une ESCO doit reverser intégralement la prime au bénéficiaire final. "+
    "À vérifier : le régime de la loi 82-21 applicable à une centrale exploitée par un tiers.</p>";
  else if(d.objectif==="primes")piste=
    "<h3>Piste prioritaire : crédit vert via une banque partenaire</h3>"+
    "<p class='tnote'>Dispositifs a priori ouverts : "+(ok.length?ok.join(", "):"aucun selon vos critères")+
    ". Les primes GEFF III et ISTIDAMA sont calculées sur le prêt et versées après vérification du projet : "+
    "le dossier s’ouvre avec la banque <b>avant</b> la commande des équipements.</p>"+
    "<p class='tnote'>Sans aucune prime, le projet affiche déjà un TRI de "+pct(r.tri)+" : une prime améliore la rentabilité, elle ne la crée pas.</p>";
  else piste=
    "<h3>Piste prioritaire : crédit vert bancaire</h3>"+
    "<p class='tnote'>Avec "+pct(SCEN[0].quotite,0)+" de dette à "+pct(SCEN[0].taux,2)+" sur "+SCEN[0].mat+
    " ans (montage A du cas d’étude), l’annuité est de "+mMAD(r.annuite)+" DH pour une économie de "+mMAD(r.ecoAn1)+
    " DH l’année 1. TRI actionnaire : "+pct(r.triAct)+".</p>"+
    (bd?"<p class='tnote'>DSCR min "+dec(r.dscrMin)+"x ("+DSCR_BASE_COURT+") : <b>"+bandPhrase(bd)+"</b>."+
      (bd.cls==="ok"?"":" Pour le remonter : allonger la maturité ou réduire la quotité (curseurs du tableau de bord).")+"</p>":"");
  $("d_montage").innerHTML="<div class='block'>"+piste+"</div>"+
    "<div class='block'><h3>Les quatre options</h3><div class='tscroll'><table class='txt'>"+
    "<thead><tr><th>Option</th><th>CAPEX pour vous</th><th>Propriétaire</th><th>Primes perçues par</th></tr></thead><tbody>"+
    "<tr><td>Fonds propres</td><td>100 %</td><td>Vous</td><td>Vous (Tatwir si éligible)</td></tr>"+
    "<tr><td>Crédit vert</td><td>"+pct(1-SCEN[0].quotite,0)+" d’apport</td><td>Vous</td><td>Vous (GEFF III, ISTIDAMA)</td></tr>"+
    "<tr><td>Leasing</td><td>Faible</td><td>Le bailleur</td><td>Vous (GEFF III couvre le leasing)</td></tr>"+
    "<tr><td>PPA / tiers-investissement</td><td>Aucun</td><td>L’investisseur</td><td>L’investisseur ou l’ESCO</td></tr>"+
    "</tbody></table></div></div>";
  const ppa=$("d_ppa");
  if(ppa)ppa.addEventListener("input",()=>{
    const v=ppa.value.trim()===""?null:+ppa.value;
    $("d_ppaout").textContent=v===null?"Indisponible — entrée manquante : prix du kWh PPA.":
      "Économie année 1 ≈ "+mMAD((r.tarifMoyen-v)*r.autoT)+" DH sur "+nf.format(Math.round(r.autoT/1000))+
      " MWh autoconsommés ("+(v<r.tarifMoyen?"écart de ":"surcoût de ")+dec(Math.abs(r.tarifMoyen-v),3)+" DH/kWh).";});
  if(ppa)ppa.dispatchEvent(new Event("input"));

  const pact=el.find(([a])=>a.id==="pact")[1][0], ist=el.find(([a])=>a.id==="istidama")[1][0];
  $("d_etapes").innerHTML=[
    "<b>Douze mois de factures</b> et si possible la courbe de charge : le profil utilisé ici est celui du cas d’étude.",
    "<b>Une simulation PVGIS</b> de "+ville+" : le productible utilisé est celui de Tanger.",
    pact?"<b>Le diagnostic énergétique</b> peut être pris en charge à 80 % par PACT’Décarbonation (à confirmer auprès de Maroc PME).":null,
    "<b>Le dossier de financement</b> s’ouvre avec la banque partenaire avant la commande des équipements.",
    ist?"<b>ISTIDAMA</b> : l’investissement doit être réalisé dans les 6 mois suivant le décaissement du prêt.":null,
    "<b>Le raccordement</b> : faire confirmer par le distributeur le régime applicable à "+nf.format(p.kwc)+" kWc (loi 82-21, section 01)."
  ].filter(Boolean).map(t=>"<li><span>"+t+"</span></li>").join("");

  // le tableau de bord n'accepte que ses plages de curseurs
  const kOk=p.kwc>=+$("kwc").min&&p.kwc<=+$("kwc").max, cOk=p.conso/1e6>=+$("conso").min&&p.conso/1e6<=+$("conso").max;
  $("d_dash").disabled=!(kOk&&cOk);
  $("d_dashnote").textContent=kOk&&cOk?
    "Le tableau de bord reprend votre puissance et votre consommation, arrondies au pas de ses curseurs : dette, DSCR, sensibilités et stress test y sont détaillés.":
    "Hors des plages du tableau de bord ("+$("kwc").min+" à "+nf.format(+$("kwc").max)+" kWc, "+$("conso").min+" à "+$("conso").max+" GWh/an).";
}

$("diagform").addEventListener("submit",e=>{
  e.preventDefault();
  const d=diagInputs(), err=$("d_err");
  if(!(d.facture>0)){err.textContent="Indiquez la facture mensuelle : elle fixe la consommation à couvrir.";$("d_facture").focus();return;}
  if(!(d.surface>0)){err.textContent="Indiquez la surface disponible : elle plafonne la puissance.";$("d_surface").focus();return;}
  const res=diagRun(d);
  if(!res){err.textContent="Surface insuffisante pour "+DIAG.kwcPas+" kWc (≈ "+nf.format(DIAG.kwcPas*DIAG.m2ParKwc)+" m²).";return;}
  err.textContent=""; diagLast={d:d,res:res};
  diagRender(d,res);
  $("diagform").hidden=true; $("diagout").hidden=false; diagStep(2);
  $("d_titre").focus();
});
$("d_reset").addEventListener("click",()=>{
  $("diagout").hidden=true; $("diagform").hidden=false; diagStep(1); $("d_facture").focus();});
$("d_print").addEventListener("click",()=>{
  diagStep(3);
  document.documentElement.classList.add("print-diag");
  window.print();});
window.addEventListener("afterprint",()=>document.documentElement.classList.remove("print-diag"));
$("d_dash").addEventListener("click",()=>{
  if(!diagLast)return;
  const {p}=diagLast.res;
  $("kwc").value=Math.round(p.kwc/100)*100;
  $("conso").value=Math.round(p.conso/1e6*2)/2;
  goTo("v4");});
