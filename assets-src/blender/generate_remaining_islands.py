"""Generate original Safe Harbor and Ember Peak GLB environments."""

import math
import os
import random
import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "public", "models")
random.seed(73)


def mat(name, color, metallic=0, roughness=.82, emission=None):
    value = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    value.diffuse_color = (*color, 1)
    value.use_nodes = True
    shader = value.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    if emission:
        shader.inputs["Emission"].default_value = (*emission, 1)
        shader.inputs["Emission Strength"].default_value = 2.8
    return value


M = {
    "cliff": mat("Coastal Granite", (.25, .31, .31), roughness=.95),
    "cliff_light": mat("Sunlit Granite", (.42, .48, .42), roughness=.92),
    "grass": mat("Safe Harbor Grass", (.22, .48, .105), roughness=.96),
    "sand": mat("Harbor Sand", (.72, .57, .29), roughness=.94),
    "wood": mat("Harbor Timber", (.28, .12, .035), roughness=.88),
    "leaf": mat("Lush Canopy", (.12, .41, .095), roughness=.95),
    "leaf_light": mat("Sunlit Canopy", (.33, .62, .12), roughness=.94),
    "stone": mat("Tower Limestone", (.58, .59, .49), roughness=.9),
    "green": mat("Safe Harbor Banner", (.18, .65, .21), roughness=.75),
    "obsidian": mat("Ember Obsidian", (.085, .06, .065), roughness=.82),
    "basalt": mat("Ember Basalt", (.19, .125, .12), roughness=.96),
    "ash": mat("Volcanic Ash", (.29, .16, .13), roughness=1),
    "lava": mat("Molten Lava", (1, .09, .01), roughness=.28, emission=(1, .025, .005)),
    "red": mat("Ember Banner", (.65, .08, .035), roughness=.75),
}


def clean():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def finish(obj, material, smooth=True):
    obj.data.materials.append(material)
    if smooth:
        for face in obj.data.polygons:
            face.use_smooth = True
    return obj


def cylinder(name, radius, depth, loc, material, vertices=12, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj, material)


def cube(name, loc, scale, material, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj, material, False)


def rock(name, loc, scale, material):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.rotation_euler = tuple(random.uniform(-.4, .4) for _ in range(3))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj, material)


def tree(i, x, y, size=1):
    cylinder(f"Palm_{i}_Trunk", .075 * size, .78 * size, (x, y, .72 * size), M["wood"], 7)
    for part, (dx, dy, z) in enumerate(((0, 0, 1.13), (.14, 0, 1.28), (-.11, .08, 1.24))):
        rock(f"Palm_{i}_Crown_{part}", (x + dx * size, y + dy * size, z * size), (.34 * size, .3 * size, .3 * size), M["leaf_light"] if part else M["leaf"])


def tower(prefix, material, banner):
    cylinder(f"{prefix}_Tower_Base", .51, .28, (.15, .03, .48), material, 10)
    cylinder(f"{prefix}_Tower", .39, 1.5, (.15, .03, 1.25), material, 9)
    cylinder(f"{prefix}_Parapet", .49, .2, (.15, .03, 2.02), M["cliff"], 9)
    for i in range(9):
        a = i * math.tau / 9
        cylinder(f"{prefix}_Crenel_{i}", .085, .25, (.15 + math.cos(a) * .43, .03 + math.sin(a) * .43, 2.17), material, 7)
    cylinder(f"{prefix}_Flagpole", .024, 1.1, (.15, .03, 2.72), M["wood"], 7)
    cube(f"{prefix}_Flag", (.45, .03, 2.9), (.31, .025, .19), banner)


def shoreline(material, count=22):
    for i in range(count):
        a = i * math.tau / count + random.uniform(-.1, .1)
        r = random.uniform(1.72, 2.28)
        rock(f"Shore_{i}", (math.cos(a) * r, math.sin(a) * r * .78, random.uniform(.12, .42)), (random.uniform(.15, .38), random.uniform(.14, .32), random.uniform(.15, .4)), material)


def safe_harbor():
    clean()
    cylinder("Safe_Harbor_Cliff", 2.04, .9, (0, 0, -.2), M["cliff"], 15, (1.18, .94, 1))
    cylinder("Safe_Harbor_Rim", 1.96, .28, (0, 0, .4), M["cliff_light"], 15, (1.16, .92, 1))
    cylinder("Safe_Harbor_Terrain", 1.8, .22, (0, 0, .64), M["grass"], 15, (1.17, .9, 1))
    cylinder("Safe_Harbor_Beach", .72, .1, (-1.25, .2, .79), M["sand"], 12, (1.5, .8, 1))
    shoreline(M["cliff_light"])
    for i, (x, y, size) in enumerate(((-1.1, -.35, 1.1), (.95, -.55, .92), (-.65, .75, .8), (1.25, .45, .72), (-1.45, .55, .68), (.65, .8, .62))):
        tree(i, x, y, size)
    tower("Safe", M["stone"], M["green"])
    for i in range(5):
        cube(f"Dock_{i}", (-1.7 - i * .28, -.42, .56), (.13, .62, .055), M["wood"])
    cube("Dock_Rail", (-2.23, -.95, .72), (.72, .035, .035), M["wood"])
    export("safe-harbor.glb")


def ember_peak():
    clean()
    cylinder("Ember_Cliff", 2.05, .92, (0, 0, -.2), M["obsidian"], 13, (1.17, .92, 1))
    cylinder("Ember_Rim", 1.95, .3, (0, 0, .41), M["basalt"], 13, (1.15, .9, 1))
    cylinder("Ember_Ash_Field", 1.78, .2, (0, 0, .66), M["ash"], 13, (1.16, .88, 1))
    shoreline(M["obsidian"], 25)
    bpy.ops.mesh.primitive_cone_add(vertices=11, radius1=1.2, radius2=.26, depth=2.05, location=(-.45, .1, 1.62))
    finish(bpy.context.object, M["obsidian"])
    bpy.ops.mesh.primitive_torus_add(major_segments=16, minor_segments=6, location=(-.45, .1, 2.66), major_radius=.27, minor_radius=.085)
    finish(bpy.context.object, M["lava"])
    for i, angle in enumerate((-.55, .1, .62)):
        cube(f"Lava_Flow_{i}", (-.35 + math.sin(angle) * .7, -.05 + math.cos(angle) * .62, 1.05), (.065, .55, .045), M["lava"], rotation=(0, .16, angle))
    tower("Ember", M["basalt"], M["red"])
    for i, (x, y, s) in enumerate(((1.15, -.55, .42), (-1.35, -.6, .5), (1.35, .42, .32), (-1.1, .8, .37))):
        rock(f"Obsidian_Spire_{i}", (x, y, .85), (s, s * .72, s * 1.8), M["obsidian"])
    export("ember-peak.glb")


def export(filename):
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, filename), export_format="GLB", export_apply=True, export_yup=True, export_materials="EXPORT", export_cameras=False, export_lights=False)
    print(f"Exported {filename}")


safe_harbor()
ember_peak()
