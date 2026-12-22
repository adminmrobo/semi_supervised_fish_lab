import pandas as pd, numpy as np, json, sys
d=pd.read_csv(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','data','fish_market.csv'))
o=d[d.weight_g>0].copy()
o['hr']=100*o.height_cm/o.length3_cm
def data(species):
    s=o[o.species.isin(species)].reset_index(drop=True)
    X=s[['hr','length3_cm']].values.astype(float); y=s.species.map({k:i for i,k in enumerate(species)}).values
    return s,X,y
def split(y,rng,ntest_frac=0.25):
    te=[];
    for c in np.unique(y):
        idx=np.where(y==c)[0]; rng.shuffle(idx); te+=list(idx[:max(1,round(len(idx)*ntest_frac))])
    te=np.array(sorted(te)); tr=np.array([i for i in range(len(y)) if i not in set(te)])
    return tr,te
def centers(X,y,K): return np.array([X[y==c].mean(0) for c in range(K)])
def predict(C,X,sc):
    D=np.sqrt((((X[:,None,:]-C[None])/sc)**2).sum(-1)); o=np.argsort(D,1)
    d1=D[np.arange(len(X)),o[:,0]]; d2=D[np.arange(len(X)),o[:,1]]
    return o[:,0], 1-d1/d2
def selftrain(X,y,lab,unl,K,t,sc,maxit=20):
    L=list(lab); yl={i:y[i] for i in lab}; U=list(unl); hist=[]
    for it in range(maxit):
        C=centers(X[L],np.array([yl[i] for i in L]),K)
        if not U: break
        p,cf=predict(C,X[U],sc); add=[(U[j],p[j]) for j in range(len(U)) if cf[j]>=t]
        if not add: break
        wrong=sum(1 for i,pp in add if pp!=y[i])
        hist.append((len(add),wrong))
        for i,pp in add: yl[i]=pp; L.append(i)
        U=[i for i in U if i not in yl]
    C=centers(X[L],np.array([yl[i] for i in L]),K)
    return C,hist,len(L)-len(lab),sum(1 for i in L if yl[i]!=y[i])
def spread(X,y,lab,unl,sc):
    # 이웃 따라 퍼뜨리기: 라벨 있는 점에 가장 가까운 라벨 없는 점부터 하나씩 라벨을 받는다
    Z=X/sc; yl={i:y[i] for i in lab}; U=set(unl); order=[]
    while U:
        Ul=list(U); Ll=list(yl)
        D=np.sqrt(((Z[Ul][:,None]-Z[Ll][None])**2).sum(-1)); a,b=np.unravel_index(D.argmin(),D.shape)
        i=Ul[a]; yl[i]=yl[Ll[b]]; U.remove(i); order.append((i,Ll[b]))
    return yl,order
def knn_pred(X,yl,Xq,sc,k=1):
    L=list(yl); Z=X[L]/sc; D=np.sqrt(((Xq/sc)[:,None]-Z[None])**2).sum(-1) if False else np.sqrt((((Xq/sc)[:,None]-Z[None])**2).sum(-1))
    nn=np.argsort(D,1)[:,:k]; lab=np.array([yl[i] for i in L])
    return np.array([np.bincount(lab[r],minlength=10).argmax() for r in nn])
def conf1nn(Z,yl,q):
    L=list(yl); lab=np.array([yl[i] for i in L]); D=np.sqrt(((Z[q][:,None]-Z[L][None])**2).sum(-1))
    out=[]
    for r in D:
        j=r.argmin(); c=lab[j]; d1=r[j]; d2=r[lab!=c].min() if (lab!=c).any() else np.inf
        out.append((c,1-d1/d2))
    return out
def st1nn(X,y,lab,unl,sc,t,maxit=100):
    Z=X/sc; yl={i:y[i] for i in lab}; U=list(unl); rounds=[]
    while U:
        pc=conf1nn(Z,yl,U)
        add=[(U[j],c) for j,(c,cf) in enumerate(pc) if cf>=t]
        if not add: break
        rounds.append((len(add),sum(c!=y[i] for i,c in add)))
        for i,c in add: yl[i]=c
        U=[i for i in U if i not in yl]
        if len(rounds)>=maxit: break
    return yl,rounds,U
