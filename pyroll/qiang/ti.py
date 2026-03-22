import numpy as np

def g2w(d, L):
    """4.5g/cm3"""
    w = np.pi * (d/2)**2 * L * 4.5
    print(w)
    return w

def w2d(w, L):
    d = np.sqrt(w/L/4.5/np.pi) * 2
    print(d)
    return d

def w2L(w, d):
    L = w/(np.pi * (d/2)**2 * 4.5)
    print(L)
    return L
