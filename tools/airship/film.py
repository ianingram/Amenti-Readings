# Film the airship for a flyby: loads amenti-airship.blend, lights her for a moonlit night with torches below, and renders
# transparent frames of her turning. usage: film.py OUTDIR frame[,frame…]|a:b:step samples      (24 frames a second)
import bpy, sys, math, os
OUT,FR,SAMP=sys.argv[1],sys.argv[2],int(sys.argv[3]); os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/home/claude/airship/amenti-airship.blend'); S=bpy.context.scene
from flypath import yaw
frames=list(range(*map(int,FR.split(':')))) if ':' in FR else [int(x) for x in FR.split(',')]
for o in list(S.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
piv=bpy.data.objects.new('pivot',None); piv.location=(105,0,0); S.collection.objects.link(piv); bpy.context.view_layer.update()
for o in S.objects:
    if o is not piv and o.parent is None: o.parent=piv; o.matrix_parent_inverse=piv.matrix_world.inverted()
w=bpy.data.worlds.new('night'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.10,.15,.17,1); b.inputs[1].default_value=.85
def sun(d,en,c,a=.1):
    from mathutils import Vector
    l=bpy.data.lights.new('s','SUN'); l.energy=en; l.color=c; l.angle=a; o=bpy.data.objects.new('s',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
sun((.75,-.55,-.55),5.0,(.85,.95,.82)); sun((.2,.5,-.9),1.7,(.6,.75,.85)); sun((-.35,.35,.9),1.5,(1,.42,.13),.6)       # the moon behind her, the open sky, the torches below
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=560; cam.clip_end=6000; c=bpy.data.objects.new('c',cam); S.collection.objects.link(c); e=math.radians(8); c.location=(105,-1500*math.cos(e),-15-1500*math.sin(e)); c.rotation_euler=(math.pi/2+e,0,0); S.camera=c
S.render.film_transparent=True; S.render.image_settings.color_mode='RGBA'; S.render.resolution_x=640; S.render.resolution_y=360; S.render.use_persistent_data=True; S.cycles.samples=SAMP; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.view_settings.exposure=.1
for f in frames:
    p=f'{OUT}/{f:04d}.png'
    if os.path.exists(p): continue
    piv.rotation_euler=(0,0,math.radians(yaw(f/24))); S.render.filepath=p; bpy.ops.render.render(write_still=True)
