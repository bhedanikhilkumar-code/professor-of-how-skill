#!/usr/bin/env python3
"""Blender scene builder for the microwave test topic (2.45 GHz heating).

Run INSIDE Blender (headless or GUI), args after ``--``:

    blender -b --factory-startup --python scripts/blender_microwave_scene.py -- \\
        --beat mechanism --engine cycles --samples 128 \\
        --width 1080 --height 1920 --device optix --preset \\
        --out stills/mechanism.png

    # quick CPU script-execution proof (Eevee, low res):
    blender -b --factory-startup --python scripts/blender_microwave_scene.py -- \\
        --beat hook --engine eevee --width 360 --height 640 \\
        --out /dev/shm/poh-proof/hook.png

Beats: hook | mechanism | payoff (the 3-still pre-render gate, GPU_SETUP.md S.7).
The scene: dark cyclorama (#0a0a0f), 3-point area-light rig, Principled BSDF
materials (brushed-metal cavity built with a Boolean cutaway, glass turntable,
glossy plastic mug), magnetron + waveguide + emissive wave lines, H2O molecules
with dipole arrows, leader-line labels with yellow anchor dots, and a
yellow-highlight caption. Use --hide-text to skip the 3D text objects for the
final render (GPU_SETUP.md S.5 recommends typesetting text in post).

Honesty: this builds a scene and renders stills. It does NOT claim a photoreal
or sem-to-sem Professor Of How match -- that only counts after a GPU render
passes the 7-parameter check in examples/poh-match-score-sheet.md and the
user confirms it frame-by-frame.
"""
from __future__ import annotations

import argparse
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Matrix, Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description="Microwave 2.45 GHz scene builder (inside Blender)")
    p.add_argument("--beat", choices=("hook", "mechanism", "payoff"), required=True)
    p.add_argument("--engine", choices=("eevee", "cycles"), default="eevee")
    p.add_argument("--samples", type=int, default=None)
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--device", choices=("optix", "cuda", "cpu"), default="optix")
    p.add_argument("--preset", action="store_true",
                   help="also run scripts/blender_gpu_preset.py (Cycles GPU preset)")
    p.add_argument("--out", required=True, help="output PNG path")
    p.add_argument("--blend-out", default=None, help="optional .blend to save after building")
    p.add_argument("--hide-text", action="store_true",
                   help="hide all text objects (typeset captions/labels in post instead)")
    p.add_argument("--animate", action="store_true",
                   help="add keyframed motion and render an animation, not a still")
    p.add_argument("--frames", type=int, default=240, help="total animated frames (motion timeline)")
    p.add_argument("--frame-start", type=int, default=1)
    p.add_argument("--frame-end", type=int, default=None, help="default: --frames")
    p.add_argument("--out-dir", default=None, help="animation PNG dir (with --animate; overrides --out)")
    return p.parse_args(argv)


def srgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def material(name, hex_color, metallic=0.0, roughness=0.5, transmission=0.0,
             alpha=1.0, emission_hex=None, emission_strength=0.0, clearcoat=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    def set_in(key, value):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = value
    set_in("Base Color", (*srgb(hex_color), 1.0))
    set_in("Metallic", metallic)
    set_in("Roughness", roughness)
    set_in("Transmission", transmission)
    set_in("Alpha", alpha)
    set_in("Clearcoat", clearcoat)
    if emission_hex:
        set_in("Emission", (*srgb(emission_hex), 1.0))
        set_in("Emission Strength", emission_strength)
    if alpha < 1.0:
        try:
            mat.blend_method = 'BLEND'
        except Exception:
            pass
        try:
            mat.use_transparency = True
        except Exception:
            pass
    return mat


def assign(obj, mat, smooth=False):
    if mat is not None:
        obj.data.materials.append(mat)
    if smooth and hasattr(obj.data, "polygons"):
        for poly in obj.data.polygons:
            poly.use_smooth = True
    return obj


def box(name, loc, dims, mat):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return assign(obj, mat)


def cylinder(name, loc, radius, depth, mat, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth,
                                          location=loc, vertices=vertices)
    obj = bpy.context.active_object
    obj.name = name
    return assign(obj, mat, smooth=True)


def sphere(name, loc, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc,
                                           segments=32, ring_count=16)
    obj = bpy.context.active_object
    obj.name = name
    return assign(obj, mat, smooth=True)


def torus(name, loc, major_radius, minor_radius, mat, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rotation,
                                       major_radius=major_radius,
                                       minor_radius=minor_radius,
                                       major_segments=48, minor_segments=16)
    obj = bpy.context.active_object
    obj.name = name
    return assign(obj, mat, smooth=True)


def tube_between(name, p1, p2, radius, mat):
    p1, p2 = Vector(p1), Vector(p2)
    mid = (p1 + p2) / 2
    depth = (p2 - p1).length
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=mid,
                                          vertices=20)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(
        (p2 - p1).normalized())
    return assign(obj, mat, smooth=True)


def curve_tube(name, points, radius, mat):
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new('POLY')
    spline.points.add(len(points) - 1)
    for co, point in zip(points, spline.points):
        point.co = (*co, 1.0)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)
    return obj


def wave_tube(name, start, end, amp, waves, radius, mat, phase=0.0):
    start, end = Vector(start), Vector(end)
    axis = (end - start).normalized()
    ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
    perp = axis.cross(ref).normalized()
    perp2 = axis.cross(perp).normalized()
    points = []
    steps = 40
    for i in range(steps + 1):
        t = i / steps
        off = math.sin(t * waves * 2 * math.pi + phase) * amp * math.sin(t * math.pi)
        points.append(start + (end - start) * t + perp * off)
    return curve_tube(name, points, radius, mat)


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = direction.to_track_quat('-Z', 'Y')


def face_basis(pos, cam_pos):
    forward = (Vector(cam_pos) - Vector(pos)).normalized()
    up = Vector((0, 0, 1)) - forward * Vector((0, 0, 1)).dot(forward)
    up.normalize()
    right = up.cross(forward).normalized()
    return right, up, forward


def oriented(obj, pos, cam_pos, scale=(1.0, 1.0, 1.0)):
    right, up, forward = face_basis(pos, cam_pos)
    basis = Matrix((right * scale[0], up * scale[1], forward * scale[2]))
    mat4 = basis.transposed().to_4x4()
    mat4.translation = Vector(pos)
    obj.matrix_world = mat4
    return right, up, forward


def text_object(name, body, pos, cam_pos, size, mat, align_x='CENTER', scale=(1, 1, 1)):
    curve = bpy.data.curves.new(name, 'FONT')
    curve.body = body
    curve.size = size
    curve.align_x = align_x
    curve.align_y = 'CENTER'
    curve.extrude = 0.004
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)
    oriented(obj, pos, cam_pos, scale=scale)
    return obj


def backing_panel(name, center, cam_pos, width, height, mat):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=center)
    obj = bpy.context.active_object
    obj.name = name
    right, up, forward = face_basis(center, cam_pos)
    pos = Vector(center) - forward * 0.02
    basis = Matrix((right * width, up * height, forward))
    mat4 = basis.transposed().to_4x4()
    mat4.translation = pos
    obj.matrix_world = mat4
    return assign(obj, mat)


def make_label(text, anchor, label_pos, cam_pos, mats, size=0.13):
    width = len(text) * size * 0.80 + 0.3
    backing_panel("LabelBG_" + text[:12], label_pos, cam_pos,
                  width, size * 1.8, mats['label_bg'])
    text_object("Label_" + text[:12], text, label_pos, cam_pos, size, mats['white'])
    sphere("Anchor_" + text[:12], anchor, size * 0.22, mats['yellow'])
    tube_between("Leader_" + text[:12], anchor, label_pos, 0.012, mats['leader'])


def make_caption(segments, center, cam_pos, mats, size=0.3):
    # segments: list of (text, is_key). Key word sits on a yellow highlight.
    right, up, forward = face_basis(center, cam_pos)
    widths = [len(t) * size * 0.72 for t, _ in segments]
    total = sum(widths)
    backing_panel("CaptionBG", center, cam_pos, total + 0.35, size * 2.0, mats['label_bg'])
    x = -total / 2
    for (text, is_key), w in zip(segments, widths):
        if text.strip():
            seg_center = Vector(center) + right * (x + w / 2)
            text_pos = seg_center + forward * 0.03
            if is_key:
                # empirical: the highlight panel renders narrower than its
                # nominal width and the key text sits left of centre on this
                # Blender build; compensate both so the word lands on the box.
                backing_panel("CaptionKey", seg_center, cam_pos,
                              (w + 0.25) * 1.75, size * 1.7, mats['yellow'])
                text_pos = text_pos + right * (w * 0.42)
                mat = mats['dark_text']
            else:
                mat = mats['white']
            text_object("Caption_" + text.strip()[:12], text,
                        text_pos, cam_pos, size, mat)
        x += w


def arrow(name, start, direction, length, radius, mat):
    direction = Vector(direction).normalized()
    start = Vector(start)
    shaft_end = start + direction * (length * 0.68)
    tube_between(name + "_shaft", start, shaft_end, radius, mat)
    bpy.ops.mesh.primitive_cone_add(radius1=radius * 2.6, radius2=0.0,
                                      depth=length * 0.38,
                                      location=start + direction * (length * 0.83),
                                      vertices=24)
    cone = bpy.context.active_object
    cone.name = name + "_head"
    cone.rotation_mode = 'QUATERNION'
    cone.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(direction)
    return assign(cone, mat, smooth=True)


def molecule(name, center, scale, euler_deg, mats):
    rot = Euler([math.radians(a) for a in euler_deg], 'XYZ').to_matrix()
    center = Vector(center)
    def w(local):
        return center + rot @ (Vector(local) * scale)
    sphere(name + "_O", w((0, 0, 0)), 0.13 * scale, mats['oxygen'])
    half = math.radians(52.25)
    h1 = Vector((math.sin(half), 0, math.cos(half)))
    h2 = Vector((-math.sin(half), 0, math.cos(half)))
    for i, hdir in enumerate((h1, h2)):
        hp = w(hdir * 0.24)
        sphere(name + "_H%d" % i, hp, 0.085 * scale, mats['hydrogen'])
        tube_between(name + "_bond%d" % i, w((0, 0, 0)), hp, 0.035 * scale, mats['bond'])
    dipole_dir = rot @ Vector((0, 0, -1))
    arrow(name + "_dipole", w((0, 0, -0.1)), dipole_dir, 0.5 * scale,
          0.03 * scale, mats['yellow'])


def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                  bpy.data.cameras, bpy.data.lights):
        for item in list(block):
            block.remove(item)


def cyclorama(mat):
    profile = [(-9.0, 0.0), (3.5, 0.0)]
    for i in range(1, 7):
        t = (math.pi / 2) * i / 6
        profile.append((3.5 + 1.8 * math.sin(t), 1.8 - 1.8 * math.cos(t)))
    profile.append((5.3, 9.0))
    verts, faces = [], []
    for y, z in profile:
        verts.append((-11.0, y, z))
        verts.append((11.0, y, z))
    for i in range(len(profile) - 1):
        a = 2 * i
        faces.append((a, a + 1, a + 3, a + 2))
    mesh = bpy.data.meshes.new("Cyclorama")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Cyclorama", mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(mat)
    return obj


def boolean_cut(obj, cutter, name):
    mod = obj.modifiers.new(name, 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    try:
        mod.solver = 'EXACT'
    except Exception:
        pass
    mod.object = cutter
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def cabinet(mats):
    shell = box("CavityShell", (0, 0, 1.15), (3.4, 2.4, 2.3), mats['steel'])
    hollow = box("CutterHollow", (0, -0.35, 1.2), (3.0, 2.6, 1.9), None)
    boolean_cut(shell, hollow, "HollowOut")
    slice_cut = box("CutterSlice", (1.5, -0.9, 2.0), (1.2, 1.4, 1.2), None)
    boolean_cut(shell, slice_cut, "CutawaySlice")
    bev = shell.modifiers.new("EdgeSoft", 'BEVEL')
    bev.width = 0.02
    bev.segments = 2
    # glossy plastic front frame around the opening (front face y = -1.2)
    box("FrameTop", (0, -1.22, 2.18), (3.44, 0.1, 0.24), mats['plastic_dark'])
    box("FrameBottom", (0, -1.22, 0.12), (3.44, 0.1, 0.24), mats['plastic_dark'])
    box("FrameLeft", (-1.62, -1.22, 1.15), (0.24, 0.1, 2.3), mats['plastic_dark'])
    box("FrameRight", (1.58, -1.22, 1.15), (0.36, 0.1, 2.3), mats['plastic_dark'])
    return shell


def turntable_and_mug(mats):
    cylinder("TurntableBase", (-0.25, -0.15, 0.30), 0.30, 0.10, mats['plastic_dark'])
    cylinder("GlassTurntable", (-0.25, -0.15, 0.39), 0.95, 0.07, mats['glass'])
    mug_x, mug_y, mug_bottom = -0.25, -0.15, 0.43
    cylinder("Mug", (mug_x, mug_y, mug_bottom + 0.39), 0.36, 0.78, mats['mug'])
    torus("MugRim", (mug_x, mug_y, mug_bottom + 0.78), 0.36, 0.035, mats['mug'])
    cylinder("WaterTop", (mug_x, mug_y, mug_bottom + 0.70), 0.31, 0.04, mats['water'])
    torus("MugHandle", (mug_x + 0.44, mug_y, mug_bottom + 0.42), 0.20, 0.045,
          mats['mug'], rotation=(0, math.radians(90), 0))
    return Vector((mug_x, mug_y, mug_bottom + 0.78))


def magnetron_and_waveguide(mats):
    box("MagnetronBody", (2.15, 0.35, 1.62), (0.55, 0.72, 1.0), mats['steel_dark'])
    for i in range(5):
        z = 1.28 + i * 0.17
        box("MagnetronFin%d" % i, (2.15, 0.35, z), (0.78, 0.9, 0.07), mats['steel'])
    cylinder("MagnetronCap", (2.15, 0.35, 2.22), 0.20, 0.22, mats['steel_dark'])
    box("Waveguide", (1.78, 0.35, 1.95), (0.75, 0.45, 0.34), mats['steel'])
    box("MicaCover", (1.47, 0.35, 1.95), (0.06, 0.5, 0.55), mats['mica'])
    return Vector((1.30, 0.35, 1.95))


def wave_material(strength):
    return material("WaveGlow", "#FF7A1A", roughness=0.4,
                    emission_hex="#FF7A1A", emission_strength=strength)


def add_waves(origin, mats, strength, thick=0.016):
    mat = wave_material(strength)
    ends = [(-0.25, -0.15, 1.35), (0.95, -0.85, 0.95), (-1.15, 0.65, 1.05),
            (0.25, 0.85, 1.75)]
    for i, end in enumerate(ends):
        wave_tube("Wave%d" % i, origin, end, 0.18, 5, thick, mat, phase=i * 1.3)
    return mat


def add_heat_particles(center, count, mats):
    rng = random.Random(7)
    for i in range(count):
        loc = (center.x + rng.uniform(-0.75, 0.75),
               center.y + rng.uniform(-0.75, 0.75),
               center.z - 0.55 + rng.uniform(0, 1.5))
        sphere("Heat%d" % i, loc, rng.uniform(0.02, 0.05), mats['heat'])


def add_steam(mug_top, mats):
    for i, dx in enumerate((-0.16, 0.0, 0.16)):
        pts = []
        for k in range(7):
            t = k / 6
            pts.append((mug_top.x + dx + 0.12 * math.sin(t * 5 + i),
                        mug_top.y, mug_top.z + 0.08 + t * 0.95))
        curve_tube("Steam%d" % i, pts, 0.032, mats['steam'])


def add_area_light(name, loc, target, energy, size, hex_color):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.size = size
    data.color = srgb(hex_color)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    look_at(obj, target)
    return obj


def add_camera(loc, target, lens=38):
    data = bpy.data.cameras.new("Camera")
    data.lens = lens
    obj = bpy.data.objects.new("Camera", data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    look_at(obj, target)
    bpy.context.scene.camera = obj
    return obj


def run_gpu_preset(args):
    """Run scripts/blender_gpu_preset.py in this Blender process, defensively."""
    here = os.path.dirname(os.path.abspath(__file__))
    preset = os.path.join(here, "blender_gpu_preset.py")
    if not os.path.exists(preset):
        print("[scene] preset script not found next to builder; using inline Cycles")
        return False
    old_argv = sys.argv
    sys.argv = [preset, "--", "--samples", str(args.samples or 128),
                "--width", str(args.width), "--height", str(args.height),
                "--device", args.device]
    try:
        with open(preset, "r", encoding="utf-8") as fh:
            code = fh.read()
        exec(compile(code, preset, "exec"),
             {"__name__": "__main__", "__file__": preset})
        print("[scene] applied blender_gpu_preset.py")
        return True
    except SystemExit as exc:
        print("[scene] preset exited early:", exc)
        return False
    except Exception as exc:
        print("[scene] preset failed, inline fallback:", exc)
        return False
    finally:
        sys.argv = old_argv


def set_render_settings(args):
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 780  # 26 s at 30 fps; the chunk runner drives the range
    scene.render.fps = args.fps
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = False
    try:
        scene.view_settings.view_transform = 'AgX'
    except Exception:
        scene.view_settings.view_transform = 'Filmic'
    if args.engine == 'cycles':
        applied = run_gpu_preset(args) if args.preset else False
        if not applied:
            scene.render.engine = 'CYCLES'
            cycles = scene.cycles
            cycles.samples = args.samples or 128
            cycles.use_denoising = True
            for denoiser in ('OPENIMAGEDENOISE', 'OPTIX'):
                try:
                    cycles.denoiser = denoiser
                    break
                except Exception:
                    continue
            cycles.device = 'CPU' if args.device == 'cpu' else 'GPU'
    else:
        for engine in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
            try:
                scene.render.engine = engine
                break
            except Exception:
                continue
        eevee = getattr(scene, "eevee", None)
        if eevee is not None:
            for prop, value in (("taa_render_samples", args.samples or 32),
                                ("use_gtao", True), ("use_bloom", False)):
                try:
                    setattr(eevee, prop, value)
                except Exception:
                    pass


BEATS = {
    "hook": {
        "cam": (4.1, -7.3, 3.1), "target": (0.1, 0.0, 1.15),
        "wave_strength": 2.0, "wave_thick": 0.024, "heat": 0, "steam": False,
        "molecules": [((-0.55, -2.0, 0.8), 0.62, (20, 0, 30)),
                      ((0.5, -2.05, 1.05), 0.55, (-15, 20, 0))],
        "labels": [("MAGNETRON", (2.15, 0.1, 1.9), (1.95, -1.5, 3.05)),
                   ("2.45 GHz", (0.8, -0.3, 1.7), (-0.1, -1.6, 2.8)),
                   ("WATER MUG", (-0.25, -0.4, 1.0), (-0.32, -1.6, 2.05))],
        "caption": [("Bina aag ", False), ("garam", True)],
        "caption_size": 0.16,
    },
    "mechanism": {
        "cam": (3.0, -5.4, 2.7), "target": (0.3, -0.3, 1.1),
        "wave_strength": 3.5, "wave_thick": 0.026, "heat": 10, "steam": False,
        "molecules": [((1.9, -2.3, 1.5), 1.45, (35, 0, 40)),
                      ((2.3, -2.4, 0.7), 0.95, (-20, 30, 10))],
        "labels": [("MAGNETRON", (2.15, 0.1, 1.9), (1.25, -1.35, 2.75)),
                   ("H2O MOLECULE", (1.9, -2.3, 1.5), (0.55, -1.7, 2.35)),
                   ("DIPOLE ARROW", (2.35, -2.35, 1.05), (1.55, -1.7, 1.0))],
        "caption": [("Waves ", False), ("ghumati", True)],
        "caption_size": 0.13,
    },
    "payoff": {
        "cam": (3.8, -6.6, 3.0), "target": (0.0, 0.0, 1.15),
        "wave_strength": 4.5, "wave_thick": 0.03, "heat": 30, "steam": True,
        "molecules": [((1.75, -2.2, 1.45), 1.2, (70, 25, 80)),
                       ((2.6, -2.6, 0.8), 0.95, (15, -35, 120))],
        "labels": [("MOLECULES ROTATE", (1.75, -2.2, 1.45), (0.15, -1.7, 2.75)),
                   ("ROTATION = HEAT", (2.6, -2.6, 0.8), (1.05, -1.9, 0.95))],
        "caption": [("Ghoomna hi ", False), ("HEAT", True)],
        "caption_size": 0.14,
    },
}


def build_materials():
    return {
        'cyclo': material("CycloramaDark", "#0A0A0F", roughness=0.95),
        'steel': material("BrushedSteel", "#B8BDC4", metallic=0.9, roughness=0.38),
        'steel_dark': material("DarkSteel", "#5A6068", metallic=0.9, roughness=0.45),
        'plastic_dark': material("GlossPlasticDark", "#17181C", roughness=0.28, clearcoat=0.4),
        'glass': material("TurntableGlass", "#C8D6DA", roughness=0.08, transmission=0.9, alpha=0.85),
        'mug': material("MugGloss", "#E8D9BE", roughness=0.24, clearcoat=0.5),
        'water': material("WaterTop", "#7FA8B8", roughness=0.15),
        'mica': material("MicaCover", "#CBB98F", roughness=0.7),
        'oxygen': material("OxygenRed", "#D63A2A", roughness=0.35, clearcoat=0.4),
        'hydrogen': material("HydrogenWhite", "#F2F2F0", roughness=0.4),
        'bond': material("BondGray", "#9AA0A6", roughness=0.5),
        'yellow': material("HighlightYellow", "#FFD23F", roughness=0.4,
                           emission_hex="#FFD23F", emission_strength=0.6),
        'leader': material("LeaderLine", "#FFD23F", roughness=0.5,
                           emission_hex="#FFD23F", emission_strength=0.25),
        'heat': material("HeatParticle", "#FF8A2A", roughness=0.5,
                         emission_hex="#FF6A00", emission_strength=3.0),
        'steam': material("Steam", "#DDE6EA", roughness=0.9, alpha=0.55,
                          emission_hex="#BFCED6", emission_strength=0.35),
        'white': material("TextWhite", "#FFFFFF", roughness=0.6),
        'dark_text': material("TextDark", "#0A0A10", roughness=0.6),
        'label_bg': material("LabelBox", "#0A0A10", roughness=0.55),
    }


def build_scene(beat_name):
    cfg = BEATS[beat_name]
    clear_scene()
    mats = build_materials()
    # world
    scene = bpy.context.scene
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*srgb("#0A0A0F"), 1.0)
    bg.inputs[1].default_value = 0.4
    cyclorama(mats['cyclo'])
    cabinet(mats)
    mug_top = turntable_and_mug(mats)
    wave_origin = magnetron_and_waveguide(mats)
    add_waves(wave_origin, mats, cfg["wave_strength"], thick=cfg["wave_thick"])
    for i, (center, scale, euler) in enumerate(cfg["molecules"]):
        molecule("Mol%d" % i, center, scale, euler, mats)
    if cfg["heat"]:
        add_heat_particles(mug_top, cfg["heat"], mats)
    if cfg["steam"]:
        add_steam(mug_top, mats)
    # 3-point area-light rig + warm cavity practical
    add_area_light("KeyLight", (4.5, -5.5, 6.5), (0, 0, 1.0), 900, 5.0, "#FFE8D0")
    add_area_light("FillLight", (-5.5, -4.5, 3.0), (0, 0, 1.0), 420, 4.0, "#CFE0FF")
    add_area_light("RimLight", (0.5, 5.5, 5.5), (0, 0, 1.2), 700, 4.0, "#FFFFFF")
    return cfg, mats, mug_top



def _parent_to(obj, empty):
    bpy.context.view_layer.update()
    obj.parent = empty
    obj.matrix_parent_inverse = empty.matrix_world.inverted()


def animate_scene(args, cfg, cam_obj):
    total = args.frames
    bpy.context.view_layer.update()
    # turntable + mug rotate together
    tt = bpy.data.objects.new("TurntablePivot", None)
    bpy.context.collection.objects.link(tt)
    tt.location = (-0.25, -0.15, 0.43)
    for name in ("GlassTurntable", "Mug", "MugRim", "WaterTop", "MugHandle"):
        if name in bpy.data.objects:
            _parent_to(bpy.data.objects[name], tt)
    tt.rotation_euler = (0, 0, 0)
    tt.keyframe_insert("rotation_euler", frame=1)
    tt.rotation_euler = (0, 0, math.radians(180))
    tt.keyframe_insert("rotation_euler", frame=total)
    # molecules oscillate (dipole swinging)
    for i in range(len(cfg["molecules"])):
        oxy = bpy.data.objects.get("Mol%d_O" % i)
        if oxy is None:
            continue
        piv = bpy.data.objects.new("Mol%dPivot" % i, None)
        bpy.context.collection.objects.link(piv)
        piv.location = oxy.location
        for obj in list(bpy.data.objects):
            if obj.name.startswith("Mol%d_" % i) and obj is not oxy:
                _parent_to(obj, piv)
        _parent_to(oxy, piv)
        for f in range(1, total + 1, 15):
            ph = 2 * math.pi * (f - 1) / 60.0 + i * 1.7
            piv.rotation_euler = (0.9 * math.sin(ph), 0, 0.5 * math.sin(ph * 0.7))
            piv.keyframe_insert("rotation_euler", frame=f)
    # wave glow pulses
    wmat = bpy.data.materials.get("WaveGlow")
    if wmat is not None:
        bsdf = wmat.node_tree.nodes["Principled BSDF"]
        inp = bsdf.inputs["Emission Strength"]
        base = cfg["wave_strength"]
        for f in range(1, total + 1, 15):
            inp.default_value = base * (0.75 + 0.45 * math.sin(2 * math.pi * (f - 1) / 45.0))
            inp.keyframe_insert("default_value", frame=f)
    # heat particles grow
    for obj in bpy.data.objects:
        if obj.name.startswith("Heat"):
            obj.scale = (0.6, 0.6, 0.6)
            obj.keyframe_insert("scale", frame=1)
            obj.scale = (1.35, 1.35, 1.35)
            obj.keyframe_insert("scale", frame=total)
    # slow camera dolly-in (~12%)
    target = Vector(cfg["target"])
    start_loc = Vector(cam_obj.location)
    cam_obj.keyframe_insert("location", frame=1)
    cam_obj.location = target + (start_loc - target) * 0.88 + Vector((0, 0, 0.18))
    cam_obj.keyframe_insert("location", frame=total)
    cam_obj.location = start_loc


def place_texts(cfg, mats, cam_obj, hide=False):
    cam_pos = Vector(cam_obj.location)
    for text, anchor, label_pos in cfg["labels"]:
        make_label(text, anchor, label_pos, cam_pos, mats)
    # caption low in frame: below target, pulled toward the camera
    cam = cam_obj
    target = Vector(cfg["target"])
    right = cam.matrix_world.col[0].xyz.normalized()
    up = cam.matrix_world.col[1].xyz.normalized()
    back = cam.matrix_world.col[2].xyz.normalized()  # scene -> camera direction
    dist = (target - cam_pos).length * 0.62
    frame_h = 2 * dist * math.tan(cam_obj.data.angle_y / 2)
    center = cam_pos - back * dist - up * (frame_h * 0.34)
    make_caption(cfg["caption"], center, cam_pos, mats, size=cfg["caption_size"])
    if hide:
        for obj in bpy.data.objects:
            if obj.type == 'FONT' or obj.name.startswith(("LabelBG", "Caption", "Anchor", "Leader")):
                obj.hide_render = True


def main():
    args = parse_args()
    cfg, mats, _mug_top = build_scene(args.beat)
    cam_obj = add_camera(cfg["cam"], cfg["target"])
    bpy.context.view_layer.update()
    place_texts(cfg, mats, cam_obj, hide=args.hide_text)
    set_render_settings(args)
    out_dir = os.path.dirname(os.path.abspath(args.out))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    if args.blend_out:
        blend_dir = os.path.dirname(os.path.abspath(args.blend_out))
        if blend_dir:
            os.makedirs(blend_dir, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend_out))
        print("[scene] saved blend:", args.blend_out)
    if args.animate:
        animate_scene(args, cfg, cam_obj)
        scene = bpy.context.scene
        scene.frame_start = args.frame_start
        scene.frame_end = args.frame_end or args.frames
        anim_dir = os.path.abspath(args.out_dir or args.out)
        os.makedirs(anim_dir, exist_ok=True)
        scene.render.filepath = os.path.join(anim_dir, "frame_####")
        bpy.ops.render.render(animation=True)
        print("BUILDER_ANIM_OK frames=%d-%d dir=%s" % (
            scene.frame_start, scene.frame_end, anim_dir))
    else:
        bpy.context.scene.render.filepath = os.path.abspath(args.out)
        bpy.ops.render.render(write_still=True)
    print("BUILDER_OK beat=%s engine=%s out=%s" % (
        args.beat, bpy.context.scene.render.engine, args.out))


main()
