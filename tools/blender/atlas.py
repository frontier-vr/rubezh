"""Перевод моделей на атлас-палитру (YG-12; тот же приём годится для MM-13).

Каждая грань получает UV внутри ячейки атласа своего материала (tools/art/palette_atlas.py):
проекция на плоскость по главной оси нормали, с сохранением пропорций грани, с полем от края
ячейки — без заползания на соседний цвет при мипмапах. Потом у меша остаётся один материал.

Запуск в Blender (после построения моделей):
    exec(open(r"B:\\Project-1\\tools\\blender\\atlas.py", encoding="utf-8").read())
    atlasize(objects, ENV_CELLS, "ENV_Atlas")
"""
import os

import bmesh
import bpy

_PALETTE = os.path.join(os.environ.get("RUBEZH_ROOT", r"B:\Project-1"), "tools", "art", "palette_atlas.py")
_pal = {"__file__": _PALETTE}
exec(open(_PALETTE, encoding="utf-8").read().split("def rgb")[0], _pal)
ENV_CELLS = [c[0] for c in _pal["ENV_CELLS"]]
WEAPON_CELLS = [c[0] for c in _pal["WEAPON_CELLS"]]
GRID = _pal["GRID"]
ENV_TILED = {name: meters for name, _, _, meters in _pal["ENV_TILES"]}


def cell_rect(index, pad=0.04):
    """Прямоугольник ячейки в UV (v снизу вверх; строка 0 — верх картинки) с полем pad от размера ячейки."""
    size = 1.0 / GRID
    col, row = index % GRID, index // GRID
    u0 = col * size + pad * size
    v0 = 1.0 - (row + 1) * size + pad * size
    return u0, v0, size * (1 - 2 * pad)


def atlas_material(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    return m


def atlasize(objects, cells, material_name, pad=0.04, keep=(), tiled=None):
    """Все грани objects — в ячейки атласа по имени их материала; один материал material_name.
    Материалы из keep (свои текстуры: мишенный лист, вспышка) остаются отдельными слотами, их UV не трогаем.
    Материалы из tiled (имя → метров на повтор текстуры) тоже остаются слотами, UV — мировые метры / повтор:
    большие плоскости (стены, пол, потолок) в ячейке 512 пикселей мылятся."""
    tiled = tiled or {}
    keep = tuple(keep) + tuple(tiled)
    mat = atlas_material(material_name)
    missing = set()
    done = set()
    for ob in objects:
        if ob.type != 'MESH' or ob.data.name in done:
            continue
        me = ob.data
        done.add(me.name)          # общий меш (патроны магазина) — один раз
        names = [s.material.name if s.material else '' for s in ob.material_slots]
        bm = bmesh.new()
        bm.from_mesh(me)
        uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new('UVMap')
        kept = [n for n in dict.fromkeys(names) if n in keep]
        # Слот атласа — первым, если на атлас идёт хоть одна грань (лист мишени — целиком свой).
        face_names = [names[f.material_index] if f.material_index < len(names) else '' for f in bm.faces]
        uses_atlas = any(n not in keep for n in face_names)
        first = 1 if uses_atlas else 0
        for f in bm.faces:
            name = names[f.material_index] if f.material_index < len(names) else ''
            if name in tiled:
                n = f.normal
                ax = max(range(3), key=lambda k: abs(n[k]))
                a, b = [(1, 2), (0, 2), (0, 1)][ax]
                for l in f.loops:
                    w = ob.matrix_world @ l.vert.co
                    l[uv].uv = (w[a] / tiled[name], w[b] / tiled[name])
            if name in keep:
                f.material_index = first + kept.index(name)
                continue
            if name == material_name:          # уже на атласе (повторный прогон) — UV не трогаем
                f.material_index = 0
                continue
            if name not in cells:
                missing.add(name)
                index = 0
            else:
                index = cells.index(name)
            n = f.normal
            ax = max(range(3), key=lambda k: abs(n[k]))
            a, b = [(1, 2), (0, 2), (0, 1)][ax]
            pts = [(l.vert.co[a], l.vert.co[b]) for l in f.loops]
            ua = [p[0] for p in pts]
            vb = [p[1] for p in pts]
            ext = max(max(ua) - min(ua), max(vb) - min(vb), 1e-6)
            u0, v0, s = cell_rect(index, pad)
            for l, (pa, pb) in zip(f.loops, pts):
                l[uv].uv = (u0 + (pa - min(ua)) / ext * s, v0 + (pb - min(vb)) / ext * s)
            f.material_index = 0
        bm.to_mesh(me)
        bm.free()
        old = {s.material.name: s.material for s in ob.material_slots if s.material}
        index = [p.material_index for p in me.polygons]
        me.materials.clear()        # сбрасывает material_index граней — возвращаем после
        if uses_atlas:
            me.materials.append(mat)
        for n in kept:
            me.materials.append(old[n])
        me.polygons.foreach_set('material_index', index)
    return sorted(missing)
