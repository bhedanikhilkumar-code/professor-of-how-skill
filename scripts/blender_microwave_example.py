# CPU still-test example scene (Blender 3.4.1 measured 53-64s/frame, grainy — see GPU_SETUP.md).
# For photoreal GPU renders, apply scripts/blender_gpu_preset.py and follow GPU_SETUP.md; do not treat this script's CPU settings as final.
import bpy, math, time, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
world=bpy.data.worlds.new('World'); bpy.context.scene.world=world
world.use_nodes=True
bg=world.node_tree.nodes['Background']
bg.inputs[0].default_value=(0.01,0.008,0.02,1)
# backdrop gradient plane
bpy.ops.mesh.primitive_plane_add(size=30, location=(0,0,-0.3))
p=bpy.context.active_object
m=bpy.data.materials.new("Back"); m.use_nodes=True
b=m.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(0.03,0.01,0.05,1)
b.inputs['Roughness'].default_value=1.0
p.data.materials.append(m)
def area(name,loc,energy,size,color):
    ld=bpy.data.lights.new(name,'AREA'); ld.energy=energy; ld.size=size; ld.color=color
    o=bpy.data.objects.new(name,ld); bpy.context.collection.objects.link(o)
    o.location=loc
    # point at center
    d=mathutils.Vector((0,0,0.9))-o.location
    o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    return o
area("key",(4,-5,7),1500,6,(1,0.9,0.8))
area("fill",(-5,-2,4),600,7,(0.9,0.95,1))
area("warm",(0,-3,5),900,5,(1,0.6,0.25))
def mat(name,base,metal,rough,emis=None,stren=0):
    mm=bpy.data.materials.new(name); mm.use_nodes=True
    bs=mm.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=base
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    if emis:
        bs.inputs['Emission'].default_value=emis
        bs.inputs['Emission Strength'].default_value=stren
    return mm
steel=mat("Steel",(0.75,0.76,0.78,1),1.0,0.30)
dark=mat("Dark",(0.12,0.12,0.15,1),0.85,0.35)
plastic=mat("Plastic",(0.92,0.93,0.95,1),0,0.2)
# cavity open front: only 4 walls + top so camera sees inside
def plane_add(loc,rot,scale,mm):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot)
    o=bpy.context.active_object; o.scale=scale; o.data.materials.append(mm)
    return o
plane_add((0,0,0),(0,0,0),(3.4,2.3,1),steel)
plane_add((0,0,1.9),(3.14159,0,0),(3.4,2.3,1),steel)
plane_add((-1.7,0,0.95),(1.5708,0,1.5708),(1.9,1,1),steel)
plane_add((1.7,0,0.95),(1.5708,0,1.5708),(1.9,1,1),steel)
plane_add((0,1.2,0.95),(1.5708,0,0),(3.4,1.9,1),steel)
# turntable
bpy.ops.mesh.primitive_cylinder_add(radius=1.15,depth=0.06,location=(0,0,0.12))
gmat=mat("Glass",(0.85,0.92,1,1),0,0.08)
gmat.node_tree.nodes['Principled BSDF'].inputs['Transmission'].default_value=0.85
bpy.context.active_object.data.materials.append(gmat)
# mug
bpy.ops.mesh.primitive_cylinder_add(radius=0.55,depth=0.85,location=(0,0,0.62))
bpy.context.active_object.data.materials.append(plastic)
# magnetron
bpy.ops.mesh.primitive_cylinder_add(radius=0.45,depth=0.8,location=(2.2,0.3,1.5),rotation=(1.5708,0,0))
bpy.context.active_object.data.materials.append(dark)
# molecules OUTSIDE mug (exploded callout style)
omat=mat("Oxy",(0.9,0.15,0.15,1),0,0.3)
hmat=mat("H",(0.95,0.95,0.95,1),0,0.3)
positions=[(0.85,-0.2,0.9),(-0.85,-0.2,0.9),(0.4,0.7,0.8)]
for (x,y,z) in positions:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14,location=(x,y,z))
    bpy.context.active_object.data.materials.append(omat)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08,location=(x+0.15,y+0.04,z+0.04))
    bpy.context.active_object.data.materials.append(hmat)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08,location=(x-0.15,y+0.04,z+0.04))
    bpy.context.active_object.data.materials.append(hmat)
# wave tubes
wave=mat("Wave",(1,0.8,0.1,1),0,0.4,emis=(1,0.7,0.1,1),stren=4)
for i in range(5):
    bpy.ops.curve.primitive_bezier_curve_add()
    c=bpy.context.active_object
    c.data.bevel_depth=0.02
    c.data.materials.append(wave)
    c.data.splines[0].bezier_points[0].co=(1.9,0.1+i*0.15,1.0)
    c.data.splines[0].bezier_points[1].co=(0.3,0,0.85)
# camera
camd=bpy.data.cameras.new("Cam"); camd.lens=42
cam=bpy.data.objects.new("CamObj",camd); bpy.context.collection.objects.link(cam)
cam.location=(-4.2,-6.2,3.0)
d=mathutils.Vector((0,0,0.9))-cam.location
cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=48; scene.cycles.device='CPU'
try: scene.cycles.use_denoising=False
except: pass
scene.render.resolution_x=720; scene.render.resolution_y=1280
scene.render.image_settings.file_format='JPEG'
scene.render.filepath='/dev/shm/blender_test/out2_'
t0=time.time(); bpy.ops.render.render(write_still=True)
print(f"RENDER2 {time.time()-t0:.1f}s")
