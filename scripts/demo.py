"""Small original helmet bust for offline import, shading and comparison checks."""
import bpy


def make_demo(path):
    def material(name, rgb, metal=0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        p = m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value = (*rgb, 1)
        p.inputs['Metallic'].default_value = metal
        p.inputs['Roughness'].default_value = .58
        return m

    shell = material('Shell', (.065, .38, .39), .35)
    visor = material('Visor', (.012, .028, .064), .32)
    trim = material('Trim', (.88, .39, .08), .62)
    eyes = material('Optics', (.26, .98, .87))

    def form(name, loc, scale, mat):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=28, location=loc)
        ob = bpy.context.object
        ob.name, ob.scale = name, scale
        ob.data.materials.append(mat)
        bpy.ops.object.shade_smooth()

    form('Helmet', (0, 0, 1.36), (.61, .52, .57), shell)
    form('Window', (0, -.295, 1.36), (.555, .31, .36), visor)
    form('Collar', (0, 0, .84), (.38, .35, .15), trim)
    form('Shoulders', (0, 0, .41), (.9, .405, .41), shell)
    form('Badge', (0, -.39, .45), (.13, .04, .13), trim)
    for side in (-1, 1):
        form('Lens', (.194*side, -.584, 1.37), (.054, .024, .102), eyes)
        form('Receiver', (.592*side, 0, 1.37), (.098, .193, .194), trim)
    form('Antenna', (.34, 0, 1.93), (.024, .024, .24), visor)
    form('Beacon', (.34, 0, 2.15), (.074, .074, .074), trim)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', export_animations=False)
