# stills for the contact sheets: the ship lit for each painting. 29 angles, 1.5 degrees apart, for flyby4.py
import bpy, sys, math, os
from mathutils import Vector
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/home/claude/airship/amenti-airship.blend'); S=bpy.context.scene
for o in list(S.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
piv=bpy.data.objects.new('pivot',None); piv.location=(105,0,0); S.collection.objects.link(piv); bpy.context.view_layer.update()
for o in S.objects:
    if o is not piv and o.parent is None: o.parent=piv; o.matrix_parent_inverse=piv.matrix_world.inverted()
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']
L=[]
def sun(d,en,c,a=.1):
    l=bpy.data.lights.new('s','SUN'); l.energy=en; l.color=c; l.angle=a; o=bpy.data.objects.new('s',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); L.append(o)
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=560; cam.clip_end=6000; c=bpy.data.objects.new('c',cam); S.collection.objects.link(c); e=math.radians(8); c.location=(105,-1500*math.cos(e),-15-1500*math.sin(e)); c.rotation_euler=(math.pi/2+e,0,0); S.camera=c
S.render.film_transparent=True; S.render.image_settings.color_mode='RGBA'; S.render.resolution_x=640; S.render.resolution_y=360; S.render.use_persistent_data=True; S.cycles.samples=32; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.view_settings.exposure=.1
RIG={'sea':((.07,.09,.21),1.0,[((.35,-.62,-.62),5.5,(.72,.82,1)),((.5,.6,-.6),1.1,(.55,.65,1)),((0,.3,.95),1.0,(1,.62,.2),.6)]),
 'roof':((.80,.47,.40),.75,[((.75,-.62,.03),7,(1,.50,.25)),((.55,.55,-.5),.9,(1,.66,.55),.6)]),
'dusk':((.10,.13,.17),.9,[((-.5,-.75,.12),3.0,(1,.58,.26),.3),((.2,.5,-.9),1.3,(.55,.70,.95)),((-.1,.5,.8),.9,(1,.60,.28),.6)]),
 'fire':((.07,.10,.11),.9,[((.35,-.5,-.45),2.6,(1,.66,.40),.4),((.1,.5,-.9),1.2,(.6,.8,.85)),((-.2,.4,.9),2.0,(1,.45,.15),.6)])}
for n,(wc,ws,ss) in RIG.items():
    for o in L: bpy.data.objects.remove(o)
    L.clear(); b.inputs[0].default_value=(*wc,1); b.inputs[1].default_value=ws
    for s in ss: sun(*s)
    for q in range(29):
        y=-4+1.5*q
        piv.rotation_euler=(0,0,math.radians(y)); S.render.filepath=f'{OUT}/{n}/{q:02d}.png'; bpy.ops.render.render(write_still=True)
