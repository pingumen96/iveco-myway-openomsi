"""Finds where the mirrors are on the real bus. Camera position, direction and focal length are solved from 16 known points of one photo
(GTT 4030, not included); the pixel of each mirror then gives its place in space."""
import numpy as np
from scipy.optimize import least_squares
a=lambda x,y:(x/2+120,y/2+330); b=lambda x,y:(x/3+90,y/3+90)
# 3D (x right, y forward, z up from the ground) -> pixel in the photo
P=[((-1.14,3.50,.51),a(888,343)),((-1.14,-2.65,.51),a(1465,247)),((0,6.0,.50),a(222,358)),((-.63,5.98,.564),a(360,362)),((-.63,5.98,.744),a(360,312)),((.63,5.98,.744),a(104,305)),((.63,5.98,.564),a(104,352)),
 ((-1.275,4.25,1.53),b(1262,800)),((-1.275,2.20,1.53),a(1038,60)),((-1.275,.14,1.53),a(1240,55)),((-1.275,-1.72,1.53),a(1402,52)),((-1.275,4.25,.89),a(790,222)),((-1.275,2.20,.89),a(1042,209)),((-1.275,.14,.89),a(1240,184)),((-1.25,4.71,2.747),b(1125,300)),
 ((-1.275,4.25,1.22),a(787,126))]
X=np.array([p for p,_ in P]); U=np.array([u for _,u in P]); C=np.array([512,384.])
def Rm(r):
    t=np.linalg.norm(r); k=r/max(t,1e-9); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def cam(q): # position, yaw, pitch, roll, f
    c=q[:3]; y,p,r=q[3:6]; f=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),np.sin(p)]); s=np.cross(f,[0,0,1]); s/=np.linalg.norm(s); u=np.cross(s,f); s2=s*np.cos(r)+u*np.sin(r); u2=-s*np.sin(r)+u*np.cos(r); return c,f,s2,u2,q[6]*1000
def pr(q,X):
    c,f,s,u,F=cam(q); d=X-c; z=d@f; return np.stack([C[0]+F*(d@s)/z,C[1]-F*(d@u)/z],1)
best=None
for c0 in ((-6,14,1.6),(-4,16,1.6),(-9,13,1.6),(-3,12,1.6)):
    d=np.array([-.8,3,1.2])-c0; q0=np.array([*c0,np.arctan2(d[0],d[1]),0,0,1.2]); r=least_squares(lambda q:(pr(q,X)-U).ravel(),q0,loss='soft_l1',f_scale=2)
    if best is None or r.cost<best.cost: best=r
q=best.x; print('camera',q.round(3)); e=np.linalg.norm(pr(q,X)-U,axis=1); print('errori px',e.round(1),'medio',e.mean().round(2))
c,f,s,u,F=cam(q)
def ray(px): d=f+s*(px[0]-C[0])/F-u*(px[1]-C[1])/F; return d
def atx(px,x): d=ray(px); t=(x-c[0])/d[0]; return (c+t*d).round(3)
M={'dentro alto':b(868,412),'dentro basso':b(876,606),'fuori alto':b(1003,428),'fuori basso':b(985,618)}
for n,px in M.items(): print(n,[tuple(atx(px,x)) for x in ((-1.24,-1.28,-1.32) if 'dentro' in n else (-1.48,-1.53,-1.58))])
print('finestrino: bordo davanti',atx(b(905,600),-1.27),atx(b(905,780),-1.27),'bordo alto',atx(b(1100,445),-1.262),'dietro',atx(b(1228,770),-1.275)); print('sfogo aria',atx(b(968,320),-1.25),atx(b(1112,415),-1.25)); print('gomma ant',atx(a(862,467),-1.26))
def aty(px,y): d=ray(px); t=(y-c[1])/d[1]; return (c+t*d).round(3)
for n,px in {'braccio dx radice':b(160,440),'braccio dx fuori':b(30,430)}.items(): print(n,[tuple(aty(px,y)) for y in (5.75,5.95,6.15)])
m=lambda x,y:(x/7+60,y/7+200)
print('specchio dx ora:',pr(q,np.array([[1.405,5.97,2.37],[1.15,5.62,2.80]])).round(0))
for n,px in {'centro':m(200,470),'alto':m(250,245),'basso':m(170,690),'braccio fuori':m(250,200),'radice su':m(585,170),'radice giu':m(585,280)}.items(): print(n,'x=1.40',atx(px,1.40),'x=1.47',atx(px,1.47),'| y=5.80',aty(px,5.80))
