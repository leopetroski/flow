"""Build the FE-1 Caribbean Realism Golden Cove vertical slice."""

import bpy
import math
import mathutils
import os
import random

random.seed(73)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ROCK_SOURCE = os.path.join(ROOT, "assets-src", "external", "polyhaven", "coast_rocks_01", "coast_rocks_01_1k.gltf")
SAND_DIR = os.path.join(ROOT, "assets-src", "external", "polyhaven", "aerial_beach_03")
OUTPUT = os.path.join(ROOT, "public", "models", "golden-cove-realistic.glb")

bpy.ops.wm.read_factory_settings(use_empty=True)


def principled(name, color, roughness=.8, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return mat


def image_texture(nodes, path, color_space="sRGB"):
    node = nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(path)
    node.image.colorspace_settings.name = color_space
    return node


def sand_material():
    mat = bpy.data.materials.new("Caribbean white sand PBR")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    shader = nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = .88
    diffuse = image_texture(nodes, os.path.join(SAND_DIR, "aerial_beach_03_diff_2k.jpg"))
    normal = image_texture(nodes, os.path.join(SAND_DIR, "aerial_beach_03_nor_gl_2k.jpg"), "Non-Color")
    normal_map = nodes.new("ShaderNodeNormalMap")
    normal_map.inputs["Strength"].default_value = .32
    links.new(diffuse.outputs["Color"], shader.inputs["Base Color"])
    links.new(normal.outputs["Color"], normal_map.inputs["Color"])
    links.new(normal_map.outputs["Normal"], shader.inputs["Normal"])
    return mat


SAND = sand_material()
WOOD = principled("Weathered palm wood", (.16, .075, .025), .92)
LEAF = principled("Sunlit palm leaves", (.035, .20, .065), .78)
LEAF_LIGHT = principled("Palm leaf highlights", (.08, .34, .10), .74)
RUIN = principled("Wet limestone ruins", (.29, .31, .27), .96)
GOLD = principled("Treasure metal", (.82, .38, .035), .24, .76)
CHEST = principled("Aged chest wood", (.13, .045, .012), .9)


def apply(obj, mat, smooth=True):
    obj.data.materials.append(mat)
    if smooth:
        for poly in obj.data.polygons:
            poly.use_smooth = True
    return obj


def irregular_disc(name, z, depth, base_radius, x_scale, y_scale, material, segments=72):
    top = []
    bottom = []
    for i in range(segments):
        angle = math.tau * i / segments
        noise = 1 + .085 * math.sin(angle * 3 + .8) + .045 * math.sin(angle * 7 - .4) + random.uniform(-.018, .018)
        radius = base_radius * noise
        top.append((math.cos(angle) * radius * x_scale, math.sin(angle) * radius * y_scale, z))
        bottom.append((math.cos(angle) * radius * x_scale * .92, math.sin(angle) * radius * y_scale * .92, z - depth))
    vertices = [(0, 0, z + .025)] + top + bottom
    faces = []
    for i in range(segments):
        nxt = (i + 1) % segments
        faces.append((0, 1 + i, 1 + nxt))
        faces.append((1 + i, 1 + segments + i, 1 + segments + nxt, 1 + nxt))
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    apply(obj, material, False)
    for loop in mesh.loops:
        vertex = mesh.vertices[loop.vertex_index].co
        loop_uv = ((vertex.x / (base_radius * x_scale * 2)) + .5, (vertex.y / (base_radius * y_scale * 2)) + .5)
        if not mesh.uv_layers:
            mesh.uv_layers.new(name="UVMap")
        mesh.uv_layers.active.data[loop.index].uv = loop_uv
    return obj


def palm_tree(index, x, y, height, lean):
    segments = 7
    for i in range(segments):
        t = i / segments
        next_t = (i + 1) / segments
        start = mathutils.Vector((x + lean * t * t, y, .62 + height * t))
        end = mathutils.Vector((x + lean * next_t * next_t, y, .62 + height * next_t))
        delta = end - start
        midpoint = (start + end) * .5
        radius = .105 * (1 - t * .52)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=radius, depth=delta.length, location=midpoint)
        trunk = bpy.context.object
        trunk.name = f"Palm_{index}_Trunk_{i}"
        trunk.rotation_mode = "QUATERNION"
        trunk.rotation_quaternion = delta.to_track_quat("Z", "Y")
        apply(trunk, WOOD)
    crown = mathutils.Vector((x + lean, y, .62 + height))
    for leaf_index in range(11):
        angle = math.tau * leaf_index / 11 + random.uniform(-.12, .12)
        length = random.uniform(.72, 1.03)
        width = random.uniform(.14, .21)
        vertices = [(0, 0, 0), (length * .38, width, -.03), (length, 0, -.18), (length * .38, -width, -.03)]
        mesh = bpy.data.meshes.new(f"PalmLeafMesh_{index}_{leaf_index}")
        mesh.from_pydata(vertices, [], [(0, 1, 2, 3)])
        leaf = bpy.data.objects.new(f"Palm_{index}_Leaf_{leaf_index}", mesh)
        bpy.context.collection.objects.link(leaf)
        leaf.location = crown
        leaf.rotation_euler = (random.uniform(-.18, .12), random.uniform(-.12, .12), angle)
        apply(leaf, LEAF_LIGHT if leaf_index % 3 == 0 else LEAF, False)


def limestone_column(name, location, radius, height):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=height, location=(location[0], location[1], location[2] + height / 2))
    column = bpy.context.object
    column.name = name
    column.scale.x *= random.uniform(.88, 1.08)
    column.scale.y *= random.uniform(.88, 1.08)
    apply(column, RUIN)


# Real scanned shoreline rock, aggressively reduced for browser delivery.
bpy.ops.import_scene.gltf(filepath=ROCK_SOURCE)
rock = next(obj for obj in bpy.context.scene.objects if obj.type == "MESH")
rock.name = "Golden Cove natural rock shelf"
modifier = rock.modifiers.new("Web decimation", "DECIMATE")
modifier.ratio = .055
bpy.context.view_layer.objects.active = rock
rock.select_set(True)
bpy.ops.object.modifier_apply(modifier=modifier.name)
rock.scale = (.085, .065, .28)
rock.location = (.05, .02, -.52)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# Irregular nested beach forms replace the previous cake-like cylinders.
irregular_disc("Golden Cove beach", .31, .31, 1.65, 1.24, .88, SAND)
irregular_disc("Golden Cove inner rise", .49, .19, 1.08, 1.18, .84, SAND, 64)

for args in [
    (0, -1.22, -.28, 1.58, .18),
    (1, .95, -.48, 1.42, -.14),
    (2, 1.28, .32, 1.25, -.11),
    (3, -.82, .52, 1.12, .12),
    (4, .25, .66, 1.02, -.08),
]:
    palm_tree(*args)

# Broken limestone ruin, deliberately asymmetrical.
limestone_column("Ruined arch west", (-.34, .08, .5), .16, .86)
limestone_column("Ruined arch east", (.22, .08, .5), .15, .66)
bpy.ops.mesh.primitive_cube_add(size=1, location=(-.06, .08, 1.25))
lintel = bpy.context.object
lintel.name = "Broken ruin lintel"
lintel.scale = (.48, .17, .13)
lintel.rotation_euler.y = -.08
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
apply(lintel, RUIN)

# Treasure chest and warm metal detail.
bpy.ops.mesh.primitive_cube_add(size=1, location=(-.64, -.28, .68))
chest = bpy.context.object
chest.name = "Golden Cove treasure chest"
chest.scale = (.34, .24, .2)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
apply(chest, CHEST, False)
for x in (-.82, -.46):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -.28, .69))
    band = bpy.context.object
    band.name = "Treasure chest metal band"
    band.scale = (.035, .255, .215)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    apply(band, GOLD, False)

# Join by material is left to glTF primitives; remove unused imported data and export.
bpy.ops.object.select_all(action="SELECT")
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=OUTPUT,
    export_format="GLB",
    use_selection=False,
    export_apply=True,
    export_yup=True,
    export_materials="EXPORT",
    export_colors=False,
    export_cameras=False,
    export_lights=False,
    export_animations=False,
)
print("GOLDEN_COVE_EXPORT=" + OUTPUT)
print("GOLDEN_COVE_BYTES=" + str(os.path.getsize(OUTPUT)))
