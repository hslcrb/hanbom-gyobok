"""Wind-driven hanging locks and wisps, anchored to the fitted head."""
from math import pi
import numpy as np
import garments
import yarn

FPS = 24
LENGTH = yarn.PERIOD*FPS
tracks = {'yarn':garments.samples(FPS),'hair':garments.samples(FPS)}


def strand(center, long):
    """Transverse force balance of a hanging, tapered bundle.

    The fitted centreline supplies the gravitational preload. Tension grows
    towards the root as the weight of the remaining hair increases.
    """
    length=np.r_[0,np.linalg.norm(np.diff(center,axis=0),axis=-1).cumsum()]
    h=length/length[-1]
    ds=max(.0002,length[-1]/(len(h)-1))
    diff=np.diff(np.eye(len(h)),axis=0)/ds
    tension=.075+9.81*(length[-1]-length[1:])
    curvature=np.diff(diff,axis=0)/ds
    stiffness=diff.T@(tension[:,None]*diff)+.00038*(curvature.T@curvature)
    # Lock the scalp portion and gradually release at the nape or fringe.
    free=np.clip((1.50-center[:,2])/.14,0,1) if long else np.clip((h-.30)/.60,0,1)**2
    stiffness+=np.diag(7+(1-free)*610)
    damp=3.9+9*(1-free)
    x,y,z=center.T
    tangent=np.gradient(center,axis=0)
    tangent/=np.maximum(np.linalg.norm(tangent,axis=1,keepdims=True),1.e-9)
    direction=np.column_stack((np.ones_like(x),.11+.11*np.cos(45*x),.06*np.sin(31*x)))
    direction-=tangent*(direction*tangent).sum(axis=1,keepdims=True)
    result=[]
    for f,amp,phase in yarn.GUST:
        omega=2*pi*f/yarn.PERIOD
        a=stiffness+np.diag(1j*omega*damp-omega**2)
        angle=(3.6*x+4.1*y-2.4*z)*(.42+.21*f)+phase+f*.79
        gust=amp*np.exp(1j*angle)*free
        magnitude=1.8 if long else .95
        disp=np.linalg.solve(a[1:,1:],direction[1:]*gust[1:,None])*magnitude
        d=np.vstack((np.zeros(3),disp))
        result.extend([d.real,-d.imag])
    disp=np.stack(result)
    cap=(.054 if long and y[-1]>0 else .021 if long else .0045)
    bound=np.linalg.norm(np.hypot(disp[::2],disp[1::2]).sum(axis=0),axis=1).max()
    return disp*min(1,cap/max(1e-10,bound))


def hair(ob,sections):
    n=len(ob.data.vertices)
    xyz=np.empty((n,3),dtype='f')
    ob.data.vertices.foreach_get('co',xyz.ravel())
    fields=np.zeros((6,n,3),dtype='f')
    long=ob.name.startswith('Flow')
    for i,(base,rows,cols,wrapped) in enumerate(sections):
        idx=np.arange(base,base+rows*cols).reshape((rows,cols))
        if i==0:
            # Scalp fixed. The back curtain has one hanging path per column.
            if long:
                for chain in idx.T:
                    fields[:,chain]=strand(xyz[chain],True)
            continue
        centers=xyz[idx].mean(axis=1)
        response=strand(centers,long)
        fields[:,idx]=response[:,:,None,:]
    assert np.isfinite(fields).all()
    ob['hairChains']=len(sections)-1+(sections[0][2] if long else 0)
    garments.animate(ob,'hair',xyz,fields,tracks['hair'])
