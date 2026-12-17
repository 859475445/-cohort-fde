"""Optional independent Monte Carlo check. Requires NumPy only."""
import numpy as np
rng=np.random.default_rng(20261217)
t=np.array([-2.,-1.,0.,1.,2.])
w=np.array([.1,.2,.4,.2,.1])
for total in [6740,4500]:
 for rr in [.9,1.0]:
    n=rng.multinomial(total,w,size=20000)
    y=rng.binomial(n,.08*rr**t)
    beta=np.zeros((len(n),2));beta[:,0]=np.log(.08)
    X=np.column_stack((np.ones(5),t))
    for i in range(10):
        mu=np.exp(beta@X.T)
        A=np.einsum('ij,ik,ni->njk',X,X,n*mu)
        inv=np.linalg.inv(A)
        step=np.einsum('nij,nj->ni',inv,(y-n*mu)@X)
        beta+=step
    assert np.max(abs(step))<1e-8
    meat=y*(1-mu)**2+(n-y)*mu**2
    B=np.einsum('ij,ik,ni->njk',X,X,meat)
    se=np.sqrt((inv@B@inv)[:,1,1])
    reject=np.mean(abs(beta[:,1]/se)>1.95996398454)
    print('n',total,'RR',rr,'rejections',round(reject,5),'MCSE',round(np.sqrt(reject*(1-reject)/len(n)),5))
