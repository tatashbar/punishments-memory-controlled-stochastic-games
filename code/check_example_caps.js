"use strict";
// Exact checks of the examples; no dependencies, no network. Usage: node check_example_caps.js [--fixtures]
// Prints exact counts; --fixtures prints inputs as JSON. Section 6 of the paper
// gives the proofs that use the checked identities.
const fixtures = {
  finite: {
    never:"0", states:["A","B","S"], requested:["A"], attained:["A","S"],
    w:["-1/2","-1","-1/2"], stationaryUpper:["-1/2","-3/4","-1/2"],
    opponentStop:["0","1/8","0"],
    rows: {
      A:{Stop:{r:"-1/2",P:["0","0","0"],join:"0"},
         Fast:{r:"0",P:["0","1","0"],join:"0"},
         Slow:{r:"0",P:["1/2","1/2","0"],join:"0"}},
      B:{Stop:{r:"-1",P:["0","0","0"],join:"1"},
         Continue:{r:"0",P:["0","1","0"],join:"-1"}},
      S:{Stop:{r:"-1/2",P:["0","0","0"],join:"0"},
         Continue:{r:"0",P:["1","0","0"],join:"0"}}
    }
  },
  hidden: {
    never:"0", inlet:"g", phase:["s0","s1","s2"], sink:"t",
    inletLabels:[0,1,2], inletMap:"s_(Jk-Jj mod 3)", inletTesterStop:"0", inletOppStop:"2",
    phaseCategories:["none","both","exactly_one"], phaseQ:["1","-1","2"],
    phaseW:["0","1","2"], sinkValue:"0", hiddenBothStop:"1/3",
    revealedCap:"1", adaptiveErasureCap:["1/3","2/3"], stationaryCap:"1",
    alphaExamples:["0","1/4","1/2","1"]
  },
  compact: {
    never:"0", states:["A","B","C","D"], controlInterval:["0","1"],
    P:{B:["0","1"],C:["0","1","-1"],D:["1","-2","1"]},
    A:{testerSolo:"0",opponentStopOrJoin:"1"},
    B:{testerSolo:"-1",opposingSolo:"-1",join:"1"},
    C:"1",D:"0", w:["0","-1","1","0"], adaptiveBQ:["0","1/4"],
    tightControl:"0"
  }
};
if(typeof process !== "undefined" && process.argv.includes("--fixtures")) {
  console.log(JSON.stringify(fixtures,null,2));
} else {
  const gcd=(a,b)=>{a=a<0n?-a:a;while(b){[a,b]=[b,a%b]}return a||1n;};
  class R {
    constructor(n,d){let p=String(n).split("/"); n=BigInt(p[0]); d=d===undefined?BigInt(p[1]||1):BigInt(d);
      if(!d)throw Error("division by zero");if(d<0n){n=-n;d=-d;}let k=gcd(n,d);this.n=n/k;this.d=d/k;}
    add(y){return new R(this.n*y.d+y.n*this.d,this.d*y.d);}
    neg(){return new R(-this.n,this.d);}
    sub(y){return this.add(y.neg());}
    mul(y){return new R(this.n*y.n,this.d*y.d);}
    eq(y){return this.n===y.n&&this.d===y.d;}
    lt(y){return this.n*y.d<y.n*this.d;}
    toString(){return this.d===1n?String(this.n):this.n+"/"+this.d;}
  }
  const r=x=>new R(x),Z=r(0),O=r(1),half=r("1/2");
  const tally={finite:0,hidden:0,compact:0};let group="finite";
  function ck(b,m){if(!b)throw Error(group+": "+m);tally[group]++;}
  const sum=x=>x.reduce((a,b)=>a.add(b),Z);
  const mix=(v,t,p)=>v.mul(O.sub(p)).add(t.mul(p));
  const dot=(p,u)=>sum(p.map((v,j)=>r(v).mul(u[j])));
  // Three-variable sparse polynomials over exact rationals. Exponents here <= 4.
  class Poly {
    constructor(t){this.t=new Map();for(const [k,c] of t){let v=(this.t.get(k)||Z).add(c);
      if(v.eq(Z))this.t.delete(k);else this.t.set(k,v);}}
    add(y){return new Poly([...this.t,...y.t]);}
    sub(y){return this.add(y.scale(-1));}
    scale(q){let v=r(q);return new Poly([...this.t].map(([k,c])=>[k,c.mul(v)]));}
    mul(y){let u=[];for(const [k,c] of this.t)for(const [l,d] of y.t){
      const z=[0,1,2].map(i=>Number(k[i])+Number(l[i]));if(z.some(e=>e>=10))throw Error("degree limit");
      u.push([z.join(""),c.mul(d)]);}return new Poly(u);}
    eq(y){return this.sub(y).t.size===0;}
  }
  const cp=q=>new Poly([["000",r(q)]]);
  const X=new Poly([["100",O]]),Y=new Poly([["010",O]]),T=new Poly([["001",O]]);
  const ONE=cp(1),sqr=p=>p.mul(p),fromCoeffs=(coef,p)=>coef.reduceRight((a,c)=>a.mul(p).add(cp(c)),cp(0));

  const f=fixtures.finite, w=f.w.map(r), v=f.stationaryUpper.map(r);
  const fRow=(s,a,q,u)=>{const row=f.rows[s][a];return mix(r(row.r).add(dot(row.P,u)),r(row.join),q);};
  const actions=s=>Object.keys(f.rows[s]);
  const exact=(s,a)=>fRow(s,a,Z,w);
  for(const s of f.states){
    const i=f.states.indexOf(s);
    ck(exact(s,"Stop").eq(w[i])&&exact(s,"Stop").lt(fRow(s,"Stop",O,w)),"Stop forces q=0 at w");
    for(const a of actions(s))ck(!v[i].lt(fRow(s,a,r(f.opponentStop[i]),v)),"actual stitched upper");
    ck(fRow(s,"Stop",r(f.opponentStop[i]),v).eq(v[i]),"actual used Stop attains stitched upper");
  }
  ck(exact("B","Continue").eq(r(-1))&&r(f.rows.B.Continue.P[1]).eq(O),"tight true negative B trap");
  ck(fRow("B","Continue",r("1/8"),v).eq(r("-25/32")),"actual B Wait comparison");
  for(const a of ["Fast","Slow"])ck(exact("A",a).lt(w[0])&&Z.lt(r(f.rows.A[a].P[1])),"strict live leakage");
  const Y0=["S","A"];
  const peelable=(s,set)=>actions(s).every(a=>!exact(s,a).eq(w[f.states.indexOf(s)]) ||
    sum(set.map(t=>r(f.rows[s][a].P[f.states.indexOf(t)]))).lt(O));
  ck(peelable("A",Y0)&&!peelable("S",Y0)&&peelable("S",["S"]),"true ordered peel A then S");
  ck(!peelable("B",["B"])&&peelable("A",["A"]),"minimal fixed-state flags");

  group="hidden";
  const h=fixtures.hidden;
  for(const d of h.inletLabels){
    const actualPairs=h.inletLabels.flatMap(j=>h.inletLabels.map(k=>[j,k])).filter(([j,k])=>(k-j+3)%3===d);
    ck(actualPairs.length===3&&new Set(actualPairs.map(([j])=>j)).size===3,"each public difference leaves Jj uniform");
    ck(actualPairs.filter(([j])=>j===0).length===1&&actualPairs.every(([j,k])=>(k-d+3)%3===j),
       "joint hidden bit is genuinely inferable from own executed label");
  }
  const hiddenPay=(cash,x,y)=>ONE.sub(x).sub(y).scale(cash[0]).add(x.scale(cash[1])).add(y.scale(cash[2]));
  const hQ=hiddenPay(h.phaseQ,X,Y),hW=hiddenPay(h.phaseW,X,Y);
  ck(hQ.add(hW.scale(2)).eq(ONE.add(Y.scale(5))),"symbolic correlated lower 3 max>=1+5·mixed");
  const a=r(h.hiddenBothStop),diag=[O.sub(a),a,Z];
  ck(dot(h.phaseQ,diag).eq(a)&&dot(h.phaseW,diag).eq(a),"actual correlated phase realizes 1/3");
  const y=X.mul(Y),s=X.add(Y),z=s.sub(y.scale(2));
  ck(sqr(s).sub(y.scale(4)).eq(sqr(X.sub(Y))),"product AM–GM identity");
  const pQ=hiddenPay(h.phaseQ,y,z),pW=hiddenPay(h.phaseW,y,z);
  ck(pQ.eq(ONE.add(s).sub(y.scale(4)))&&pW.eq(s.scale(2).sub(y.scale(3))),"actual product phase formulas");
  ck(T.scale(4).sub(sqr(T).scale(3)).sub(ONE).eq(ONE.sub(T).mul(T.scale(3).sub(ONE))),
    "symbolic lower W−1 when sqrt(y)>1/2");
  const erase=fromCoeffs(h.adaptiveErasureCap,X);
  ck(erase.eq(X.add(ONE.sub(X).scale("1/3")))&&ONE.sub(erase).eq(ONE.sub(X).scale("2/3")),
    "symbolic mixture and exact information gap");
  const exactErasure=["1/3","1/2","2/3","1"];
  h.alphaExamples.forEach((x,i)=>ck(r(h.adaptiveErasureCap[0]).add(r(x).mul(r(h.adaptiveErasureCap[1]))).eq(r(exactErasure[i])),"exact rational erasure row"));

  group="compact";
  const c=fixtures.compact;
  const pB=fromCoeffs(c.P.B,X),pC=fromCoeffs(c.P.C,X),pD=fromCoeffs(c.P.D,X);
  ck(pB.add(pC).add(pD).eq(ONE)&&pC.eq(X.mul(ONE.sub(X)))&&pD.eq(sqr(ONE.sub(X))),
     "actual polynomial transition row: normalized/nonnegative on [0,1]");
  const q=fromCoeffs(c.adaptiveBQ,X);
  const bQ=cp(c.B.testerSolo).mul(ONE.sub(q)).add(cp(c.B.join).mul(q));
  ck(bQ.eq(cp(-1).add(X.scale("1/2"))),"actual B cap after public x and genuine B arrival");
  const Bell=pB.scale(c.w[1]).add(pC.scale(c.w[2])).add(pD.scale(c.w[3]));
  ck(Bell.eq(sqr(X).scale(-1))&&pB.eq(X),"symbolic strict slack x² with actual leakage x");
  ck(pB.mul(bQ).add(pC).eq(sqr(X).scale("-1/2")),"adaptive genuine row identity");
  const stationary=Bell.add(X.mul(Y)); // Y=actual positive outside excess delta.
  ck(stationary.eq(X.mul(Y).sub(sqr(X))),"stationary violation polynomial");
  const x=Y.scale("1/2");
  ck(x.mul(Y).sub(sqr(x)).eq(sqr(Y).scale("1/4")),"legal best-response x=delta/2 gives delta²/4");
  const fixedBQ=cp(c.B.testerSolo).mul(ONE.sub(T)).add(cp(c.B.join).mul(T));
  ck(fixedBQ.eq(cp(-1).add(T.scale(2))),"generic B fresh q: actual double-Stop payoff yields −1+2q");
  const fixedBW=cp(c.B.opposingSolo).mul(T).add(ONE.sub(T).mul(fixedBQ));
  ck(fixedBQ.sub(fixedBW).eq(sqr(T).scale(2)),"symbolic B upper residual 2q² for genuine q>0");

  console.log(JSON.stringify({exactChecks:tally, finite:{w:f.w,attained:f.attained,orderedPeel:["A","S"],trap:["B"]},
    hidden:{fullReveal:h.revealedCap,erasureAffine:h.adaptiveErasureCap,stationary:h.stationaryCap},
    compact:{adaptiveA:"0",BInfimum:"-1 (unattained)",noStationaryA:true,slackCoeffs:["0","0","1"],
    leakCoeffs:["0","1"]}}));
}
