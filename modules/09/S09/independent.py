"""Independent likelihood maximization with a natural spline interpolation basis."""
import numpy as np, json, os
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import chi2,norm
from pathlib import Path
os.chdir(Path(__file__).parent/'examples')
D=np.genfromtxt('simulated.csv',delimiter=',',skip_header=1)
def basis(x):
    k=np.array([11.5,20.5,29.5,38.5])
    f=CubicSpline(k,np.eye(4),bc_type='natural')
    t=np.clip(x,k[0],k[-1])
    return (f(t)+(x-t)[:,None]*f(t,1))[:,1:]
def X(x,z,g,key):
    v=(x-20)/5
    a=[np.ones(len(x))] if kind=='logit' else []
    a.extend(basis(x).T if key=='spline' else [v])
    if key!='crude':a.append(z)
    if key not in ('g0','g1','crude'):a.append(g)
    if key=='interaction':a.append(v*g)
    return np.stack(a,axis=1)
def fit(key):
    x,z,g,t,y=D.T
    use={'g0':g==0,'g1':g==1,'trimmed':(x>=11.5)&(x<=38.5)}.get(key,np.ones(len(x),bool))
    x,z,g,t,y=D[use].T
    A=X(x,z,g,key)
    if kind=='cox':
        mask=(t[None,:]>=t[y==1,None]).astype(float)
    def fn(b):
        u=A@b
        if kind=='logit':
            p=expit(u)
            return np.logaddexp(0,u).sum()-y@u,A.T@(p-y),A.T@((p*(1-p))[:,None]*A)
        W=mask*np.exp(u)[None,:]
        S=W.sum(axis=1)
        P=W/S[:,None]
        M=P@A
        return np.log(S).sum()-y@u,M.sum(axis=0)-y@A,A.T@(P.sum(axis=0)[:,None]*A)-M.T@M
    o=minimize(lambda b:fn(b)[0],np.zeros(A.shape[1]),method='trust-exact',jac=lambda b:fn(b)[1],hess=lambda b:fn(b)[2],options={'gtol':1e-8})
    ll,score,inf=fn(o.x)
    assert np.max(np.abs(score))<2e-5
    return -ll,o.x,np.linalg.inv(inf)
def check(a,b):
    np.testing.assert_allclose(a,b,rtol=2e-6,atol=2e-7)
def ci(v,s):
    return v+np.array([0,-1,1])*norm.ppf(.975)*s
for kind in ['logit','cox']:
    d=json.load(open(kind+'.json'))
    results={k:fit(k) for k in d['models']}
    for k,(ll,b,cov) in results.items():
        check(ll,d['models'][k]['log'])
        if k!='spline':
            check(b,d['models'][k]['coef'])
            check(cov,d['models'][k]['cov'])
        print(kind,k,'PASS')
    for f in d['forest']:
        ll,b,cov=results[f['key']]
        j=int(kind=='logit')
        check(np.exp(ci(b[j],np.sqrt(cov[j,j]))),f['ci'])
    for k,df,name in [('interaction',1,'interaction'),('spline',2,'nonlinear')]:
        check(chi2.sf(2*(results[k][0]-results['adjusted'][0]),df),d[name])
    ll,b,V=results['spline']
    def mat(t):
        return X(np.full(len(D),t),D[:,1],D[:,2],'spline')
    for x,*val in d['curve']:
        a=mat(x)[0]-mat(20)[0]
        check(np.exp(ci(a@b,np.sqrt(a@V@a))),val)
    print(kind,'PASS 5 forest intervals, 2 likelihood-ratio tests, 61 pointwise spline intervals')
    if kind=='logit':
        def risk(u):
            a,bp=[expit(mat(t)@u).mean() for t in (20,25)]
            return np.array([a,bp,bp-a,np.log(bp/a)])
        vals=risk(b)
        delta=1e-5*np.eye(len(b))
        grad=np.stack([(risk(b+v)-risk(b-v))/2e-5 for v in delta],axis=1)
        sd=np.sqrt(np.diag(grad@V@grad.T))
        std=d['standard']
        check(vals[:2],[std['from'],std['to']])
        check(ci(vals[2],sd[2]),std['rd'])
        check(np.exp(ci(vals[3],sd[3])),std['rr'])
        print('PASS marginal risks and RD/RR confidence intervals')
