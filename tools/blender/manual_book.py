"""Модель мануала O-48 (docs/manual.md): раскрытая книжка, две страницы-плоскости под текстуры.

/Applications/Blender.app/Contents/MacOS/Blender -b -P tools/blender/manual_book.py
→ Assets/_Rubezh/Art/Manual/ManualBook.fbx. Страница 0,20 × 0,2734 м (пропорция PNG 1024 × 1400),
корешок вдоль Y, перёд (−Y) — к читателю. Страницы приподняты к краям на TILT градусов.
Пюпитр: доска наклонена на TOP_TILT к читателю, книжку на неё ставит префаб (docs/manual.md).
"""
import math
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Assets/_Rubezh/Art/Manual/ManualBook.fbx"
PW, PH = 0.20, 0.2734
COVER_T, BLOCK_T, MARGIN, TILT = 0.004, 0.012, 0.008, 7.0

exec((ROOT / "tools/blender/rubezh_fbx.py").read_text(encoding="utf-8"))


def flatten(root):
    """Один уровень вложенности (art-pipeline.md §3): трансформы деталей запекаются в меш, пустышки уходят."""
    bpy.context.view_layer.update()
    for ob in [o for o in bpy.data.objects if o.type == 'MESH']:
        world = ob.matrix_world.copy()
        ob.parent = None
        ob.data.transform(world)
        ob.matrix_world.identity()
        ob.parent = root
    for ob in [o for o in bpy.data.objects if o.type == 'EMPTY' and o is not root]:
        bpy.data.objects.remove(ob)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0


def material(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    return m


cover = material("Manual_Cover", (0.12, 0.13, 0.15))
paper = material("Manual_Paper", (0.93, 0.90, 0.83))
page = material("Manual_Page", (1, 1, 1))

root = bpy.data.objects.new("ManualBook", None)
scene.collection.objects.link(root)


def box(name, size, loc, mat, parent):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(mat)
    ob.parent = parent
    return ob


def plane(name, loc, mat, parent):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (PW - 0.004, PH - 0.004, 1)
    bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(mat)
    ob.parent = parent
    return ob


for side, sign in (("L", -1), ("R", 1)):
    half = bpy.data.objects.new("Half_" + side, None)
    scene.collection.objects.link(half)
    half.parent = root
    half.rotation_euler = (0, math.radians(-TILT * sign), 0)
    x = sign * (PW / 2 + MARGIN / 2)
    box("Cover_" + side, (PW + MARGIN, PH + 2 * MARGIN, COVER_T), (x, 0, COVER_T / 2), cover, half)
    box("Block_" + side, (PW, PH, BLOCK_T), (sign * PW / 2, 0, COVER_T + BLOCK_T / 2), paper, half)
    plane("Page_" + side, (sign * PW / 2, 0, COVER_T + BLOCK_T + 0.0005), page, half)


flatten(root)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=str(OUT), use_selection=True, **FBX_SETTINGS)
print("tris", triangles([o for o in scene.objects if o.type == 'MESH']))

# Пюпитр O-49: книжка лежит на наклонной доске на высоте стола, лицом к читателю (−Y).
LECTERN_OUT = ROOT / "Assets/_Rubezh/Art/Manual/ManualLectern.fbx"
TOP_H, TOP_TILT = 1.0, 35.0
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
metal = material("Lectern_Metal", (0.25, 0.27, 0.29))
wood = material("Lectern_Top", (0.18, 0.19, 0.21))
lectern = bpy.data.objects.new("ManualLectern", None)
scene.collection.objects.link(lectern)
box("Base", (0.40, 0.34, 0.03), (0, 0, 0.015), metal, lectern)
box("Post", (0.06, 0.06, TOP_H - 0.06), (0, 0.04, (TOP_H - 0.06) / 2 + 0.03), metal, lectern)
top_pivot = bpy.data.objects.new("Top", None)
scene.collection.objects.link(top_pivot)
top_pivot.parent = lectern
top_pivot.location = (0, 0.04, TOP_H)
top_pivot.rotation_euler = (math.radians(TOP_TILT), 0, 0)
box("Board", (0.50, 0.36, 0.025), (0, 0, -0.0125), wood, top_pivot)
box("Lip", (0.50, 0.02, 0.03), (0, -0.17, 0.015), metal, top_pivot)
flatten(lectern)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=str(LECTERN_OUT), use_selection=True, **FBX_SETTINGS)
print("lectern tris", triangles([o for o in scene.objects if o.type == 'MESH']))
