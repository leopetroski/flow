"""Generate the original Treasure Hunter captain ship and export it as GLB."""

import math
import os
import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUTPUT = os.path.join(ROOT, "public", "models", "captain-ship.glb")


def mat(name, color, metallic=0.0, roughness=.75, emission=None):
    value = bpy.data.materials.new(name)
    value.diffuse_color = (*color, 1)
    value.use_nodes = True
    shader = value.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    if emission:
        shader.inputs["Emission"].default_value = (*emission, 1)
        shader.inputs["Emission Strength"].default_value = 2.5
    return value


HULL = mat("Weathered Mahogany", (.19, .055, .018), roughness=.86)
WOOD = mat("Sunlit Deck", (.39, .18, .055), roughness=.82)
ROPE = mat("Sail Rope", (.28, .17, .07), roughness=1)
SAIL = mat("Black Expedition Sail", (.025, .035, .037), roughness=.92)
GOLD = mat("Captain Brass", (.83, .45, .08), metallic=.75, roughness=.3)
LIGHT = mat("Lantern Glow", (1, .42, .05), roughness=.22, emission=(1, .16, .01))
IRON = mat("Cannon Iron", (.04, .045, .045), metallic=.75, roughness=.48)


def finish(obj, material, smooth=True):
    obj.data.materials.append(material)
    if smooth and hasattr(obj.data, "polygons"):
        for face in obj.data.polygons:
            face.use_smooth = True
    return obj


def cube(name, location, scale, material, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj, material, False)


def cylinder(name, location, radius, depth, material, rotation=(0, 0, 0), vertices=10):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    return finish(obj, material)


def build_hull():
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=(0, 0, .18))
    hull = bpy.context.object
    hull.name = "Captain_Ship_Hull"
    hull.scale = (1.72, .56, .47)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    finish(hull, HULL)
    cube("Main_Deck", (0, 0, .48), (1.32, .43, .08), WOOD)
    cube("Raised_Stern", (-1.05, 0, .72), (.46, .42, .26), HULL)
    cube("Stern_Deck", (-1.05, 0, .99), (.48, .44, .06), WOOD)
    cube("Bow_Sprit", (1.68, 0, .72), (.82, .045, .045), WOOD, rotation=(0, -.18, 0))
    for side in (-1, 1):
        for x in (-1.15, -.55, .05, .65, 1.15):
            cylinder(f"Rail_Post_{side}_{x}", (x, side * .46, .78), .025, .42, GOLD, vertices=7)
        cube(f"Rail_{side}", (0, side * .46, .96), (1.35, .025, .025), GOLD)
    for side in (-1, 1):
        for x in (-.55, .15, .8):
            cylinder(f"Cannon_{side}_{x}", (x, side * .53, .62), .065, .34, IRON, rotation=(math.pi / 2, 0, 0), vertices=10)


def build_mast(name, x, height, sail_width):
    cylinder(f"{name}_Mast", (x, 0, 1.02 + height / 2), .045, height, WOOD, vertices=9)
    cube(f"{name}_Yard", (x, 0, 1.15 + height * .68), (.035, sail_width * .64, .035), WOOD)
    cube(f"{name}_Sail", (x + .03, 0, 1.03 + height * .48), (.025, sail_width * .55, height * .29), SAIL, rotation=(0, -.06, 0))
    for side in (-1, 1):
        cylinder(f"{name}_Rope_{side}", (x - .23, side * sail_width * .34, 1.26 + height * .25), .011, height * .84, ROPE, rotation=(0, side * .2, side * .18), vertices=6)


def build_details():
    build_mast("Main", -.05, 2.55, 1.45)
    build_mast("Fore", .84, 1.9, 1.05)
    cube("Captain_Flag", (-.05, .2, 3.53), (.015, .37, .2), SAIL)
    for side in (-1, 1):
        cylinder(f"Lantern_{side}", (-1.45, side * .35, .98), .075, .18, GOLD, vertices=8)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=.055, location=(-1.45, side * .35, .98))
        finish(bpy.context.object, LIGHT)
    cylinder("Wheel", (-.82, 0, 1.18), .28, .045, GOLD, rotation=(math.pi / 2, 0, 0), vertices=12)


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
build_hull()
build_details()
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUTPUT, export_format="GLB", export_apply=True, export_yup=True, export_materials="EXPORT", export_cameras=False, export_lights=False)
print(f"Exported {OUTPUT}")
