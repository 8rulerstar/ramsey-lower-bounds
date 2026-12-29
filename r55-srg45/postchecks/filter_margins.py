"""Distance of every eigenvalue used in the floating-point filters from its threshold.

Usage (from r55-srg45/): python postchecks/filter_margins.py path/to/r44_11.g6.gz
The (3,5,10) list is read from data/mckay/. Needs numpy. Written separately from pipeline/01 and pipeline/02.
Only graphs that passed the earlier filters enter the next one, so the margins are those of the filters as applied.
"""
import gzip,os,sys
import numpy as np
s=(-1-45**.5)/2; r=(-1+45**.5)/2; HERE=os.path.dirname(os.path.abspath(__file__))
def dec(lines,n):
    a=np.frombuffer(b''.join(l.strip()[1:] for l in lines),dtype=np.uint8).reshape(len(lines),-1)-63
    b=((a[:,:,None]>>np.arange(5,-1,-1))&1).reshape(len(lines),-1); A=np.zeros((len(lines),n,n)); k=0
    for j in range(1,n):
        for i in range(j): A[:,i,j]=A[:,j,i]=b[:,k]; k+=1
    return A
marg={}
def two(name,Q,sym,keep):   # distance of the smallest and second largest eigenvalue from s and r; pass or fail
    ev=np.linalg.eigvalsh(Q) if sym else np.sort(np.linalg.eigvals(Q).real,axis=1)
    d=np.minimum(abs(ev[:,0]-s),abs(ev[:,-2]-r)); marg[name]=min(marg.get(name,9),d[keep].min()); return (ev[:,0]>=s-1e-9)&(ev[:,-2]<=r+1e-9)
def psd(name,AS,keep):
    m=AS.shape[1]; e=np.linalg.eigvalsh(11*np.eye(m)+10-AS-AS@AS)[:,0]; marg[name]=min(marg.get(name,9),abs(e[keep]).min()); return e>=-1e-9
def quot(A,n,other):  # symmetrised quotient matrix for {w}, n singletons, and one part with `other` vertices
    N=len(A); d=A.sum(2); Q=np.zeros((N,n+2,n+2)); Q[:,1:n+1,1:n+1]=A
    return Q,d
K=dec(open(os.path.join(HERE,'..','data','mckay','r35_10.g6'),'rb').read().split(),10)
Q,d=quot(K,10,11); Q[:,0,1:11]=Q[:,1:11,0]=1; c=9-d; Q[:,1:11,11]=Q[:,11,1:11]=c/11**.5; Q[:,11,11]=10-c.sum(1)/11
ok=two('K, 12 parts',Q,True,np.ones(len(K),bool)); print('K: read',len(K),'pass',ok.sum())
L=gzip.open(sys.argv[1]).read().split(); tot=0
for i in range(0,len(L),40000):
    B=dec(L[i:i+40000],11); e=B.sum((1,2))/2; B=B[(e>=25)&(e<=30)]; al=np.ones(len(B),bool); d=B.sum(2)
    al&=two('B',B,True,al); al&=psd('B PSD',B,al)
    W=np.zeros((len(B),12,12)); W[:,1:,1:]=B; al&=two('wB',W,True,al); al&=psd('wB PSD',W,al)
    Q,_=quot(B,11,10); c=10-d; Q[:,1:12,12]=Q[:,12,1:12]=c/10**.5; Q[:,0,12]=Q[:,12,0]=10**.5; Q[:,12,12]=9-c.sum(1)/10
    al&=two('B, 13 parts',Q,True,al); tot+=al.sum()
print('B: read',len(L),'pass',tot)
for k,v in marg.items(): print(f'margin {k}: {v:.3e}')
print(f'smallest margin {min(marg.values()):.3e}')
