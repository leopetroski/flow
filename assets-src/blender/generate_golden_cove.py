"""Generate the original Golden Cove prototype and export a web-ready GLB."""

import math
import os
import random
import bpy

random.seed(42)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUTPUT = os.path.join(ROOT, "public", "models", "golden-cove.glb")


def material(name, color, metallic=0.0, roughness=0.75, emission=None):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    if emission:
        shader.inputs["Emission"].default_value = (*emission, 1)
        shader.inputs["Emission Strength"].default_value = 2.2
    return mat


STONE = material("Cliff Stone", (0.29, 0.25, 0.19), roughness=0.95)
STONE_LIGHT = material("Sunlit Stone", (0.48, 0.41, 0.28), roughness=0.9)
SAND = material("Golden Sand", (0.78, 0.53, 0.16), roughness=0.92)
GRASS = material("Dry Grass", (0.35, 0.39, 0.10), roughness=1.0)
WOOD = material("Old Wood", (0.22, 0.095, 0.035), roughness=0.85)
LEAF = material("Olive Canopy", (0.24, 0.38, 0.08), roughness=0.95)
LEAF_GOLD = material("Golden Canopy", (0.57, 0.46, 0.08), roughness=0.9)
GOLD = material("Treasure Gold", (0.95, 0.55, 0.06), metallic=0.75, roughness=0.24, emission=(0.32, 0.11, 0.01))
DARK_METAL = material("Dark Iron", (0.07, 0.075, 0.07), metallic=0.7, roughness=0.46)
CLOTH = material("Cove Banner", (0.55, 0.31, 0.04), roughness=0.8)


def apply(obj, mat):
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def cylinder(name, radius, depth, location, mat, vertices=12, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return apply(obj, mat)


def rock(name, location, scale, mat=STONE):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.rotation_euler = tuple(random.uniform(-0.35, 0.35) for _ in range(3))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return apply(obj, mat)


def tree(index, x, y, size=1.0, golden=False):
    cylinder(f"Tree_{index}_Trunk", .09 * size, .72 * size, (x, y, .58 * size), WOOD, 7)
    for part, offset in enumerate(((-.1, 0, 1.0), (.13, .03, 1.16), (0, -.11, 1.27))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.36 * size, location=(x + offset[0] * size, y + offset[1] * size, offset[2] * size))
        crown = bpy.context.object
        crown.name = f"Tree_{index}_Crown_{part}"
        crown.scale = (1.0, .86, .92)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        apply(crown, LEAF_GOLD if golden else LEAF)


def build_tower():
    cylinder("Watchtower_Base", .52, .28, (.25, .05, .48), STONE_LIGHT, 10)
    cylinder("Watchtower_Body", .39, 1.35, (.25, .05, 1.18), STONE_LIGHT, 9, (1, 1, 1.04))
    cylinder("Watchtower_Parapet", .49, .22, (.25, .05, 1.91), STONE, 9)
    for i in range(9):
        angle = i * math.tau / 9
        cylinder(f"Parapet_{i}", .09, .25, (.25 + math.cos(angle) * .43, .05 + math.sin(angle) * .43, 2.08), STONE_LIGHT, 7)
    cylinder("Flag_Pole", .025, 1.15, (.25, .05, 2.63), WOOD, 7)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(.55, .045, 2.82))
    flag = bpy.context.object
    flag.name = "Golden_Cove_Flag"
    flag.scale = (.32, .025, .2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    apply(flag, CLOTH)


def build_chest():
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-.75, .34, .66))
    chest = bpy.context.object
    chest.name = "Treasure_Chest"
    chest.scale = (.48, .32, .24)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    apply(chest, WOOD)
    for x in (-.97, -.53):
        cylinder("Chest_Band", .025, .36, (x, .34, .66), GOLD, 8)
        bpy.context.object.rotation_euler = (math.pi / 2, 0, 0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.35, location=(-.75, .34, .91))
    lid = bpy.context.object
    lid.name = "Treasure_Chest_Lid"
    lid.scale = (1.35, .9, .55)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    apply(lid, WOOD)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-.75, .035, .67))
    lock = bpy.context.object
    lock.name = "Chest_Golden_Lock"
    lock.scale = (.11, .035, .17)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    apply(lock, GOLD)


def build_island():
    cylinder("Golden_Cove_Cliff", 2.05, .86, (0, 0, -.22), STONE, 14, (1.18, .92, 1))
    cylinder("Golden_Cove_Rim", 1.98, .3, (0, 0, .35), STONE_LIGHT, 14, (1.16, .9, 1))
    cylinder("Golden_Cove_Terrain", 1.82, .22, (0, 0, .59), SAND, 14, (1.17, .89, 1))
    cylinder("Golden_Cove_Hill", .78, .38, (.35, .05, .77), GRASS, 11, (1.35, 1.05, 1))
    for i in range(20):
        angle = i * math.tau / 20 + random.uniform(-.08, .08)
        radius = random.uniform(1.65, 2.25)
        rock(f"Shore_Rock_{i}", (math.cos(angle) * radius, math.sin(angle) * radius * .77, random.uniform(.18, .48)), (random.uniform(.16, .38), random.uniform(.14, .32), random.uniform(.15, .38)), STONE_LIGHT if i % 3 else STONE)
    for i, (x, y, scale, golden) in enumerate(((-1.2, -.2, 1.1, False), (1.15, -.35, .95, True), (-.35, -1.05, .82, False), (1.35, .55, .72, True), (-1.4, .66, .7, False))):
        tree(i, x, y, scale, golden)
    build_tower()
    build_chest()


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
build_island()
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=OUTPUT,
    export_format="GLB",
    use_selection=False,
    export_apply=True,
    export_yup=True,
    export_materials="EXPORT",
    export_cameras=False,
    export_lights=False,
)
print(f"Exported {OUTPUT}")
