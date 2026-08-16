import bpy
import json
import os


SOURCE = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "external",
        "ship",
        "source",
        "model",
        "Ship1",
        "Ship.fbx",
    )
)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SOURCE)

meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
triangles = 0
vertices = 0
for obj in meshes:
    vertices += len(obj.data.vertices)
    triangles += sum(len(poly.vertices) - 2 for poly in obj.data.polygons)

payload = {
    "source": SOURCE,
    "objects": len(bpy.context.scene.objects),
    "meshes": len(meshes),
    "vertices": vertices,
    "triangles": triangles,
    "materials": sorted(
        {
            slot.material.name
            for obj in meshes
            for slot in obj.material_slots
            if slot.material
        }
    ),
    "mesh_names": [obj.name for obj in meshes],
}

print("SHIP_AUDIT=" + json.dumps(payload, sort_keys=True))
