import bpy
import math
import mathutils
import os


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SOURCE_DIR = os.path.join(ROOT, "assets-src", "external", "ship", "source", "model", "Ship1")
SOURCE = os.path.join(SOURCE_DIR, "Ship.fbx")
OUTPUT = os.path.join(ROOT, "public", "models", "pirate-ship-realistic.glb")
TEXTURE_DIR = os.path.join(ROOT, "assets-src", "external", "ship", "optimized-textures")

os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
os.makedirs(TEXTURE_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SOURCE)

# Keep the authored PBR graph, but cap every loaded source image at 2K so the
# embedded web payload does not carry the original oversized texture set.
for image in list(bpy.data.images):
    if image.source != "FILE" or not image.has_data:
        continue
    width, height = image.size
    longest = max(width, height)
    if longest > 2048:
        factor = 2048.0 / longest
        image.scale(max(1, round(width * factor)), max(1, round(height * factor)))
    basename = os.path.basename(bpy.path.abspath(image.filepath)) or (image.name + ".png")
    stem, _ = os.path.splitext(basename)
    destination = os.path.join(TEXTURE_DIR, stem + ".png")
    image.filepath_raw = destination
    image.file_format = "PNG"
    image.save()

meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
if not meshes:
    raise RuntimeError("No ship meshes were imported")

# One consolidated mesh preserves material slots while cutting hundreds of
# runtime object/draw traversal costs.
bpy.ops.object.select_all(action="DESELECT")
for obj in meshes:
    obj.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.join()
ship = bpy.context.active_object
ship.name = "TreasureHunterPirateShip"

# Normalize the asset around the origin. Scene scale is controlled in React.
bpy.context.view_layer.update()
corners = [ship.matrix_world @ mathutils.Vector(corner) for corner in ship.bound_box]
minimum = mathutils.Vector((min(v.x for v in corners), min(v.y for v in corners), min(v.z for v in corners)))
maximum = mathutils.Vector((max(v.x for v in corners), max(v.y for v in corners), max(v.z for v in corners)))
center = (minimum + maximum) * 0.5
ship.location -= center

bpy.ops.object.select_all(action="DESELECT")
ship.select_set(True)
bpy.context.view_layer.objects.active = ship

bpy.ops.export_scene.gltf(
    filepath=OUTPUT,
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_yup=True,
    export_texcoords=True,
    export_normals=True,
    export_materials="EXPORT",
    export_colors=False,
    export_cameras=False,
    export_lights=False,
    export_animations=False,
)

print("SHIP_EXPORT=" + OUTPUT)
print("SHIP_EXPORT_BYTES=" + str(os.path.getsize(OUTPUT)))
