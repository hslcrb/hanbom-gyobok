"""Independent direct solves on small grids check the fast full-panel solver."""
import unittest
import numpy as np
from yarn import MATERIALS, panel, solve


def chain(n, closed=False, supported=False):
    # Sum spring energies edge by edge, including the half-pitch support.
    edges = np.diff(np.eye(n), axis=0)
    matrix = edges.T @ edges
    if closed:
        joint = np.eye(n)[-1]-np.eye(n)[0]
        matrix += np.outer(joint,joint)
    if supported:
        matrix[-1,-1] += 2.
    return matrix


class CrossingTest(unittest.TestCase):
    def test_chain_equilibrium(self):
        ny,nx = 5,6
        dx,dy = .0012,.001
        n = nx*ny
        for wrap,group in [(True,'TR'),(False,'Knit')]:
            mat = MATERIALS[group]
            k = mat.bed
            omega = 5*np.pi/4
            c = mat.grip*(1+1j*omega*(.016 if group=='Knit' else .009))
            ground = (k - mat.mass*omega**2 + 1j*omega*.81*np.sqrt(mat.mass*k))/2
            lx = np.kron(np.eye(ny), chain(nx,closed=wrap))/dx**2
            ly = np.kron(chain(ny,supported=True),np.eye(nx))/dy**2
            tx,ty = mat.tension
            eye = np.eye(n)
            a = tx*lx+mat.bending*(lx@lx)+(ground+c)*eye
            b = ty*ly+mat.bending*(ly@ly)+(ground+c)*eye
            matrix = np.block([[a,-c*eye],[-c*eye,b]])
            rng = np.random.default_rng(98)
            f = rng.uniform(size=(2,ny,nx))+1j*rng.uniform(size=(2,ny,nx))
            direct = np.linalg.solve(matrix,f.flatten())
            fast = solve(f.astype('F'),mat,(dx,dy),omega,wrap,k)
            np.testing.assert_allclose(fast.flatten(),direct,rtol=.0001,atol=2e-10)

    def test_fitted_sheet(self):
        x,z=np.meshgrid(np.linspace(-.12,.12,20),np.linspace(.56,.98,11))
        grid=np.stack((x,.02*np.sin(83*x),z),axis=-1)
        fields,report=panel(grid,'Wool',False,.5,True)
        self.assertGreater(report['cols']*report['rows'],100000)
        self.assertTrue(np.all(fields[:,-1]==0))
        self.assertGreater(report['slipMicron'],0)
        self.assertGreater(np.max(abs(fields[:,0])),.001)
        self.assertLess(np.max(abs(fields)),.02)
        self.assertEqual(np.shape(report['probe']['um']),(3,2,2,12,12))


if __name__=='__main__':
    unittest.main()
