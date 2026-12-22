/* 반지도학습 계산 엔진 — 외부 라이브러리 없음. 거리는 '보통 퍼진 폭(표준편차)'으로 나눈 같은 눈금에서 잰다. */
var SSL = (function(){
  function dist(X, sc, i, j){ var a=(X[i][0]-X[j][0])/sc[0], b=(X[i][1]-X[j][1])/sc[1]; return Math.sqrt(a*a+b*b); }
  function distP(X, sc, p, j){ var a=(p[0]-X[j][0])/sc[0], b=(p[1]-X[j][1])/sc[1]; return Math.sqrt(a*a+b*b); }
  /* 라벨 있는 물고기 L(번호), Lc(종) 중 가장 가까운 것: 종 c, 거리 d1, 다른 종 중 가장 가까운 거리 d2, 확신도 1 - d1/d2 */
  function conf(X, sc, L, Lc, i){
    var bj=-1, bd=Infinity;
    for (var k=0;k<L.length;k++){ var d=dist(X,sc,i,L[k]); if (d<bd){ bd=d; bj=k; } }
    var c=Lc[bj], d2=Infinity, j2=-1;
    for (k=0;k<L.length;k++){ if (Lc[k]!==c){ var e=dist(X,sc,i,L[k]); if (e<d2){ d2=e; j2=k; } } }
    return {c:c, d1:bd, d2:d2, near:L[bj], near2:j2>=0?L[j2]:-1, cf: isFinite(d2) ? 1-bd/d2 : 1};
  }
  /* 시험: 라벨 있는 물고기 중 가장 가까운 한 마리의 종을 따른다 */
  function test(X, y, sc, L, Lc, te){
    var ok=0, miss=[];
    for (var t=0;t<te.length;t++){
      var i=te[t], bj=-1, bd=Infinity;
      for (var k=0;k<L.length;k++){ var d=dist(X,sc,i,L[k]); if (d<bd){ bd=d; bj=k; } }
      if (Lc[bj]===y[i]) ok++; else miss.push(i);
    }
    return {ok:ok, n:te.length, miss:miss};
  }
  /* 가짜 라벨 반복: 확신도가 문턱 이상인 것만 붙이고, 붙인 것까지 넣어 다시 계산 */
  function selfTrain(X, y, sc, lab, unl, th, maxRounds){
    var L=lab.slice(), Lc=lab.map(function(i){return y[i];}), U=unl.slice(), rounds=[], added=[];
    maxRounds = maxRounds || 100;
    while (U.length && rounds.length<maxRounds){
      var add=[];
      for (var u=0;u<U.length;u++){ var r=conf(X,sc,L,Lc,U[u]); if (r.cf>=th-1e-12) add.push([U[u], r.c]); }
      if (!add.length) break;
      var wrong=0, set={};
      add.forEach(function(a){ L.push(a[0]); Lc.push(a[1]); set[a[0]]=1; if (a[1]!==y[a[0]]) wrong++; added.push({i:a[0], c:a[1], round:rounds.length+1}); });
      rounds.push({n:add.length, wrong:wrong});
      U=U.filter(function(i){return !set[i];});
    }
    var wrongAll=0; added.forEach(function(a){ if (a.c!==y[a.i]) wrongAll++; });
    return {L:L, Lc:Lc, left:U, rounds:rounds, added:added, wrong:wrongAll};
  }
  /* 이웃 따라 퍼뜨리기: 라벨 있는 물고기에 가장 가까운 라벨 없는 물고기부터 한 마리씩 그 종을 받는다 */
  function spread(X, y, sc, lab, unl, seedLabels){
    var L=lab.slice(), Lc=lab.map(function(i,k){ return seedLabels ? seedLabels[k] : y[i]; });
    var U=unl.slice().sort(function(a,b){return a-b;}), best=[], from=[], order=[];
    for (var u=0;u<U.length;u++){ best[u]=Infinity; from[u]=-1; for (var k=0;k<L.length;k++){ var d=dist(X,sc,U[u],L[k]); if (d<best[u]){ best[u]=d; from[u]=k; } } }
    var alive=U.map(function(){return true;}), left=U.length;
    while (left){
      var bu=-1, bd=Infinity;
      for (u=0;u<U.length;u++) if (alive[u] && best[u]<bd){ bd=best[u]; bu=u; }
      var i=U[bu], c=Lc[from[bu]]; order.push({i:i, src:L[from[bu]], c:c, d:bd});
      L.push(i); Lc.push(c); alive[bu]=false; left--;
      var kk=L.length-1;
      for (u=0;u<U.length;u++) if (alive[u]){ var e=dist(X,sc,U[u],i); if (e<best[u]){ best[u]=e; from[u]=kk; } }
    }
    var wrong=0; order.forEach(function(o){ if (o.c!==y[o.i]) wrong++; });
    return {L:L, Lc:Lc, order:order, wrong:wrong};
  }
  /* 무작위로 다시 나누기: 종마다 4분의 1은 시험용, 나머지 중 종마다 1마리만 라벨 */
  function draw(y, K, rng){
    var te=[], tr=[], lab=[];
    for (var c=0;c<K;c++){
      var idx=[]; for (var i=0;i<y.length;i++) if (y[i]===c) idx.push(i);
      for (var a=idx.length-1;a>0;a--){ var b=Math.floor(rng()*(a+1)), t=idx[a]; idx[a]=idx[b]; idx[b]=t; }
      var nt=Math.max(1, Math.round(idx.length*0.25));
      te=te.concat(idx.slice(0,nt)); var rest=idx.slice(nt); tr=tr.concat(rest);
      lab.push(rest[Math.floor(rng()*rest.length)]);
    }
    var isLab={}; lab.forEach(function(i){isLab[i]=1;});
    var unl=tr.filter(function(i){return !isLab[i];}).sort(function(a,b){return a-b;});
    te.sort(function(a,b){return a-b;}); tr.sort(function(a,b){return a-b;});
    return {te:te, tr:tr, lab:lab, unl:unl};
  }
  function stdOf(X, idx){
    var sc=[0,0];
    for (var f=0;f<2;f++){ var m=0; idx.forEach(function(i){m+=X[i][f];}); m/=idx.length; var v=0; idx.forEach(function(i){v+=(X[i][f]-m)*(X[i][f]-m);}); sc[f]=Math.sqrt(v/idx.length); }
    return sc;
  }
  /* 여러 번 다시 뽑아 평균 내기 */
  function many(D, N, seed, th){
    var rng = (typeof LAB!=='undefined' ? LAB.rng : RNG)(seed), K=D.sp.length, s={sup:0, st:0, sp:0, all:0, stw:0, spw:0, n:0, unl:0};
    for (var r=0;r<N;r++){
      var d=draw(D.y, K, rng), sc=stdOf(D.X, d.tr), n=d.te.length;
      s.sup += test(D.X,D.y,sc,d.lab,d.lab.map(function(i){return D.y[i];}),d.te).ok/n;
      var st=selfTrain(D.X,D.y,sc,d.lab,d.unl,th); s.st += test(D.X,D.y,sc,st.L,st.Lc,d.te).ok/n; s.stw += st.wrong;
      var sp=spread(D.X,D.y,sc,d.lab,d.unl); s.sp += test(D.X,D.y,sc,sp.L,sp.Lc,d.te).ok/n; s.spw += sp.wrong;
      s.all += test(D.X,D.y,sc,d.tr,d.tr.map(function(i){return D.y[i];}),d.te).ok/n;
      s.unl += d.unl.length;
    }
    ['sup','st','sp','all','stw','spw','unl'].forEach(function(k){ s[k]/=N; }); s.n=N;
    return s;
  }
  return {dist:dist, distP:distP, conf:conf, test:test, selfTrain:selfTrain, spread:spread, draw:draw, stdOf:stdOf, many:many};
})();
if (typeof module!=='undefined') module.exports = SSL;
