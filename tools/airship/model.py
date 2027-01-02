# The Amenti Studios airship in Blender, true size in metres, from Moon Racer's own numbers
# (grounds.html buildAirship, quarters.html HULL / DRAD, skydeck.html, plans/airship-drum-side-view). Bow = +X, up = +Z.
# usage: python3 airship.py OUTDIR view[,view…] [samples] [width]
import bpy, bmesh, math, sys, os
from mathutils import Vector
OUT=sys.argv[1]; VIEWS=sys.argv[2].split(','); SAMP=int(sys.argv[3]) if len(sys.argv)>3 else 48; RW=int(sys.argv[4]) if len(sys.argv)>4 else 1600
C=dict(length=1.0, sq=.75, name='AMENTI STUDIOS', name_h=17, name_x=95, drum_x=115, drum_long=1.5, fin=1.0, skin=(.022,.027,.034), stripe=True)   # the dials
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; col=S.collection
def mat(n,c,metal=0.,rough=.5,emit=None,es=0,alpha=1):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    return m
SKIN=mat('carbon skin',C['skin'],.35,.38); RIB=mat('ribs',(.045,.052,.062),.6,.4); DARK=mat('fin',(.035,.041,.052),.5,.42); GOLD=mat('gold',(.86,.52,.13),1,.28)
NAME=mat('name',(.9,.58,.18),.6,.35,(1,.55,.14),.35); DRUM=mat('drum',(.06,.07,.085),.6,.36); WARM=mat('windows',(1,.7,.35),0,.4,(1,.42,.07),2.2); CYAN=mat('vortex',(.2,.8,1),0,.3,(.06,.55,1),2.6)
GLASS=mat('vault',(.92,.96,1),0,.02); GB=GLASS.node_tree.nodes['Principled BSDF']; GB.inputs['Transmission Weight'].default_value=1; GB.inputs['IOR'].default_value=1.06; GB.inputs['Specular IOR Level'].default_value=.9
WOOD=mat('floor',(.30,.12,.035),0,.35,(1,.38,.07),.35); LAMP=mat('lamps',(1,.6,.2),0,.4,(1,.45,.1),14); LINEN=mat('linen',(.8,.72,.6),0,.7); DOOR=mat('landing doors',(1,.55,.2),0,.5,(1,.42,.08),.9)
RED=mat('port',(1,.05,.03),0,.4,(1,.04,.02),30); GREEN=mat('starboard',(.05,1,.2),0,.4,(.04,1,.15),30)
def obj(n,verts,faces,m,smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata(verts,[],faces); me.update(); o=bpy.data.objects.new(n,me); col.objects.link(o); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o
PROF=[(-340,0),(-326,9),(-305,21),(-270,35),(-225,48),(-170,57),(-100,62),(-20,62.5),(40,61),(70,58),(92,46),(106,27),(112,0)]
def R(x):                                                              # hull half-width at blender x (bow +340), smooth through the game's points
    z=-x
    if z<=-327.8 or z>=112: return 0.
    if z<-305: return 21*math.sqrt((z+327.8)/22.8)                       # a round nose, tangent to the hull at 305 (Ian, 1 Jan 2027)
    for i in range(len(PROF)-1):
        (a,ra),(b,rb)=PROF[i],PROF[i+1]
        if a<=z<=b:
            p0=PROF[max(0,i-1)]; p3=PROF[min(len(PROF)-1,i+2)]; t=(z-a)/(b-a); ma=(rb-p0[1])/(b-p0[0])*(b-a); mb=(p3[1]-ra)/(p3[0]-a)*(b-a)
            return max(0,(2*t**3-3*t*t+1)*ra+(t**3-2*t*t+t)*ma+(-2*t**3+3*t*t)*rb+(t**3-t*t)*mb)
SQ=C['sq']
def lathe(n,xs,rf,m,seg=128,cap=False):
    v=[(x,rf(x)*math.cos(2*math.pi*k/seg),rf(x)*SQ*math.sin(2*math.pi*k/seg)) for x in xs for k in range(seg)]; N=len(xs)
    return obj(n,v,[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(N-1) for k in range(seg)],m)
xs=[-112+439.8*(1-math.cos(math.pi*i/240))/2 for i in range(241)]; lathe('envelope',xs,lambda x:max(.02,R(x)),SKIN)
for x in range(-60,320,24):                                            # ring frames
    lathe('rib',[x-.5,x,x+.5],lambda q,x=x:R(x)+(.55 if q==x else .02),RIB,96)
def surf(x,z,off=.6): r=R(x); return math.sqrt(max(0,r*r-(z/SQ)**2))+off
LZ=lambda x:-9*min(1,max(0,(326-x)/80))
for s in (1,-1):                                                       # the gold line, nose to tail, under her name and through the cores
    pts=[-36+360.5*i/240 for i in range(241)]; v=[(x,s*surf(x,LZ(x)+d,.5),LZ(x)+d) for x in pts for d in (-.9,.9)]; obj('line',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(240)],GOLD)
pts=[-20+330*i/120 for i in range(121)]; obj('spine',[(x,y,R(x)*SQ+.5) for x in pts for y in (-.9,.9)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(120)],GOLD)
def fin(a):                                                            # swept back, thin at the edges, trimmed in gold
    c,s=math.cos(a),math.sin(a); f=1 if abs(s)<.5 else SQ; lead=[]; trail=[]; n=14
    for i in range(n+1):
        t=i/n; r=(1-t)*44*f+t*(44*f+46); lead.append((-22-92*t**1.35,r)); trail.append((-100-34*t**1.5,(1-t)*24*f+t*(44*f+46)))
    P=lambda x,r,h:(x,c*r-s*h,s*r+c*h); m=8; v=[]; q=[]
    for i in range(n+1):
        (x0,r0),(x1,r1)=lead[i],trail[i]; th=2.6*(1-.65*i/n)
        for sd in (1,-1):
            for k in range(m+1): u=k/m; v.append(P(x0+(x1-x0)*u,r0+(r1-r0)*u,sd*th*math.sin(math.pi*u**.7)))
    w=m+1
    for i in range(n):
        for d in (0,1):
            for k in range(m): A=(2*i+d)*w+k; B=(2*i+2+d)*w+k; q.append((A,A+1,B+1,B) if d else (A,B,B+1,A+1))
    obj('fin',v,q,DARK)
    e=[P(x,r,0) for x,r in lead]+[P(x,r,0) for x,r in trail[::-1]]
    cu=bpy.data.curves.new('fin edge','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.75; sp=cu.splines.new('POLY'); sp.points.add(len(e)-1); [setattr(sp.points[k],'co',(*p,1)) for k,p in enumerate(e)]; cu.materials.append(GOLD); col.objects.link(bpy.data.objects.new('fin edge',cu))
for i in range(4): fin(i*math.pi/2)
DX=C['drum_x']; TOP=-62.5*SQ+3; BOT=TOP-38; DL=C['drum_long']
RD=lambda h:30+12*(h/38)+16*(h/38)**3
def oval(h,off=0,seg=160): r=RD(h)+off; return [(DX+r*DL*math.cos(2*math.pi*k/seg),r*math.sin(2*math.pi*k/seg),BOT+h) for k in range(seg)]
hs=[i*2 for i in range(20)]; v=[p for h in hs for p in oval(h)]; q=160
obj('drum',v,[(i*q+k,i*q+(k+1)%q,(i+1)*q+(k+1)%q,(i+1)*q+k) for i in range(len(hs)-1) for k in range(q)]+[tuple(range(q))[::-1]],DRUM)
v=[]; M=14                                                             # the collar: her belly flows down into the drum's rim
for j in range(M+1):
    t=j/M
    for (x,y,z) in oval(38):
        dx,dy=x-DX,y; ex,ey=DX+dx*.93,dy*.86; rr=R(ex); hz=-SQ*math.sqrt(max(0,rr*rr-ey*ey)); hz=min(hz,-4); cz=z+.12*(hz-z); cxx,cy=DX+dx*.95,dy*.90
        v.append(tuple((1-t)**2*p+2*t*(1-t)*k+t*t*e for p,k,e in ((x,cxx,ex),(y,cy,ey),(z,cz,hz+.6)))) 
obj('collar',v,[(j*q+k,j*q+(k+1)%q,(j+1)*q+(k+1)%q,(j+1)*q+k) for j in range(M) for k in range(q)],SKIN)
def torus(n,loc,R_,r_,m,sx=1,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=R_,minor_radius=r_,major_segments=96,minor_segments=12); o=bpy.context.object; o.name=n; o.scale.x=sx; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o
for h in (.6,15,24,33,38): torus('deck line',(DX,0,BOT+h),RD(h)+.15,.35,GOLD,DL)
def window(h0,hh,w,ang,m,pointed=True):                                # a pointed church window lying on the drum's leaning wall
    r=(RD(h0)+RD(h0+hh))/2; dw=w/(r*math.hypot(DL*math.sin(ang),math.cos(ang))); out=[(-1,0),(1,0),(1,.62),(0,1),(-1,.62)] if pointed else [(-1,0),(1,0),(1,1),(-1,1)]
    v=[]; 
    for a,b in out: h=h0+hh*b; rr=RD(h)+.25; an=ang+a*dw/2; v.append((DX+rr*DL*math.cos(an),rr*math.sin(an),BOT+h))
    obj('window',v,[tuple(range(len(v)))],m,False)
def ring_angles(n,h):                                                  # even spacing along the oval
    T=[2*math.pi*i/2000 for i in range(2001)]; L=[0]
    for a,b in zip(T,T[1:]): L.append(L[-1]+math.hypot(DL*(math.cos(b)-math.cos(a)),math.sin(b)-math.sin(a)))
    import bisect; return [T[bisect.bisect(L,L[-1]*(i+.5)/n)-1] for i in range(n)]
for h0,n in ((16.6,44),(25.6,50)):
    for a in ring_angles(n,h0): window(h0,5.6,2.3,a,WARM)
for i in range(-9,10): window(34.0,2.9,3.4,i*.07,WARM,False)           # the cockpit's windows, forward on deck 4
for i in range(-3,4): window(2.5,9,6.2,math.pi+i*.16,DOOR,False)       # the landing doors, aft
torus('bay ring',(DX,0,BOT-1.2),12.6,.9,CYAN)
for s in (1,-1):                                                       # four vortex cores, each in a two-ring gimbal on two pylons
    for x in (262,-40):
        y=s*(R(x)+14); z=-8; torus('gimbal',(x,y,z),12,1.3,GOLD,1,(0,math.pi/2,0)); torus('gimbal2',(x,y,z),9.8,.9,DARK,1,(0,math.pi/2,0)); torus('core',(x,y,z),7.6,.9,CYAN,1,(0,math.pi/2,0)); torus('core2',(x-1.5,y,z),4.4,.5,CYAN,1,(0,math.pi/2,0))
        for dz in (-5,5):
            bpy.ops.mesh.primitive_cube_add(size=1,location=(x,s*(R(x)+1),z+dz)); o=bpy.context.object; o.scale=(7,9,1.6); o.data.materials.append(DARK)
VX=128; VL,VW,VH=84,19,10.5; n=20; NB=14; v=[]                        # the sky deck: clear glass, lamplit within, 84 m on her spine
rs=[(VX-VL/2+VL*i/NB) for i in range(NB+1)]; es=[.45,.86]+[1]*(NB-3)+[.86,.45]
for x,e in zip(rs,es):
    for k in range(n+1): a=math.pi*k/n; v.append((x,VW/2*math.cos(a)*(.5+.5*e),R(x)*SQ-1.5+VH*math.sin(a)*e))
W_=n+1; obj('sky deck',v,[(i*W_+k,i*W_+k+1,(i+1)*W_+k+1,(i+1)*W_+k) for i in range(NB) for k in range(n)]+[tuple(range(W_)),tuple(NB*W_+k for k in range(n,-1,-1))],GLASS,True)
def tube(P,m,d=.3):
    cu=bpy.data.curves.new('tube','CURVE'); cu.dimensions='3D'; cu.bevel_depth=d; sp=cu.splines.new('POLY'); sp.points.add(len(P)-1); [setattr(sp.points[k],'co',(*p,1)) for k,p in enumerate(P)]; cu.materials.append(m); col.objects.link(bpy.data.objects.new('tube',cu))
for i in range(NB+1): tube([v[i*W_+k] for k in range(W_)],GOLD,.28)
for k in (0,5,10,15,20): tube([v[i*W_+k] for i in range(NB+1)],GOLD,.22)
fl=[(x,y,R(x)*SQ+.25) for x in rs[1:-1] for y in (-7.5,7.5)]; obj('floor',fl,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(NB-2)],WOOD,False)
for i,x in enumerate(rs[1:-1]):                                        # lamps over two rows of tables
    for y in (-4.6,4.6):
        z=R(x)*SQ; bpy.ops.mesh.primitive_uv_sphere_add(location=(x,y,z+4.2),radius=.75,segments=16,ring_count=8); bpy.context.object.data.materials.append(LAMP)
        bpy.ops.mesh.primitive_cylinder_add(location=(x,y,z+1.1),radius=1.5,depth=.3); bpy.context.object.data.materials.append(LINEN)
F=next(f for f in ('/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf') if os.path.exists(f))
for s in (1,-1):                                                       # her name on both flanks, following the hull
    cu=bpy.data.curves.new('name','FONT'); cu.body=C['name']; cu.font=bpy.data.fonts.load(F,check_existing=True); cu.size=C['name_h']*1.45; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.space_character=1.12
    o=bpy.data.objects.new('name',cu); col.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    bm=bmesh.new(); bm.from_mesh(me)
    for _ in range(4):
        L=[e for e in bm.edges if e.calc_length()>2.5]
        if not L: break
        bmesh.ops.subdivide_edges(bm,edges=L,cuts=1); bmesh.ops.triangulate(bm,faces=bm.faces)
    zc=9
    for w in bm.verts: x=C['name_x']-s*w.co.x; z=zc+w.co.y; w.co=(x,s*surf(x,z,.7),z)
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(NAME); col.objects.link(bpy.data.objects.new('name',me))
def ball(loc,r,m): bpy.ops.mesh.primitive_uv_sphere_add(location=loc,radius=r); bpy.context.object.data.materials.append(m)
ball((-122,90.5,0),1.1,GREEN); ball((-122,-90.5,0),1.1,RED)
# ---- light and sky
w=bpy.data.worlds.new('dusk'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); mp=nt.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-.5; mp.inputs[2].default_value=.7; nt.links.new(sx.outputs['Z'],mp.inputs[0]); nt.links.new(mp.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0])
e=cr.color_ramp.elements; e[0].position=0; e[0].color=(.035,.045,.07,1); e[1].position=1; e[1].color=(.03,.06,.14,1)
for p,c in ((.36,(.16,.15,.19,1)),(.44,(.62,.36,.22,1)),(.56,(.30,.30,.38,1))): x=e.new(p); x.color=c
bg.inputs[1].default_value=.62
def sun(rot,en,c): l=bpy.data.lights.new('sun','SUN'); l.energy=en; l.color=c; l.angle=.03; o=bpy.data.objects.new('sun',l); o.rotation_euler=rot; col.objects.link(o)
sun((math.radians(58),0,math.radians(25)),3.2,(1,.82,.62)); sun((math.radians(50),0,math.radians(205)),2.4,(.6,.75,1))
S.render.engine='CYCLES'; S.cycles.samples=SAMP; S.cycles.use_denoising=True; S.cycles.max_bounces=6; S.cycles.transmission_bounces=6; S.render.resolution_x=RW; S.render.resolution_y=RW*9//16; S.view_settings.view_transform='AgX'; S.view_settings.exposure=.3; S.view_settings.look='AgX - Punchy'
cam=bpy.data.cameras.new('cam'); cam.clip_end=5000; co=bpy.data.objects.new('cam',cam); col.objects.link(co); S.camera=co
V={'side':((114,-900,-6),(114,0,-10),62),'bow':((560,-330,-95),(150,0,-18),40),'stern':((-420,-430,110),(85,0,-5),44),'drum':((265,-230,-150),(112,0,-45),45),'top':((330,-300,250),(130,0,10),38),'vault':((215,-95,105),(122,0,50),42)}
if not os.path.exists(OUT+'/amenti-airship.blend') or 'save' in VIEWS: bpy.ops.wm.save_as_mainfile(filepath=OUT+'/amenti-airship.blend')
for n in VIEWS:
    if n not in V: continue
    p,t,f=V[n]; co.location=p; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.lens=f; S.render.filepath=f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
