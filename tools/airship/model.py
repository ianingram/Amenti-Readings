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
NAME=mat('name',(.9,.58,.18),.6,.35,(1,.55,.14),.35); DRUM=mat('drum',(.06,.07,.085),.6,.36); WARM=mat('windows',(1,.7,.35),0,.4,(1,.50,.14),1.9); CYAN=mat('vortex',(.2,.8,1),0,.3,(.06,.55,1),2.6)
GLASS=mat('vault',(.25,.4,.5),.1,.12,(1,.55,.2),.5); RED=mat('port',(1,.05,.03),0,.4,(1,.04,.02),30); GREEN=mat('starboard',(.05,1,.2),0,.4,(.04,1,.15),30)
def obj(n,verts,faces,m,smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata(verts,[],faces); me.update(); o=bpy.data.objects.new(n,me); col.objects.link(o); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o
PROF=[(-340,0),(-326,9),(-305,21),(-270,35),(-225,48),(-170,57),(-100,62),(-20,62.5),(40,61),(70,58),(92,46),(106,27),(112,0)]
def R(x):                                                              # hull half-width at blender x (bow +340), smooth through the game's points
    z=-x
    if z<=-340 or z>=112: return 0.
    for i in range(len(PROF)-1):
        (a,ra),(b,rb)=PROF[i],PROF[i+1]
        if a<=z<=b:
            p0=PROF[max(0,i-1)]; p3=PROF[min(len(PROF)-1,i+2)]; t=(z-a)/(b-a); ma=(rb-p0[1])/(b-p0[0])*(b-a); mb=(p3[1]-ra)/(p3[0]-a)*(b-a)
            return max(0,(2*t**3-3*t*t+1)*ra+(t**3-2*t*t+t)*ma+(-2*t**3+3*t*t)*rb+(t**3-t*t)*mb)
SQ=C['sq']
def lathe(n,xs,rf,m,seg=128,cap=False):
    v=[(x,rf(x)*math.cos(2*math.pi*k/seg),rf(x)*SQ*math.sin(2*math.pi*k/seg)) for x in xs for k in range(seg)]; N=len(xs)
    return obj(n,v,[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(N-1) for k in range(seg)],m)
xs=[-112+452*(1-math.cos(math.pi*i/180))/2 for i in range(181)]; lathe('envelope',xs,lambda x:max(.02,R(x)),SKIN)
for x in range(-60,320,24):                                            # ring frames
    lathe('rib',[x-.5,x,x+.5],lambda q,x=x:R(x)+(.55 if q==x else .02),RIB,96)
def surf(x,z,off=.6): r=R(x); return math.sqrt(max(0,r*r-(z/SQ)**2))+off
if C['stripe']:
    for s in (1,-1):                                                   # the gold line down her flank, broken for the name
        for a,b in ((-62,-22),(212,318)):
            pts=[a+(b-a)*i/60 for i in range(61)]; v=[(x,s*surf(x,z),z) for x in pts for z in (-.8,.8)]; obj('line',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(60)],GOLD)
pts=[-20+330*i/120 for i in range(121)]; obj('spine',[(x,y,R(x)*SQ+.5) for x in pts for y in (-.9,.9)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(120)],GOLD)
def fin(a):                                                            # the side plan's own fin: root 64 m, swept leading edge
    k=C['fin']; c,s=math.cos(a),math.sin(a); f=1 if abs(s)<.5 else SQ
    P=[(0,-4),(0+58*k*.0,0)]; root=[(-34,50*f-3),(-104,26*f)]; tip=[(-80,50*f+22*k+14),(-108,50*f+22*k+14)]
    prof=[root[0],tip[0],tip[1],root[1]]; v=[]
    for t in (-1.2,1.2):
        for x,r in prof: v.append((x,c*r-s*t,s*r+c*t))
    o=obj('fin',v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],DARK,False); b=o.modifiers.new('b','BEVEL'); b.width=.9; b.segments=3
    e=[]; 
    for (x0,r0),(x1,r1) in ((prof[1],prof[2]),): 
        for t in (-1.4,1.4): e+=[(x0,c*(r0+.2)-s*t,s*(r0+.2)+c*t),(x1,c*(r1+.2)-s*t,s*(r1+.2)+c*t)]
    obj('fin tip',e,[(0,1,3,2)],GOLD,False)
for i in range(4): fin(i*math.pi/2)
DX=C['drum_x']; TOP=-62.5*SQ+3; BOT=TOP-38; DL=C['drum_long']
RD=lambda h:30+12*(h/38)+16*(h/38)**3
def oval(h,off=0,seg=160): r=RD(h)+off; return [(DX+r*DL*math.cos(2*math.pi*k/seg),r*math.sin(2*math.pi*k/seg),BOT+h) for k in range(seg)]
hs=[i*2 for i in range(20)]; v=[p for h in hs for p in oval(h)]; q=160
obj('drum',v,[(i*q+k,i*q+(k+1)%q,(i+1)*q+(k+1)%q,(i+1)*q+k) for i in range(len(hs)-1) for k in range(q)]+[tuple(range(q))[::-1]],DRUM)
def torus(n,loc,R_,r_,m,sx=1,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=R_,minor_radius=r_,major_segments=96,minor_segments=12); o=bpy.context.object; o.name=n; o.scale.x=sx; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o
for h in (.6,15,24,33): torus('deck line',(DX,0,BOT+h),RD(h)+.15,.35,GOLD,DL)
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
for i in range(-7,8): window(34.2,2.6,3.6,i*.075,WARM,False)           # the cockpit's windows, forward on deck 4
for i in range(-3,4): window(2.5,9,6.2,math.pi+i*.16,WARM,False)       # the landing doors, aft
torus('bay ring',(DX,0,BOT-1.2),12.6,.9,CYAN)
for s in (1,-1):                                                       # four vortex cores, each in a two-ring gimbal on two pylons
    for x in (262,-40):
        y=s*(R(x)+14); z=-8; torus('gimbal',(x,y,z),12,1.3,GOLD,1,(0,math.pi/2,0)); torus('gimbal2',(x,y,z),9.8,.9,DARK,1,(0,math.pi/2,0)); torus('core',(x,y,z),7.6,.9,CYAN,1,(0,math.pi/2,0)); torus('core2',(x-1.5,y,z),4.4,.5,CYAN,1,(0,math.pi/2,0))
        for dz in (-5,5):
            bpy.ops.mesh.primitive_cube_add(size=1,location=(x,s*(R(x)+1),z+dz)); o=bpy.context.object; o.scale=(7,9,1.6); o.data.materials.append(DARK)
VX=150; VL,VW=48,16; n=16; v=[]                                        # the sky deck: a glass vault 48 by 16 m on her spine
for i in range(13):
    x=VX-VL/2+VL*i/12; e=1 if 0<i<12 else .82
    for k in range(n+1): a=math.pi*k/n; v.append((x,VW/2*math.cos(a)*e,R(x)*SQ-1.2+9*math.sin(a)*e))
obj('sky deck',v,[(i*(n+1)+k,i*(n+1)+k+1,(i+1)*(n+1)+k+1,(i+1)*(n+1)+k) for i in range(12) for k in range(n)]+[tuple(range(n+1)),tuple(12*(n+1)+k for k in range(n,-1,-1))],GLASS,False)
for i in range(0,13,2):
    p=[v[i*(n+1)+k] for k in range(n+1)]; cu=bpy.data.curves.new('vault rib','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.3; sp=cu.splines.new('POLY'); sp.points.add(n); [setattr(sp.points[k],'co',(*p[k],1)) for k in range(n+1)]; o=bpy.data.objects.new('vault rib',cu); cu.materials.append(GOLD); col.objects.link(o)
F=next(f for f in ('/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf') if os.path.exists(f))
for s in (1,-1):                                                       # her name on both flanks, following the hull
    cu=bpy.data.curves.new('name','FONT'); cu.body=C['name']; cu.font=bpy.data.fonts.load(F,check_existing=True); cu.size=C['name_h']*1.45; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.space_character=1.12
    o=bpy.data.objects.new('name',cu); col.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    bm=bmesh.new(); bm.from_mesh(me)
    for _ in range(4):
        L=[e for e in bm.edges if e.calc_length()>2.5]
        if not L: break
        bmesh.ops.subdivide_edges(bm,edges=L,cuts=1); bmesh.ops.triangulate(bm,faces=bm.faces)
    zc=6
    for w in bm.verts: x=C['name_x']-s*w.co.x; z=zc+w.co.y; w.co=(x,s*surf(x,z,.7),z)
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(NAME); col.objects.link(bpy.data.objects.new('name',me))
def ball(loc,r,m): bpy.ops.mesh.primitive_uv_sphere_add(location=loc,radius=r); bpy.context.object.data.materials.append(m)
ball((-95,90,0),1,GREEN); ball((-95,-90,0),1,RED)
# ---- light and sky
w=bpy.data.worlds.new('dusk'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); mp=nt.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-.5; mp.inputs[2].default_value=.7; nt.links.new(sx.outputs['Z'],mp.inputs[0]); nt.links.new(mp.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0])
e=cr.color_ramp.elements; e[0].position=0; e[0].color=(.035,.045,.07,1); e[1].position=1; e[1].color=(.03,.06,.14,1)
for p,c in ((.36,(.16,.15,.19,1)),(.44,(.62,.36,.22,1)),(.56,(.30,.30,.38,1))): x=e.new(p); x.color=c
bg.inputs[1].default_value=.55
def sun(rot,en,c): l=bpy.data.lights.new('sun','SUN'); l.energy=en; l.color=c; l.angle=.03; o=bpy.data.objects.new('sun',l); o.rotation_euler=rot; col.objects.link(o)
sun((math.radians(58),0,math.radians(25)),3.2,(1,.82,.62)); sun((math.radians(50),0,math.radians(205)),1.4,(.6,.75,1))
S.render.engine='CYCLES'; S.cycles.samples=SAMP; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.render.resolution_x=RW; S.render.resolution_y=RW*9//16; S.view_settings.view_transform='AgX'; S.view_settings.exposure=.25
cam=bpy.data.cameras.new('cam'); cam.clip_end=5000; co=bpy.data.objects.new('cam',cam); col.objects.link(co); S.camera=co
V={'side':((114,-900,-6),(114,0,-10),62),'bow':((560,-330,-95),(150,0,-18),40),'stern':((-420,-430,110),(85,0,-5),44),'drum':((265,-230,-150),(112,0,-45),45),'top':((330,-300,250),(130,0,10),40)}
if not os.path.exists(OUT+'/amenti-airship.blend') or 'save' in VIEWS: bpy.ops.wm.save_as_mainfile(filepath=OUT+'/amenti-airship.blend')
for n in VIEWS:
    if n not in V: continue
    p,t,f=V[n]; co.location=p; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.lens=f; S.render.filepath=f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
