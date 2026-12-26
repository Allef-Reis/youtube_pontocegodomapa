"""Trilha ambiente sintetizada: python trilha.py saida.wav"""
import sys,wave
import numpy as np
from scipy.signal import fftconvolve,butter,sosfilt
sr=48000;N=64*sr;t=np.arange(N)/sr;rng=np.random.default_rng(5);o=np.zeros((N,2))
ch=[[110,164.81,220,261.63,329.63],[87.31,130.81,220,261.63,349.23],[130.81,196,261.63,329.63,392],[98,146.83,246.94,293.66,392]]
for i in range(8):
    a=i*8;env=np.clip((t-a+1.5)/3,0,1)*np.clip((a+9.5-t)/3,0,1);env=env*env*(3-2*env)
    for j,f in enumerate(ch[i%4]):
        for d,pan in((-.25,.3),(.25,.7)):
            w=sum(np.sin(2*np.pi*(f+d)*h*t+rng.random()*6)/h**2.2 for h in(1,2,3));w*=env*(.5 if j else .8)
            o[:,0]+=w*(1-pan);o[:,1]+=w*pan
o*=.05
def pluck(a,f,g):
    n=int(2.5*sr);u=np.arange(n)/sr;w=(np.sin(2*np.pi*f*u)+.3*np.sin(4*np.pi*f*u))*np.exp(-u*2.6)*np.minimum(1,u/.008)*g
    i=int(a*sr);m=min(n,N-i);o[i:i+m]+=w[:m,None]*.5
for a,f in[(1.6,440),(9,523.25),(9.3,659.25),(17,440),(19.8,329.63),(26,392),(28,587.33),(35,440),(35.3,523.25),(44.4,440),(44.7,659.25),(51.6,523.25),(51.9,783.99),(59.4,440),(59.7,659.25)]: pluck(a,f,.13)
L=int(2.8*sr);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/sr*2.2)[:,None];ir=sosfilt(butter(2,3500,fs=sr,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0))
o=o*.75+.4*np.stack([fftconvolve(o[:,c],ir[:,c])[:N] for c in(0,1)],1)
o*=(np.clip(t/1.5,0,1)*np.clip((64-t)/2.5,0,1))[:,None];o*=.35/np.abs(o).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('<i2').tobytes())
