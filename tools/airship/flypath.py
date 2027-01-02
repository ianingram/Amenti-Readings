import math
def sm(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def yaw(t): return -4+76*sm((t-2.6)/7.2)
def size(t): return 335*(1-.50*sm((t-2.4)/9.5))          # her length in the picture, pixels
def path(T,fps=24):
    x,y=64.,121.; P=[]
    for i in range(int(T*fps)+1):
        t=i/fps; P.append((x,y)); k=size(t)/335; x+=36*max(.25,math.cos(math.radians(yaw(t))))*k/fps; y-=(1.6+4.2*sm((t-3)/5))/fps
    return P
