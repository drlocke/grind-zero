"""Write a plain 3MF (core spec) with several named objects in one shared frame (identity transforms).

Usage: python make_3mf.py <out.3mf> [@<object>] <name>=<mesh file> [<name>=<mesh file> ...] [@<object> ...]
Without @: every mesh is an object of its own (slicers load them at their positions; select all and use "assemble"
/ "merge as parts", as in the v23 release files). With @<object>: the meshes after it are the parts (components)
of one object, so a slicer keeps their relative positions even when a part does not reach the bed (it only drops
the whole object onto the bed, and every object here starts at z 0). Meshes are read with trimesh (STL or 3MF).
Base and lid must come in as OpenSCAD 3MF: at the junction corners two solids touch along an edge, which an
STL turns into non-manifold edges (known since v23); the 3MF keeps them apart.
"""
import sys
import zipfile
from xml.sax.saxutils import quoteattr

import trimesh

CT = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>"""
RELS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>"""


def mesh_xml(oid, name, m):
    v = "".join(f'<vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>' for x, y, z in m.vertices)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return f'<object id="{oid}" name={quoteattr(name)} type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>'


def main():
    out, specs = sys.argv[1], sys.argv[2:]
    objs, items, groups = [], [], []
    i = 0
    for spec in specs:
        if spec.startswith("@"):
            groups.append((spec[1:], []))
            continue
        i += 1
        name, path = spec.split("=", 1)
        m = trimesh.load(path, force="mesh", process=False)
        if path.lower().endswith(".stl"):      # triangle soup -> indexed; 3MF input keeps its own indexing
            m.merge_vertices()
        if not m.is_watertight:
            sys.exit(f"{path}: not watertight")
        objs.append(mesh_xml(i, name, m))
        if groups:
            groups[-1][1].append(i)
        else:
            items.append(f'<item objectid="{i}"/>')
    for name, ids in groups:
        i += 1
        comps = "".join(f'<component objectid="{k}"/>' for k in ids)
        objs.append(f'<object id="{i}" name={quoteattr(name)} type="model"><components>{comps}</components></object>')
        items.append(f'<item objectid="{i}"/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CT)
        z.writestr("_rels/.rels", RELS)
        z.writestr("3D/3dmodel.model", model)


if __name__ == "__main__":
    main()
