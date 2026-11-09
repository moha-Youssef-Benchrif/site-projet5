
const PROD=[[0,0,0,0,0,0,0,0.00135488,0.00433041,0.00687088,0.00872106,0.00969508,0.00969508,0.00872106,0.00687088,0.00433041,0.00135488,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0.00237777,0.00493038,0.00706324,0.00859477,0.00939458,0.00939458,0.00859477,0.00706324,0.00493038,0.00237777,0,0,0,0,0,0,0],[0,0,0,0,0,0,0.00110487,0.0039002,0.00641921,0.00848341,0.00994657,0.010705,0.010705,0.00994657,0.00848341,0.00641921,0.0039002,0.00110487,0,0,0,0,0,0],[0,0,0,0,0,0,0.00254907,0.005063,0.00727879,0.00906596,0.0103193,0.010965,0.010965,0.0103193,0.00906596,0.00727879,0.005063,0.00254907,0,0,0,0,0,0],[0,0,0,0,0,0.00114851,0.00366584,0.00599648,0.00802172,0.00963843,0.0107643,0.0113419,0.0113419,0.0107643,0.00963843,0.00802172,0.00599648,0.00366584,0.00114851,0,0,0,0,0],[0,0,0,0,0,0.00177356,0.00425552,0.00653527,0.0085045,0.0100696,0.0111563,0.0117128,0.0117128,0.0111563,0.0100696,0.0085045,0.00653527,0.00425552,0.00177356,0,0,0,0,0],[0,0,0,0,0,0.00152883,0.00408936,0.00644945,0.0084934,0.010121,0.0112526,0.0118326,0.0118326,0.0112526,0.010121,0.0084934,0.00644945,0.00408936,0.00152883,0,0,0,0,0],[0,0,0,0,0,0.00044841,0.00318682,0.00574885,0.0079927,0.00979418,0.0110536,0.0117012,0.0117012,0.0110536,0.00979418,0.0079927,0.00574885,0.00318682,0.00044841,0,0,0,0,0],[0,0,0,0,0,0,0.00177363,0.004584,0.00709272,0.0091347,0.0105756,0.0113205,0.0113205,0.0105756,0.0091347,0.00709272,0.004584,0.00177363,0,0,0,0,0,0],[0,0,0,0,0,0,0.00010187,0.00308832,0.00582758,0.00810041,0.00972488,0.010571,0.010571,0.00972488,0.00810041,0.00582758,0.00308832,0.00010187,0,0,0,0,0,0],[0,0,0,0,0,0,0,0.00166551,0.0045485,0.00699456,0.00876872,0.00970056,0.00970056,0.00876872,0.00699456,0.0045485,0.00166551,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0.00095629,0.00392178,0.00647279,0.00833972,0.00932527,0.00932527,0.00833972,0.00647279,0.00392178,0.00095629,0,0,0,0,0,0,0]];
const CONS=[[0.00161865,0.00161865,0.00161865,0.00161865,0.00161865,0.00161865,0.0032373,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.0032373,0.00161865],[0.00149086,0.00149086,0.00149086,0.00149086,0.00149086,0.00149086,0.00298173,0.00425961,0.00425961,0.00425961,0.00425961,0.00425961,0.00425961,0.00425961,0.00425961,0.00425961,0.00425961,0.00425961,0.00425961,0.00425961,0.00425961,0.00425961,0.00298173,0.00149086],[0.00166721,0.00166721,0.00166721,0.00166721,0.00166721,0.00166721,0.00333442,0.00476388,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00333442,0.00166721],[0.00165102,0.00165102,0.00165102,0.00165102,0.00165102,0.00165102,0.00330205,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00330205,0.00165102],[0.00161865,0.00161865,0.00161865,0.00161865,0.00161865,0.00161865,0.0032373,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.0032373,0.00161865],[0.00158628,0.00158628,0.00158628,0.00158628,0.00158628,0.00158628,0.00317256,0.00453222,0.00453222,0.00453222,0.00453222,0.00453222,0.00453222,0.00453222,0.00453222,0.00453222,0.00453222,0.00453222,0.00453222,0.00453222,0.00453222,0.00453222,0.00317256,0.00158628],[0.00153772,0.00153772,0.00153772,0.00153772,0.00153772,0.00153772,0.00307544,0.00439348,0.00439348,0.00439348,0.00439348,0.00439348,0.00439348,0.00439348,0.00439348,0.00439348,0.00439348,0.00439348,0.00439348,0.00439348,0.00439348,0.00439348,0.00307544,0.00153772],[0.00097119,0.00097119,0.00097119,0.00097119,0.00097119,0.00097119,0.00194238,0.00277483,0.00277483,0.00277483,0.00277483,0.00277483,0.00277483,0.00277483,0.00277483,0.00277483,0.00277483,0.00277483,0.00277483,0.00277483,0.00277483,0.00277483,0.00194238,0.00097119],[0.00161865,0.00161865,0.00161865,0.00161865,0.00161865,0.00161865,0.0032373,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.00462472,0.0032373,0.00161865],[0.00166721,0.00166721,0.00166721,0.00166721,0.00166721,0.00166721,0.00333442,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00476346,0.00333442,0.00166721],[0.00165102,0.00165102,0.00165102,0.00165102,0.00165102,0.00165102,0.00330205,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00471721,0.00330205,0.00165102],[0.00148916,0.00148916,0.00148916,0.00148916,0.00148916,0.00148916,0.00297832,0.00425474,0.00425474,0.00425474,0.00425474,0.00425474,0.00425474,0.00425474,0.00425474,0.00425474,0.00425474,0.00425474,0.00425474,0.00425474,0.00425474,0.00425474,0.00297832,0.00148916]];
const SCEN=[
 {id:1,name:"A · Corporate",short:"A",quotite:.70,taux:.0465,mat:10,diff:1,frais:.005,struct:0,dsraM:0,prime:0},
 {id:2,name:"B · SPV",short:"B",quotite:.75,taux:.0500,mat:15,diff:1,frais:.015,struct:400000,dsraM:6,prime:0},
 {id:3,name:"C · Prêt vert",short:"C",quotite:.75,taux:.0350,mat:12,diff:1,frais:.010,struct:150000,dsraM:6,prime:0,
  aide:{nom:"Tamwilcom Green Invest",accordee:false}}];
const N=25, IS=.20, R=.07, KE=.02939+.90*.065, TAUX_MARCHE=.0465, PLAFOND=.20,
      TURD=.0607, RACHAT_P=.21, RACHAT_HP=.18, DUREE_AMORT=20, AN_REMPL=13,
      OM=.015, ASSUR=.004, IDX_OM=.02, IDX_TARIF=.02, PERTE1=.015, DEGR=.005,
      ETUDES=.05, TVA=.20, COUT_REMPL=.10, RATIO_P=1.1798/.8418, RATIO_HC=.6165/.8418;
const posteH=h=>(h>=17&&h<=21)?"P":((h>=7&&h<=16)?"HP":"HC");
const posteE=h=>(h>=18&&h<=22)?"P":((h>=7&&h<=17)?"HP":"HC");

function engine(p,sc){
  const prodAn1=p.kwc*p.prodspec*p.pr*(1-PERTE1)*(1-p.chocp);
  const auto={P:0,HP:0,HC:0},exc={P:0,HP:0,HC:0};let autoT=0;
  for(let m=0;m<12;m++){const win=(m<3||m>8);
    for(let h=0;h<24;h++){
      const pk=PROD[m][h]*prodAn1,ck=CONS[m][h]*p.conso;
      const a=Math.min(pk,ck),ps=win?posteH(h):posteE(h);
      auto[ps]+=a;exc[ps]+=pk-a;autoT+=a;}}
  const excT=Math.max(0,prodAn1-autoT);
  const inject=Math.min(excT,prodAn1*PLAFOND);
  const prixMoy=excT>0?(exc.P*RACHAT_P+(exc.HP+exc.HC)*RACHAT_HP)/excT:RACHAT_HP;
  const tP=p.tarif*RATIO_P,tHP=p.tarif,tHC=p.tarif*RATIO_HC,kt=1-p.choct;
  const ecoAn1=(auto.P*tP+auto.HP*tHP+auto.HC*tHC)*kt;
  const revAn1=inject*prixMoy*kt, resAn1=-inject*TURD;
  const tarifMoyen=autoT>0?(auto.P*tP+auto.HP*tHP+auto.HC*tHC)/autoT:0;

  const capexEq=p.kwc*p.capex*(1+p.chocc), capexHT=capexEq*(1+ETUDES), tva=capexHT*TVA;
  const dette=capexHT*sc.quotite, taux=sc.taux+p.choci, n2=Math.max(1,sc.mat-sc.diff);
  const annuite=dette>0?taux*dette/(1-Math.pow(1+taux,-n2)):0;
  const dsra=sc.dsraM/12*annuite, frais=dette*sc.frais;
  const besoin=capexHT+frais+sc.struct+dsra, fp=besoin-dette-sc.prime;

  const y={prod:[0],cfads:[0],service:[0],dscr:[null],ebitda:[0],fcff:[-capexHT-tva],
           fa:[-fp+sc.prime],interets:[0],df:[1],couts:[0]};
  let cap=dette, stock=frais+sc.struct, creancePrev=tva, dsraPrev=dsra;
  for(let t=1;t<=N;t++){
    const deg=Math.pow(1-DEGR,t-1), idx=Math.pow(1+IDX_TARIF,t-1), io=Math.pow(1+IDX_OM,t-1);
    const prod=prodAn1*deg;
    const produits=ecoAn1*deg*idx+revAn1*deg+resAn1*deg;
    const om=-capexHT*OM*io*(1+p.chocom), as=-capexHT*ASSUR*io;
    const rempl=(t===AN_REMPL)?-capexEq*COUT_REMPL*io:0;
    const ebitda=produits+om+as+rempl;
    const dot=t<=DUREE_AMORT?capexHT/DUREE_AMORT:0;
    const capDeb=cap, int_=capDeb*taux;
    let remb=0; if(t>sc.diff&&t<=sc.mat) remb=Math.min(capDeb,annuite-int_);
    cap=Math.max(0,capDeb-remb);
    const creance=t<=1?tva:0, intTva=creancePrev*taux;
    const rai=ebitda-dot-int_-intTva;
    const imput=Math.min(stock,Math.max(0,rai));
    const base=Math.max(0,rai-imput), isPaye=-base*IS;
    stock=stock-imput+Math.max(0,-rai);
    const cfads=ebitda+isPaye-intTva, service=int_+remb;
    const dsraNow=t<=sc.mat?dsra:0;
    const dBFR=-(creance-creancePrev);
    const isUnlev=-Math.max(0,ebitda-dot)*IS;
    y.prod.push(prod); y.ebitda.push(ebitda); y.interets.push(int_);
    y.cfads.push(cfads); y.service.push(service);
    y.dscr.push(service>1?cfads/service:null);
    y.fcff.push(ebitda+isUnlev+dBFR);
    y.fa.push(cfads-service-(dsraNow-dsraPrev));
    y.df.push(1/Math.pow(1+R,t));
    y.couts.push(-(om+as+rempl));
    creancePrev=creance; dsraPrev=dsraNow;
  }
  const van=y.fcff.reduce((s,v,t)=>s+v/Math.pow(1+R,t),0);
  const vanAct=y.fa.reduce((s,v,t)=>s+v/Math.pow(1+KE,t),0);
  const dscrs=y.dscr.filter(v=>v!==null);
  const dscrMin=dscrs.length?Math.min(...dscrs):0;
  const sansRempl=y.dscr.filter((v,t)=>v!==null&&t!==AN_REMPL);
  const lcoeNum=capexHT+y.couts.reduce((s,v,t)=>t?s+v*y.df[t]:s,0);
  const lcoeDen=y.prod.reduce((s,v,t)=>t?s+v*y.df[t]:s,0);
  let cum=0,pay=0; for(let t=0;t<=N;t++){cum+=y.fcff[t]*y.df[t]; if(cum<0)pay=t+1;}
  const bouclier=y.interets.reduce((s,v,t)=>t?s+v*y.df[t]:s,0)*IS;
  let encours=dette,bonifV=0;
  for(let t=1;t<=N;t++){ if(t<=sc.mat){ bonifV+=encours*(TAUX_MARCHE-taux)*(1-IS)*y.df[t];
      let i2=encours*taux,r2=(t>sc.diff)?Math.min(encours,annuite-i2):0; encours=Math.max(0,encours-r2);} }
  return {prodAn1,autoT,excT,inject,tauxAuto:prodAn1>0?autoT/prodAn1:0,
    couverture:p.conso>0?autoT/p.conso:0,ecoAn1,tarifMoyen,capexHT,dette,fp,taux,annuite,
    van,vanAct,tri:irr(y.fcff),triAct:irr(y.fa),dscrMin,
    dscrSansRempl:sansRempl.length?Math.min(...sansRempl):0,
    lcoe:lcoeDen>0?lcoeNum/lcoeDen:0,payback:pay,
    apv:{base:van,bouclier,bonif:bonifV,prime:sc.prime,frais:-(frais+sc.struct),
         total:van+bouclier+bonifV+sc.prime-(frais+sc.struct)},y};
}
// bande DSCR de x (DSCR_BANDS dans 01-data.js) ; null s'il n'y a pas de dette
function dscrBand(x){
  if(x===null||!isFinite(x))return null;
  return DSCR_BANDS.find(b=>(b.min===undefined||x>=b.min)&&(b.max===undefined||x<b.max));}
// une aide non accordee ne compte pas : le montage est reevalue au taux de marche
function sansAide(sc){
  return sc.aide&&!sc.aide.accordee?Object.assign({},sc,{taux:TAUX_MARCHE,aide:null}):sc;}
// classement des montages sur l'APV hors aide non accordee, du meilleur au moins bon
function classement(p){
  return SCEN.map((sc,i)=>({i:i,apv:engine(p,sansAide(sc)).apv.total}))
    .sort((a,b)=>b.apv-a.apv);}
function irr(f){let lo=-0.9,hi=2,fn=r=>f.reduce((s,v,t)=>s+v/Math.pow(1+r,t),0);
  if(fn(lo)*fn(hi)>0)return 0;
  for(let i=0;i<120;i++){const m=(lo+hi)/2;(fn(lo)*fn(m)<=0)?hi=m:lo=m;}return (lo+hi)/2;}

