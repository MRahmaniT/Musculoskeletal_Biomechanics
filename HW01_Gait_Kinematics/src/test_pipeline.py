"""Numerical smoke tests; these do not validate the experimental C3D model."""
import numpy as np
from scipy.spatial.transform import Rotation
from biomech import xy,cardan,deriv,lowpass

def main():
    R=xy(np.array([2.,0,0]),np.array([.1,3.,0])); np.testing.assert_allclose(R,np.eye(3),atol=1e-12)
    q=np.array([[20.,10.,-5.],[30.,-5.,15.]])
    np.testing.assert_allclose(cardan(Rotation.from_euler('XYZ',q,degrees=True).as_matrix()),q,atol=1e-10)
    fs=120; t=np.arange(1200)/fs
    np.testing.assert_allclose(deriv(t*t,fs),2*t,atol=1e-9)
    q=np.sin(2*np.pi*5*t); filtered=lowpass(q,fs,5)
    ratio=np.linalg.norm(filtered[240:-240])/np.linalg.norm(q[240:-240]); np.testing.assert_allclose(ratio,2**-.5,atol=1e-5)
    print('PASS: frame, Cardan XYZ, numerical derivative, effective cutoff.')
if __name__=='__main__': main()
