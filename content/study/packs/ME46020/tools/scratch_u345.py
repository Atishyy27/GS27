import numpy as np
from math import *
np.set_printoptions(precision=6, linewidth=160)

# ---- 25-3b truss
E = 210e9
nodes = {1: (0.75, 0.5), 2: (0, 0.5), 3: (0, 0)}  # m
els = [(2, 1, 1000e-6), (3, 1, 1250e-6)]
K = np.zeros((6, 6))
info = []
for i, j, A in els:
    xi, yi = nodes[i]; xj, yj = nodes[j]
    L = hypot(xj-xi, yj-yi); l = (xj-xi)/L; m = (yj-yi)/L
    k = A*E/L*np.array([[l*l, l*m, -l*l, -l*m], [l*m, m*m, -l*m, -m*m], [-l*l, -l*m, l*l, l*m], [-l*m, -m*m, l*m, m*m]])
    d = [2*(i-1), 2*(i-1)+1, 2*(j-1), 2*(j-1)+1]
    for a in range(4):
        for b in range(4):
            K[d[a], d[b]] += k[a, b]
    info.append((i, j, A, L, l, m, d))
    print('el', i, j, 'L', L, 'l', l, 'm', m, 'AE/L', A*E/L)
F = np.zeros(6); F[1] = -1000
free = [0, 1]
Kf = K[np.ix_(free, free)]
print('Kff', Kf)
u = np.linalg.solve(Kf, F[free]); print('u1,v1 (m)', u, 'mm', u*1000)
U = np.zeros(6); U[free] = u
for i, j, A, L, l, m, d in info:
    s = E/L*np.array([-l, -m, l, m])@U[d]
    print('stress', i, j, s/1e6, 'MPa  force', s*A)

# ---- beams
def kbeam(EI, L):
    return EI/L**3*np.array([[12, 6*L, -12, 6*L], [6*L, 4*L*L, -6*L, 2*L*L], [-12, -6*L, 12, -6*L], [6*L, 2*L*L, -6*L, 4*L*L]])
def fq(q, L):
    return np.array([q*L/2, q*L*L/12, q*L/2, -q*L*L/12])
# 23-3a L=1 EI=1 q=1
L = 1.0; l = L/2
K = np.zeros((6, 6)); F = np.zeros(6)
for e in range(2):
    d = [2*e, 2*e+1, 2*e+2, 2*e+3]
    k = kbeam(1, l); f = fq(1, l)
    for a in range(4):
        F[d[a]] += f[a]
        for b in range(4): K[d[a], d[b]] += k[a, b]
free = [1, 2, 3, 5]  # th1, v2, th2, th3
u = np.linalg.solve(K[np.ix_(free, free)], F[free]); print('23-3a th1,v2,th2,th3', u, 'exact', 5/384, 1/24)
# 25-3c
EI = 200e9*118.6e-6; q = -25000.0
Ls = [5.0, 2.5]
K = np.zeros((6, 6)); F = np.zeros(6)
for e, Le in enumerate(Ls):
    d = [2*e, 2*e+1, 2*e+2, 2*e+3]
    k = kbeam(EI, Le); f = fq(q, Le)
    print('el', e+1, 'f', f)
    for a in range(4):
        F[d[a]] += f[a]
        for b in range(4): K[d[a], d[b]] += k[a, b]
free = [3, 4, 5]
Kf = K[np.ix_(free, free)]
print('Kf/EI*', Kf/EI)
u = np.linalg.solve(Kf, F[free]); print('th2,v3,th3', u, 'v3 mm', u[1]*1e3)
U = np.zeros(6); U[free] = u; print('react', K@U-F)
# independent check: statics. R at node2 via compat. cantilever span 5 with overhang
# moment-area: do via integration with sympy-free numeric
from fractions import Fraction
# v3 = v2(0)+ th2*2.5 + q*2.5^4/(8EI)... overhang cantilever from node2 w/ end moment M2 and shear
# unknown th2: use continuity. M2 (hogging) = q*2.5^2/2 magnitude; span1 fixed-pinned UDL with applied moment at pin
M2 = -q*2.5**2/2  # sagging negative sign handled: load down q<0 ; hogging moment at node2 = |q|*2.5^2/2
Mh = abs(q)*2.5**2/2
# span1 (fixed at 1, simple at 2) with UDL w=|q| down and hogging moment Mh at 2 (acts to cause hogging i.e. reduces slope)
w = abs(q); Ls1 = 5.0
# slope at 2: theta2 = w L^3/(24EI) (simply supp ends, pos clockwise) - ... use superposition for propped cantilever:
# fixed-pinned: theta at pinned end from UDL = wL^3/(48EI) (clockwise, i.e. downward slope toward +x => negative)
# from moment M applied at pinned end: theta = M L/(4EI)
th2 = -(w*Ls1**3/(48*EI)) + Mh*Ls1/(4*EI)  # hogging moment M at node 2 rotates ... sign by compare below
print('indep th2', th2)
v3 = th2*2.5 - w*2.5**4/(8*EI)
print('indep v3 mm', v3*1e3)

# ---- CST
x = [(1, 1), (3, 1), (2, 3)]; P = (2, 2)
A2 = (x[1][0]-x[0][0])*(x[2][1]-x[0][1]) - (x[2][0]-x[0][0])*(x[1][1]-x[0][1])
def N(P):
    (x1, y1), (x2, y2), (x3, y3) = x
    a = [x2*y3-x3*y2, x3*y1-x1*y3, x1*y2-x2*y1]
    b = [y2-y3, y3-y1, y1-y2]
    c = [x3-x2, x1-x3, x2-x1]
    return [(a[i]+b[i]*P[0]+c[i]*P[1])/A2 for i in range(3)]
Ns = N(P); print('area', A2/2, 'N', Ns)
u = [2, 3, 5]; v = [1, 2, 3]
print('u,v', sum(a*b for a, b in zip(Ns, u)), sum(a*b for a, b in zip(Ns, v)))
# ---- Gauss
f = lambda x: 3*exp(x)+x*x+1/(x+2)
print('exact', 3*(e if False else exp(1)-exp(-1))+2/3+log(3), '1pt', 2*f(0), '2pt', f(-1/sqrt(3))+f(1/sqrt(3)))
# ---- eigen
import scipy.linalg as sl
for n in (2, 3, 4):
    l = 2/n
    Kg = np.zeros((n+1, n+1)); Mg = np.zeros((n+1, n+1))
    for e in range(n):
        Kg[e:e+2, e:e+2] += 1/l*np.array([[1, -1], [-1, 1]])
        Mg[e:e+2, e:e+2] += l/6*np.array([[2, 1], [1, 2]])
    w2 = sl.eigh(Kg[1:-1, 1:-1], Mg[1:-1, 1:-1], eigvals_only=True)
    print(n, 'omega/sqrt(E/rho)', np.sqrt(w2), 'exact', pi/2, pi)
print(sqrt(3), sqrt(2.7), sqrt(2))
