import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND_OUT = os.path.join(SCRIPT_DIR, "mechanical_watch.blend")
TOTAL_FRAMES = 120
FPS = 30


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_empty(name, col, parent=None, location=(0, 0, 0)):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_size = 0.25
    emp.empty_display_type = "PLAIN_AXES"
    emp.location = location
    link_to_collection(emp, col)
    if parent is not None:
        emp.parent = parent
    return emp


def mesh_object_from_bmesh(name, bm, col, material=None, parent=None, location=(0, 0, 0),
                           rotation=(0, 0, 0), smooth=True, auto_bevel=0.0, bevel_segs=2):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    if smooth:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    link_to_collection(obj, col)
    if material is not None:
        obj.data.materials.append(material)
    if parent is not None:
        obj.parent = parent

    if auto_bevel > 0.0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = auto_bevel
        mod.segments = bevel_segs
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(32.0)
        mod.use_clamp_overlap = True

    return obj


def set_key(obj, data_path, frame, value, interp="BEZIER"):
    setattr(obj, data_path, value)
    obj.keyframe_insert(data_path=data_path, frame=frame)
    if obj.animation_data and obj.animation_data.action:
        act = obj.animation_data.action
        # Blender 5.x layered actions compatibility
        fcurves = []
        if hasattr(act, "fcurves"):
            fcurves = list(act.fcurves)
        elif hasattr(act, "layers"):
            for layer in act.layers:
                for strip in layer.strips:
                    if hasattr(strip, "channelbags"):
                        for bag in strip.channelbags:
                            fcurves.extend(bag.fcurves)
        for fc in fcurves:
            if fc.data_path == data_path:
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - frame) < 0.01:
                        kp.interpolation = interp


# ---------------------------------------------------------------------------
# Procedural luxury horology materials
# ---------------------------------------------------------------------------
def build_materials():
    mats = {}

    def new_mat(name):
        m = bpy.data.materials.new(name)
        if not m.use_nodes:
            m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (600, 0)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (220, 0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf, out

    def set_inp(bsdf, name, val):
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = val

    def add_brush(nt, bsdf, base_rough, rough_span, scale_vec, bump_strength=0.04,
                  radial=False, wave=False, wave_scale=18.0):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.location = (-850, 0)
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.location = (-650, 0)
        mp.inputs["Scale"].default_value = scale_vec
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

        if radial:
            # Radial swirl / circular brushing via length of XY + tiny angle ripple
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            sep.location = (-460, 120)
            nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
            comb = nt.nodes.new("ShaderNodeCombineXYZ")
            comb.location = (-320, 120)
            nt.links.new(sep.outputs["X"], comb.inputs["X"])
            nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
            len_node = nt.nodes.new("ShaderNodeVectorMath")
            len_node.operation = "LENGTH"
            len_node.location = (-180, 120)
            nt.links.new(comb.outputs["Vector"], len_node.inputs[0])

            tex = nt.nodes.new("ShaderNodeTexWave")
            tex.location = (-20, 60)
            tex.wave_type = "RINGS"
            tex.rings_direction = "Z"
            tex.inputs["Scale"].default_value = wave_scale
            tex.inputs["Distortion"].default_value = 0.8
            tex.inputs["Detail"].default_value = 6.0
            nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
            src = tex.outputs["Fac"]
        elif wave:
            # Côtes de Genève crisp parallel stripe wave
            tex = nt.nodes.new("ShaderNodeTexWave")
            tex.location = (-280, 0)
            tex.wave_type = "BANDS"
            tex.bands_direction = "X"
            tex.wave_profile = "SIN"
            tex.inputs["Scale"].default_value = wave_scale
            tex.inputs["Distortion"].default_value = 0.35
            tex.inputs["Detail"].default_value = 4.0
            tex.inputs["Detail Roughness"].default_value = 0.45
            nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
            src = tex.outputs["Fac"]
        else:
            tex = nt.nodes.new("ShaderNodeTexNoise")
            tex.location = (-280, 0)
            tex.inputs["Scale"].default_value = 45.0
            tex.inputs["Detail"].default_value = 8.0
            tex.inputs["Roughness"].default_value = 0.6
            nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
            src = tex.outputs["Fac"]

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.location = (-40, -140)
        mr.inputs["To Min"].default_value = max(0.02, base_rough - rough_span)
        mr.inputs["To Max"].default_value = min(0.95, base_rough + rough_span)
        nt.links.new(src, mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.location = (20, -280)
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.008
        nt.links.new(src, bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 1. Polished 18k Rose Gold
    m, nt, bsdf, _ = new_mat("RoseGold_Polished")
    set_inp(bsdf, "Base Color", (0.88, 0.58, 0.39, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Roughness", 0.065)
    mats["rose_polished"] = m

    # 2. Brushed 18k Rose Gold
    m, nt, bsdf, _ = new_mat("RoseGold_Brushed")
    set_inp(bsdf, "Base Color", (0.82, 0.53, 0.35, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Anisotropic", 0.58)
    add_brush(nt, bsdf, 0.21, 0.08, (1.0, 1.0, 1.0), bump_strength=0.045, radial=True, wave_scale=46.0)
    mats["rose_brushed"] = m

    # 3. Linear Satin Brushed Titanium / Steel (case & lugs)
    m, nt, bsdf, _ = new_mat("Steel_Brushed")
    set_inp(bsdf, "Base Color", (0.58, 0.61, 0.66, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Anisotropic", 0.65)
    add_brush(nt, bsdf, 0.24, 0.09, (2.0, 52.0, 52.0), bump_strength=0.055)
    mats["steel_brushed"] = m

    # 4. Mirror Polished Steel (pinions, ball bearings, chamfers)
    m, nt, bsdf, _ = new_mat("Steel_Polished")
    set_inp(bsdf, "Base Color", (0.76, 0.79, 0.84, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Roughness", 0.06)
    mats["steel_polished"] = m

    # 5. Dark Rhodium / Gunmetal Mainplate (rich deep anthracite!)
    m, nt, bsdf, _ = new_mat("Rhodium_Dark")
    set_inp(bsdf, "Base Color", (0.065, 0.072, 0.088, 1.0))
    set_inp(bsdf, "Metallic", 0.92)
    set_inp(bsdf, "Anisotropic", 0.48)
    add_brush(nt, bsdf, 0.30, 0.09, (1.0, 1.0, 1.0), bump_strength=0.065, radial=True, wave_scale=34.0)
    mats["rhodium_dark"] = m

    # 6. Côtes de Genève Rhodium Bridges (crisp shimmering Swiss stripes)
    m, nt, bsdf, _ = new_mat("Cotes_De_Geneve")
    set_inp(bsdf, "Base Color", (0.58, 0.62, 0.68, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Anisotropic", 0.58)
    add_brush(nt, bsdf, 0.22, 0.12, (1.0, 1.0, 1.0), bump_strength=0.11, wave=True, wave_scale=22.0)
    mats["cotes_geneve"] = m

    # 7. Warm Yellow Brass / Gold Gears
    m, nt, bsdf, _ = new_mat("Brass_Gear")
    set_inp(bsdf, "Base Color", (0.85, 0.64, 0.24, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Anisotropic", 0.55)
    add_brush(nt, bsdf, 0.20, 0.065, (1.0, 1.0, 1.0), bump_strength=0.042, radial=True, wave_scale=56.0)
    mats["brass_gear"] = m

    # 8. Heat-Blued Steel (screws, seconds hand, hairspring)
    m, nt, bsdf, _ = new_mat("Blued_Steel")
    set_inp(bsdf, "Base Color", (0.045, 0.22, 0.88, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Roughness", 0.085)
    set_inp(bsdf, "Coat Weight", 0.50)
    set_inp(bsdf, "Coat Roughness", 0.04)
    mats["blued_steel"] = m

    # 9. Deep Piano-Obsidian Dial / Chapter Ring
    m, nt, bsdf, _ = new_mat("Dial_Obsidian")
    set_inp(bsdf, "Base Color", (0.012, 0.014, 0.018, 1.0))
    set_inp(bsdf, "Metallic", 0.16)
    set_inp(bsdf, "Roughness", 0.42)
    set_inp(bsdf, "Coat Weight", 0.12)
    set_inp(bsdf, "Coat Roughness", 0.22)
    mats["dial_obsidian"] = m

    # 10. Synthetic Ruby Jewel (deep glowing crimson crystal)
    m, nt, bsdf, _ = new_mat("Ruby_Jewel")
    set_inp(bsdf, "Base Color", (0.90, 0.03, 0.18, 1.0))
    set_inp(bsdf, "Metallic", 0.0)
    set_inp(bsdf, "Roughness", 0.03)
    set_inp(bsdf, "IOR", 1.77)
    set_inp(bsdf, "Transmission Weight", 0.90)
    set_inp(bsdf, "Emission Color", (0.90, 0.03, 0.16, 1.0))
    set_inp(bsdf, "Emission Strength", 0.34)
    mats["ruby"] = m

    # 11. Subtle Super-LumiNova Ivory Inlay
    m, nt, bsdf, _ = new_mat("Lume_Ivory")
    set_inp(bsdf, "Base Color", (0.93, 0.91, 0.85, 1.0))
    set_inp(bsdf, "Roughness", 0.55)
    set_inp(bsdf, "Emission Color", (0.84, 0.91, 1.0, 1.0))
    set_inp(bsdf, "Emission Strength", 0.18)
    mats["lume"] = m

    # 12. Optical AR Sapphire Crystal — ZERO opaque white TIR glare at any angle!
    m, nt, bsdf, out = new_mat("Sapphire_Crystal")
    for lk in list(out.inputs["Surface"].links):
        nt.links.remove(lk)
    nt.nodes.remove(bsdf)

    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.location = (80, 120)
    trans.inputs["Color"].default_value = (0.97, 0.985, 1.0, 1.0)

    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.location = (80, -80)
    # Subtle anti-reflective sapphire blue-cyan sheen
    gloss.inputs["Color"].default_value = (0.64, 0.82, 1.0, 1.0)
    gloss.inputs["Roughness"].default_value = 0.038

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.location = (-360, 0)
    lw.inputs["Blend"].default_value = 0.22

    # Keep front reflections whisper-clear (0.025) and rim edge crisp AR sapphire blue (0.28)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.location = (-140, 0)
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.025
    mr.inputs["To Max"].default_value = 0.34
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])

    # Slightly brighten glass rim at sharp grazing angles without ever turning solid white
    pow_n = nt.nodes.new("ShaderNodeMath")
    pow_n.operation = "POWER"
    pow_n.location = (-260, -140)
    pow_n.inputs[1].default_value = 2.6
    nt.links.new(lw.outputs["Facing"], pow_n.inputs[0])

    mr_pow = nt.nodes.new("ShaderNodeMapRange")
    mr_pow.location = (-80, -160)
    mr_pow.inputs["To Min"].default_value = 0.014
    mr_pow.inputs["To Max"].default_value = 0.24
    nt.links.new(pow_n.outputs["Value"], mr_pow.inputs["Value"])

    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.location = (340, 40)
    nt.links.new(mr_pow.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["sapphire"] = m

    return mats


# ---------------------------------------------------------------------------
# Procedural precision horology geometry builders
# ---------------------------------------------------------------------------
def create_revolved_profile(name, profile_rz, segments, col, mat, parent, location=(0, 0, 0),
                            closed_loop=True, smooth=True, auto_bevel=0.014, bevel_segs=2):
    """Revolve a list of (radius, z) coordinates around Z axis with crisp machined edge split."""
    bm = bmesh.new()
    rings = []
    for r, z in profile_rz:
        ring = []
        for s in range(segments):
            ang = 2.0 * math.pi * s / segments
            ring.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), z)))
        rings.append(ring)

    n_prof = len(rings)
    limit = n_prof if closed_loop else n_prof - 1
    for i in range(limit):
        r0 = rings[i]
        r1 = rings[(i + 1) % n_prof]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    obj = mesh_object_from_bmesh(name, bm, col, mat, parent, location=location,
                                 smooth=smooth, auto_bevel=auto_bevel, bevel_segs=bevel_segs)
    if auto_bevel > 0.0:
        es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
        es.split_angle = math.radians(38.0)
    return obj


def create_dome_disc(name, r_outer, z_base, thickness, dome_height, radial_segs, ring_segs,
                     col, mat, parent, location=(0, 0, 0)):
    """Solid domed circular sapphire crystal with crisp chamfered edge."""
    bm = bmesh.new()

    top_center = bm.verts.new((0.0, 0.0, z_base + thickness + dome_height))
    bot_center = bm.verts.new((0.0, 0.0, z_base))

    top_rings = []
    bot_rings = []
    for i in range(1, ring_segs + 1):
        t = i / ring_segs
        r = r_outer * t
        # Smooth spherical-like crown curve dropping to 0 at edge
        dz = dome_height * (1.0 - t * t)
        zt = z_base + thickness + dz
        zb = z_base + 0.35 * dz
        tr = []
        br = []
        for s in range(radial_segs):
            ang = 2.0 * math.pi * s / radial_segs
            ca, sa = math.cos(ang), math.sin(ang)
            tr.append(bm.verts.new((r * ca, r * sa, zt)))
            br.append(bm.verts.new((r * ca, r * sa, zb)))
        top_rings.append(tr)
        bot_rings.append(br)

    # Caps
    for s in range(radial_segs):
        sn = (s + 1) % radial_segs
        bm.faces.new((top_center, top_rings[0][s], top_rings[0][sn]))
        bm.faces.new((bot_center, bot_rings[0][sn], bot_rings[0][s]))

    # Concentric quads
    for i in range(ring_segs - 1):
        for s in range(radial_segs):
            sn = (s + 1) % radial_segs
            bm.faces.new((top_rings[i][s], top_rings[i + 1][s], top_rings[i + 1][sn], top_rings[i][sn]))
            bm.faces.new((bot_rings[i][s], bot_rings[i][sn], bot_rings[i + 1][sn], bot_rings[i + 1][s]))

    # Rim wall
    for s in range(radial_segs):
        sn = (s + 1) % radial_segs
        bm.faces.new((top_rings[-1][s], bot_rings[-1][s], bot_rings[-1][sn], top_rings[-1][sn]))

    return mesh_object_from_bmesh(name, bm, col, mat, parent, location=location, smooth=True)


def create_spoked_gear(name, n_teeth, module, thickness, hub_r, rim_r, n_spokes, spoke_w,
                       col, mat, parent, location=(0, 0, 0), rotation=(0, 0, 0),
                       escape_style=False, bevel_w=0.004, solid=False):
    """Build a crisp watch gear with realistic trapezoidal/club teeth and spoked cutouts."""
    bm = bmesh.new()
    rp = 0.5 * module * n_teeth
    if escape_style:
        ra = rp + module * 2.1
        rd = rp - module * 1.15
    else:
        ra = rp + module * 0.92
        rd = rp - module * 1.12

    pts_per_tooth = 4
    total_pts = n_teeth * pts_per_tooth
    outer_pts = []
    pitch_step = 2.0 * math.pi / n_teeth

    for i in range(n_teeth):
        a0 = i * pitch_step
        if escape_style:
            # Swiss club-tooth profile angled forward
            ang_list = [
                (rd, a0 + pitch_step * 0.05),
                (rp, a0 + pitch_step * 0.14),
                (ra, a0 + pitch_step * 0.34),
                (ra - module * 0.25, a0 + pitch_step * 0.44),
            ]
        else:
            ang_list = [
                (rd, a0 + pitch_step * 0.08),
                (ra, a0 + pitch_step * 0.26),
                (ra, a0 + pitch_step * 0.49),
                (rd, a0 + pitch_step * 0.67),
            ]
        for rad, ang in ang_list:
            outer_pts.append((rad * math.cos(ang), rad * math.sin(ang)))

    hz = thickness * 0.5
    top_out = [bm.verts.new((x, y, hz)) for x, y in outer_pts]
    bot_out = [bm.verts.new((x, y, -hz)) for x, y in outer_pts]

    if solid or rim_r <= hub_r + 0.04:
        # Solid disc face (barrel / ratchet wheel)
        top_c = bm.verts.new((0.0, 0.0, hz))
        bot_c = bm.verts.new((0.0, 0.0, -hz))
        for k in range(total_pts):
            kn = (k + 1) % total_pts
            bm.faces.new((top_out[k], bot_out[k], bot_out[kn], top_out[kn]))
            bm.faces.new((top_c, top_out[k], top_out[kn]))
            bm.faces.new((bot_c, bot_out[kn], bot_out[k]))
    else:
        # Outer rim ring + inner hub + radial beveled spokes
        top_in = []
        bot_in = []
        for k in range(total_pts):
            ang = 2.0 * math.pi * k / total_pts
            # match angular index roughly
            ox, oy = outer_pts[k]
            ang = math.atan2(oy, ox)
            top_in.append(bm.verts.new((rim_r * math.cos(ang), rim_r * math.sin(ang), hz)))
            bot_in.append(bm.verts.new((rim_r * math.cos(ang), rim_r * math.sin(ang), -hz)))

        for k in range(total_pts):
            kn = (k + 1) % total_pts
            bm.faces.new((top_out[k], bot_out[k], bot_out[kn], top_out[kn]))
            bm.faces.new((top_in[k], top_in[kn], bot_in[kn], bot_in[k]))
            bm.faces.new((top_in[k], top_out[k], top_out[kn], top_in[kn]))
            bm.faces.new((bot_in[k], bot_in[kn], bot_out[kn], bot_out[k]))

        # Hub cylinder
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=32,
            radius1=hub_r,
            radius2=hub_r,
            depth=thickness * 1.15,
        )

        # Radial spokes joining hub to rim
        span = max(0.05, rim_r - hub_r * 0.5 + 0.025)
        r_mid = (rim_r + hub_r * 0.5) * 0.5
        for s in range(n_spokes):
            ang = 2.0 * math.pi * s / n_spokes
            mat_sp = (
                Matrix.Rotation(ang, 4, "Z")
                @ Matrix.Translation((r_mid, 0.0, 0.0))
                @ Matrix.Diagonal((span, spoke_w, thickness * 0.88, 1.0))
            )
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_sp)

    gear = mesh_object_from_bmesh(name, bm, col, mat, parent, location=location,
                                  rotation=rotation, smooth=False, auto_bevel=bevel_w, bevel_segs=2)
    return gear


def create_ruby_chaton(name, radius, col, mats, parent, location=(0, 0, 0), height=0.045):
    """Build a gold chaton bezel ring + recessed glowing crimson ruby jewel."""
    chaton = create_revolved_profile(
        f"{name}_Chaton",
        [
            (radius * 0.88, -height * 0.45),
            (radius * 1.24, -height * 0.45),
            (radius * 1.32, height * 0.15),
            (radius * 1.08, height * 0.52),
            (radius * 0.82, height * 0.52),
            (radius * 0.78, height * 0.10),
        ],
        28, col, mats["rose_polished"], parent, location=location, smooth=True
    )
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=28,
        radius1=radius * 0.90, radius2=radius * 0.82, depth=height * 0.95
    )
    mesh_object_from_bmesh(f"{name}_Ruby", bm, col, mats["ruby"], chaton,
                           location=(0, 0, height * 0.08), smooth=True, auto_bevel=0.008)
    return chaton


def create_blued_screw(name, radius, col, mats, parent, location=(0, 0, 0), angle=0.4):
    """Slotted heat-blued watchmaker screw."""
    bm = bmesh.new()
    h = radius * 0.70
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=24,
        radius1=radius, radius2=radius * 0.94, depth=h
    )
    # Recessed visual slot lip via raised flanking D-caps
    slot_w = radius * 0.24
    cap_h = radius * 0.18
    for side in (-1, 1):
        mat_s = Matrix.Translation((0.0, side * (slot_w * 0.5 + radius * 0.36), h * 0.5 + cap_h * 0.35)) @ Matrix.Diagonal((radius * 1.55, radius * 0.62, cap_h, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_s)
    return mesh_object_from_bmesh(
        name, bm, col, mats["blued_steel"], parent,
        location=location, rotation=(0, 0, angle), smooth=True, auto_bevel=radius * 0.07, bevel_segs=2
    )


def create_dauphine_hand(name, length, tail, width, ridge_h, col, mat, lume_mat, parent,
                         location=(0, 0, 0), angle=0.0, has_lume=True):
    """Faceted 3D Dauphine watch hand with crisp central ridge and cylindrical collar."""
    bm = bmesh.new()
    # Diamond cross section at base, wide peak, tip, and tail
    v_tip = bm.verts.new((length, 0.0, 0.004))
    v_tail = bm.verts.new((-tail, 0.0, 0.004))
    w_pt = length * 0.14
    v_wl_t = bm.verts.new((w_pt, width * 0.5, 0.0))
    v_wr_t = bm.verts.new((w_pt, -width * 0.5, 0.0))
    v_top = bm.verts.new((w_pt * 0.6, 0.0, ridge_h))
    v_bot = bm.verts.new((w_pt * 0.6, 0.0, -ridge_h * 0.45))

    bm.faces.new((v_top, v_wl_t, v_tip))
    bm.faces.new((v_top, v_tip, v_wr_t))
    bm.faces.new((v_top, v_tail, v_wl_t))
    bm.faces.new((v_top, v_wr_t, v_tail))

    bm.faces.new((v_bot, v_tip, v_wl_t))
    bm.faces.new((v_bot, v_wr_t, v_tip))
    bm.faces.new((v_bot, v_wl_t, v_tail))
    bm.faces.new((v_bot, v_tail, v_wr_t))

    hand = mesh_object_from_bmesh(name, bm, col, mat, parent, location=location,
                                  rotation=(0, 0, angle), smooth=False, auto_bevel=0.003, bevel_segs=2)

    # Central boss hub
    bm_h = bmesh.new()
    bmesh.ops.create_cone(
        bm_h, cap_ends=True, cap_tris=False, segments=28,
        radius1=width * 0.72, radius2=width * 0.68, depth=0.06
    )
    mesh_object_from_bmesh(f"{name}_Hub", bm_h, col, mat, hand, location=(0, 0, -0.01),
                           smooth=True, auto_bevel=0.005)

    # Subtle inlaid lume strip
    if has_lume:
        bm_l = bmesh.new()
        l_start = length * 0.28
        l_end = length * 0.76
        l_mid = (l_start + l_end) * 0.5
        mat_l = Matrix.Translation((l_mid, 0.0, ridge_h * 0.52)) @ Matrix.Diagonal((l_end - l_start, width * 0.16, 0.010, 1.0))
        bmesh.ops.create_cube(bm_l, size=1.0, matrix=mat_l)
        mesh_object_from_bmesh(f"{name}_Lume", bm_l, col, lume_mat, hand, smooth=False)

    return hand


def create_seconds_hand(name, length, tail, col, mat, parent, location=(0, 0, 0), angle=0.0):
    bm = bmesh.new()
    # Tapered slender needle + tail bar
    mat_n = Matrix.Translation(((length - tail) * 0.5, 0.0, 0.0)) @ Matrix.Diagonal((length + tail, 0.022, 0.014, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat_n)
    # Circular tail counterweight ring
    r_c = 0.075
    n_seg = 24
    ring_x = -tail * 0.85
    bm_r = bmesh.new()
    for i in range(n_seg):
        a0 = 2.0 * math.pi * i / n_seg
        a1 = 2.0 * math.pi * (i + 1) / n_seg
        pts = [
            (ring_x + (r_c - 0.016) * math.cos(a0), (r_c - 0.016) * math.sin(a0)),
            (ring_x + r_c * math.cos(a0), r_c * math.sin(a0)),
            (ring_x + r_c * math.cos(a1), r_c * math.sin(a1)),
            (ring_x + (r_c - 0.016) * math.cos(a1), (r_c - 0.016) * math.sin(a1)),
        ]
        top = [bm_r.verts.new((x, y, 0.008)) for x, y in pts]
        bot = [bm_r.verts.new((x, y, -0.008)) for x, y in pts]
        bm_r.faces.new(top)
        bm_r.faces.new(list(reversed(bot)))
        for k in range(4):
            kn = (k + 1) % 4
            bm_r.faces.new((top[k], bot[k], bot[kn], top[kn]))
    bmesh.ops.remove_doubles(bm_r, verts=bm_r.verts, dist=1e-5)

    sec = mesh_object_from_bmesh(name, bm, col, mat, parent, location=location,
                                 rotation=(0, 0, angle), smooth=False, auto_bevel=0.002)
    mesh_object_from_bmesh(f"{name}_Counter", bm_r, col, mat, sec, smooth=True, auto_bevel=0.002)

    bm_cap = bmesh.new()
    bmesh.ops.create_cone(bm_cap, cap_ends=True, segments=24, radius1=0.056, radius2=0.048, depth=0.045)
    mesh_object_from_bmesh(f"{name}_Cap", bm_cap, col, mat, sec, location=(0, 0, 0.008),
                           smooth=True, auto_bevel=0.006)
    return sec


def create_hairspring(name, r_inner, r_outer, turns, col, mat, parent, location=(0, 0, 0)):
    """Real 3D Archimedean spiral balance hairspring curve."""
    curve_data = bpy.data.curves.new(name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.0052
    curve_data.bevel_resolution = 2
    curve_data.resolution_u = 6

    spline = curve_data.splines.new("POLY")
    steps = turns * 36
    spline.points.add(steps)
    for i in range(steps + 1):
        t = i / steps
        ang = t * turns * 2.0 * math.pi
        r = r_inner + (r_outer - r_inner) * t
        spline.points[i].co = (r * math.cos(ang), r * math.sin(ang), 0.0, 1.0)

    obj = bpy.data.objects.new(name, curve_data)
    obj.location = location
    link_to_collection(obj, col)
    obj.data.materials.append(mat)
    obj.parent = parent
    return obj


def create_arc_plate(name, r_in, r_out, a_start, a_end, z_bot, z_top, segs, col, mat, parent,
                     location=(0, 0, 0), bevel_w=0.010, bevel_segs=3):
    """Smooth extruded circular sector / bridge plate."""
    bm = bmesh.new()
    top_in, top_out, bot_in, bot_out = [], [], [], []
    for i in range(segs + 1):
        t = i / segs
        ang = a_start + (a_end - a_start) * t
        ca, sa = math.cos(ang), math.sin(ang)
        top_in.append(bm.verts.new((r_in * ca, r_in * sa, z_top)))
        top_out.append(bm.verts.new((r_out * ca, r_out * sa, z_top)))
        bot_in.append(bm.verts.new((r_in * ca, r_in * sa, z_bot)))
        bot_out.append(bm.verts.new((r_out * ca, r_out * sa, z_bot)))

    for i in range(segs):
        bm.faces.new((top_in[i], top_out[i], top_out[i + 1], top_in[i + 1]))
        bm.faces.new((bot_in[i], bot_in[i + 1], bot_out[i + 1], bot_out[i]))
        bm.faces.new((top_out[i], bot_out[i], bot_out[i + 1], top_out[i + 1]))
        bm.faces.new((top_in[i], top_in[i + 1], bot_in[i + 1], bot_in[i]))

    # End caps
    bm.faces.new((top_in[0], bot_in[0], bot_out[0], top_out[0]))
    bm.faces.new((top_in[-1], top_out[-1], bot_out[-1], bot_in[-1]))

    return mesh_object_from_bmesh(name, bm, col, mat, parent, location=location,
                                  smooth=True, auto_bevel=bevel_w, bevel_segs=bevel_segs)


def create_curved_lug(name, y_sign, x_sign, col, mat, parent):
    """Ergonomic downward-curved tapered watch lug with clean bevels."""
    bm = bmesh.new()
    # 5 cross sections curving slightly down in -Z while tapering outward in Y
    sections = [
        (0.00, 1.72, 0.24, -0.30, 0.24),
        (0.02, 2.02, 0.22, -0.33, 0.16),
        (0.05, 2.34, 0.19, -0.39, 0.04),
        (0.07, 2.60, 0.16, -0.49, -0.10),
        (0.08, 2.74, 0.135, -0.57, -0.24),
    ]
    x_center_base = 0.90
    rings = []
    for dx_pull, y_pos, half_w, z_bot, z_top in sections:
        xc = x_sign * (x_center_base - dx_pull)
        yp = y_sign * y_pos
        # Octagonal chamfered cross section per slice
        ch = 0.032
        ring_local = [
            (xc - half_w + ch, yp, z_top),
            (xc + half_w - ch, yp, z_top),
            (xc + half_w, yp, z_top - ch),
            (xc + half_w, yp, z_bot + ch),
            (xc + half_w - ch, yp, z_bot),
            (xc - half_w + ch, yp, z_bot),
            (xc - half_w, yp, z_bot + ch),
            (xc - half_w, yp, z_top - ch),
        ]
        rings.append([bm.verts.new(p) for p in ring_local])

    n_p = len(rings[0])
    for i in range(len(rings) - 1):
        for s in range(n_p):
            sn = (s + 1) % n_p
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])

    return mesh_object_from_bmesh(name, bm, col, mat, parent, smooth=True, auto_bevel=0.014, bevel_segs=2)


# ---------------------------------------------------------------------------
# Build full watch hierarchy
# ---------------------------------------------------------------------------
def build_watch():
    clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS

    mats = build_materials()
    col_watch = get_or_create_collection("Watch")
    col_studio = get_or_create_collection("Studio")

    root = make_empty("WatchRoot", col_watch)

    # Layer anchors (all at origin when assembled; animated along Z / X)
    layers = {}
    layer_names = [
        "Crystal_Top",
        "Bezel",
        "Hands",
        "Dial",
        "Escapement",
        "Gears",
        "Mainplate",
        "Case",
        "Crown",
        "Bridges",
        "Rotor",
        "Caseback",
        "Crystal_Back",
    ]
    for ln in layer_names:
        layers[ln] = make_empty(f"Layer_{ln}", col_watch, parent=root)

    # 1. Top Domed Sapphire Crystal
    create_dome_disc(
        "Sapphire_Crystal_Top",
        r_outer=1.68, z_base=0.43, thickness=0.055, dome_height=0.115,
        radial_segs=72, ring_segs=10,
        col=col_watch, mat=mats["sapphire"], parent=layers["Crystal_Top"]
    )

    # 2. Stepped Rose-Gold Bezel
    create_revolved_profile(
        "Bezel_RoseGold",
        [
            (1.65, 0.28),
            (2.00, 0.28),
            (2.03, 0.34),
            (1.94, 0.445),
            (1.76, 0.470),
            (1.66, 0.460),
            (1.64, 0.39),
        ],
        84, col_watch, mats["rose_brushed"], layers["Bezel"], smooth=True
    )
    # Mirror-polished inner bezel flange lip
    create_revolved_profile(
        "Bezel_Lip_Polished",
        [
            (1.655, 0.42),
            (1.745, 0.468),
            (1.735, 0.478),
            (1.645, 0.448),
        ],
        84, col_watch, mats["rose_polished"], layers["Bezel"], smooth=True
    )

    # 3. Hands (classic 10:10 pose!)
    hand_hour = create_dauphine_hand(
        "Hand_Hour", length=0.95, tail=0.22, width=0.16, ridge_h=0.036,
        col=col_watch, mat=mats["rose_polished"], lume_mat=mats["lume"],
        parent=layers["Hands"], location=(0, 0, 0.33),
        angle=math.radians(150.0)
    )
    hand_min = create_dauphine_hand(
        "Hand_Minute", length=1.42, tail=0.26, width=0.125, ridge_h=0.032,
        col=col_watch, mat=mats["rose_polished"], lume_mat=mats["lume"],
        parent=layers["Hands"], location=(0, 0, 0.375),
        angle=math.radians(30.0)
    )
    hand_sec = create_seconds_hand(
        "Hand_Seconds", length=1.48, tail=0.38,
        col=col_watch, mat=mats["blued_steel"],
        parent=layers["Hands"], location=(0, 0, 0.415),
        angle=math.radians(-42.0)
    )
    # Stacked coaxial cannon-pinion tubes (clearly visible in exploded mode!)
    for idx, (r, h, zc) in enumerate([(0.068, 0.14, 0.25), (0.045, 0.20, 0.29), (0.024, 0.26, 0.31)]):
        bm_p = bmesh.new()
        bmesh.ops.create_cone(bm_p, cap_ends=True, segments=24, radius1=r, radius2=r, depth=h)
        mesh_object_from_bmesh(f"Cannon_Pinion_{idx}", bm_p, col_watch, mats["steel_polished"],
                               layers["Hands"], location=(0, 0, zc), smooth=True)

    # 4. Openworked Skeleton Dial + Sloped Chapter Ring + 60 Ticks + 12 Applied Batons
    create_revolved_profile(
        "Dial_Rehaut_Ring",
        [
            (1.50, 0.21),
            (1.69, 0.21),
            (1.70, 0.385),
            (1.64, 0.395),
            (1.52, 0.285),
        ],
        84, col_watch, mats["dial_obsidian"], layers["Dial"], smooth=True
    )
    # Outer openworked gunmetal skeleton dial flange
    create_revolved_profile(
        "Dial_Skeleton_Ring",
        [
            (1.16, 0.21),
            (1.56, 0.21),
            (1.56, 0.265),
            (1.18, 0.265),
        ],
        84, col_watch, mats["rhodium_dark"], layers["Dial"], smooth=True
    )
    # Thin rose-gold aperture accent ring framing the skeleton center
    create_revolved_profile(
        "Dial_Inner_Gold_Ring",
        [
            (1.14, 0.235),
            (1.195, 0.235),
            (1.195, 0.280),
            (1.14, 0.280),
        ],
        84, col_watch, mats["rose_polished"], layers["Dial"], smooth=True
    )
    # Subtle open-heart rose-gold ring framing the 6 o'clock balance wheel
    create_revolved_profile(
        "Dial_Balance_Aperture",
        [
            (0.49, 0.215),
            (0.55, 0.215),
            (0.55, 0.260),
            (0.49, 0.260),
        ],
        64, col_watch, mats["rose_polished"], layers["Dial"],
        location=(0.0, -0.72, 0.0), smooth=True
    )
    # Upper 12-o'clock openworked architectural skeleton bridge framing the barrel
    create_revolved_profile(
        "Dial_Barrel_Frame",
        [
            (0.49, 0.215),
            (0.555, 0.215),
            (0.555, 0.262),
            (0.49, 0.262),
        ],
        64, col_watch, mats["rose_polished"], layers["Dial"],
        location=(0.0, 0.82, 0.0), smooth=True, auto_bevel=0.008
    )
    for side in (-1, 1):
        bm_st_d = bmesh.new()
        mat_sd = (
            Matrix.Translation((side * 0.56, 1.05, 0.240))
            @ Matrix.Rotation(math.radians(side * 42.0), 4, "Z")
            @ Matrix.Diagonal((0.36, 0.048, 0.036, 1.0))
        )
        bmesh.ops.create_cube(bm_st_d, size=1.0, matrix=mat_sd)
        mesh_object_from_bmesh(f"Dial_Upper_Strut_{side}", bm_st_d, col_watch, mats["rhodium_dark"],
                               layers["Dial"], smooth=False, auto_bevel=0.006)

    # 60 minute ticks along chapter ring slope
    bm_ticks_min = bmesh.new()
    bm_ticks_hr = bmesh.new()
    for i in range(60):
        ang = math.radians(90.0 - i * 6.0)
        is_hr = (i % 5 == 0)
        rad = 1.595
        z_p = 0.312
        length = 0.115 if is_hr else 0.072
        width = 0.022 if is_hr else 0.011
        mat_t = (
            Matrix.Translation((rad * math.cos(ang), rad * math.sin(ang), z_p))
            @ Matrix.Rotation(ang, 4, "Z")
            @ Matrix.Rotation(math.radians(-38.0), 4, "Y")
            @ Matrix.Diagonal((length, width, 0.016, 1.0))
        )
        bmesh.ops.create_cube(bm_ticks_hr if is_hr else bm_ticks_min, size=1.0, matrix=mat_t)
    mesh_object_from_bmesh("Dial_Minute_Ticks", bm_ticks_min, col_watch, mats["steel_polished"],
                           layers["Dial"], smooth=False)
    mesh_object_from_bmesh("Dial_Hour_Ticks", bm_ticks_hr, col_watch, mats["rose_polished"],
                           layers["Dial"], smooth=False)

    # 12 applied faceted rose-gold baton indices (double baton at 12 o'clock!)
    bm_batons = bmesh.new()
    for i in range(12):
        ang = math.radians(90.0 - i * 30.0)
        offsets = (-0.046, 0.046) if i == 0 else (0.0,)
        for lat in offsets:
            rad = 1.355
            # local frame: radial along +X, tangential along +Y
            mat_b = (
                Matrix.Rotation(ang, 4, "Z")
                @ Matrix.Translation((rad, lat, 0.285))
                @ Matrix.Diagonal((0.265, 0.048 if i != 0 else 0.040, 0.042, 1.0))
            )
            bmesh.ops.create_cube(bm_batons, size=1.0, matrix=mat_b)
    mesh_object_from_bmesh("Dial_Indices_Batons", bm_batons, col_watch, mats["rose_polished"],
                           layers["Dial"], smooth=False, auto_bevel=0.008, bevel_segs=2)

    # 5. Escapement & Balance Wheel Assembly (at 6 o'clock: (0.0, -0.72))
    bal_center = (0.0, -0.72, 0.125)
    balance_pivot = make_empty("Balance_Pivot", col_watch, parent=layers["Escapement"], location=bal_center)
    # Balance rim + 3 sculpted arms
    bm_bal = bmesh.new()
    create_revolved_profile(
        "Balance_Rim",
        [
            (0.415, -0.022),
            (0.478, -0.022),
            (0.482, 0.022),
            (0.415, 0.022),
        ],
        64, col_watch, mats["brass_gear"], balance_pivot, smooth=True, auto_bevel=0.004
    )
    for s in range(3):
        ang = math.radians(90.0 + s * 120.0)
        mat_s = (
            Matrix.Rotation(ang, 4, "Z")
            @ Matrix.Translation((0.215, 0.0, 0.0))
            @ Matrix.Diagonal((0.40, 0.036, 0.024, 1.0))
        )
        bmesh.ops.create_cube(bm_bal, size=1.0, matrix=mat_s)
    bmesh.ops.create_cone(bm_bal, cap_ends=True, segments=24, radius1=0.068, radius2=0.068, depth=0.055)
    mesh_object_from_bmesh("Balance_Spokes", bm_bal, col_watch, mats["brass_gear"], balance_pivot,
                           smooth=False, auto_bevel=0.004)
    # 12 tiny gold timing poising screws around balance rim
    bm_poise = bmesh.new()
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        mat_p = (
            Matrix.Rotation(ang, 4, "Z")
            @ Matrix.Translation((0.494, 0.0, 0.0))
            @ Matrix.Rotation(math.radians(90.0), 4, "Y")
        )
        bmesh.ops.create_cone(bm_poise, cap_ends=True, segments=12, radius1=0.020, radius2=0.020, depth=0.035, matrix=mat_p)
    mesh_object_from_bmesh("Balance_Timing_Screws", bm_poise, col_watch, mats["rose_polished"],
                           balance_pivot, smooth=True)

    # Delicate blued-steel spiral hairspring
    hairspring = create_hairspring(
        "Balance_Hairspring", r_inner=0.082, r_outer=0.335, turns=7,
        col=col_watch, mat=mats["blued_steel"], parent=balance_pivot, location=(0, 0, 0.030)
    )

    # Balance cock bridge sweeping up from 6 o'clock edge over the balance jewel
    bm_cock = bmesh.new()
    # Base crescent anchor + curved arm to (0, -0.72)
    cock_pts = [
        (-0.28, -1.48), (0.28, -1.48),
        (0.18, -1.16), (0.095, -0.82),
        (0.125, -0.72), (0.09, -0.60),
        (0.0, -0.57), (-0.09, -0.60),
        (-0.125, -0.72), (-0.095, -0.82),
        (-0.18, -1.16),
    ]
    top_v = [bm_cock.verts.new((x, y, 0.195)) for x, y in cock_pts]
    bot_v = [bm_cock.verts.new((x, y, 0.155)) for x, y in cock_pts]
    bm_cock.faces.new(top_v)
    bm_cock.faces.new(list(reversed(bot_v)))
    for i in range(len(cock_pts)):
        in_ = (i + 1) % len(cock_pts)
        bm_cock.faces.new((top_v[i], bot_v[i], bot_v[in_], top_v[in_]))
    mesh_object_from_bmesh("Balance_Cock_Bridge", bm_cock, col_watch, mats["rose_brushed"],
                           layers["Escapement"], smooth=False, auto_bevel=0.010, bevel_segs=3)
    create_ruby_chaton("Balance_Shock_Jewel", 0.072, col_watch, mats, layers["Escapement"],
                       location=(0.0, -0.72, 0.185), height=0.042)
    create_blued_screw("Balance_Cock_Screw_L", 0.055, col_watch, mats, layers["Escapement"],
                       location=(-0.15, -1.36, 0.198), angle=0.6)
    create_blued_screw("Balance_Cock_Screw_R", 0.055, col_watch, mats, layers["Escapement"],
                       location=(0.15, -1.36, 0.198), angle=-0.3)

    # Pallet fork beside balance & escape wheel
    bm_fork = bmesh.new()
    mat_f = Matrix.Translation((0.40, -0.58, 0.085)) @ Matrix.Rotation(math.radians(22.0), 4, "Z") @ Matrix.Diagonal((0.36, 0.042, 0.022, 1.0))
    bmesh.ops.create_cube(bm_fork, size=1.0, matrix=mat_f)
    mesh_object_from_bmesh("Pallet_Fork", bm_fork, col_watch, mats["steel_polished"],
                           layers["Escapement"], smooth=False, auto_bevel=0.004)

    # 6. Precision Meshed Gear Train (mathematically exact pitch radii!)
    m_mod = 0.024
    # Center Wheel (40 teeth -> R = 0.480) at (0, 0)
    gear_center = create_spoked_gear(
        "Gear_Center", n_teeth=40, module=m_mod, thickness=0.046,
        hub_r=0.125, rim_r=0.395, n_spokes=5, spoke_w=0.052,
        col=col_watch, mat=mats["brass_gear"], parent=layers["Gears"],
        location=(0.0, 0.0, 0.025)
    )
    create_ruby_chaton("Center_Jewel", 0.068, col_watch, mats, gear_center, location=(0, 0, 0.032), height=0.034)

    # Mainspring Barrel + Ratchet Wheel at (0.0, +0.82) (44 teeth -> R = 0.528)
    barrel_loc = (0.0, 0.82, 0.050)
    bm_bar = bmesh.new()
    bmesh.ops.create_cone(bm_bar, cap_ends=True, segments=60, radius1=0.505, radius2=0.505, depth=0.125)
    barrel_drum = mesh_object_from_bmesh("Mainspring_Barrel_Drum", bm_bar, col_watch, mats["steel_brushed"],
                                         layers["Gears"], location=(0.0, 0.82, 0.01), smooth=True, auto_bevel=0.012)
    gear_barrel = create_spoked_gear(
        "Gear_Barrel_Ratchet", n_teeth=44, module=m_mod, thickness=0.044,
        hub_r=0.14, rim_r=0.43, n_spokes=6, spoke_w=0.06,
        col=col_watch, mat=mats["rhodium_dark"], parent=layers["Gears"],
        location=(0.0, 0.82, 0.095), solid=True
    )
    create_blued_screw("Barrel_Core_Screw", 0.088, col_watch, mats, gear_barrel,
                       location=(0, 0, 0.028), angle=0.25)

    # Inner Center Barrel Pinion (meshes visually directly with barrel tooth plane)
    gear_c_pinion = create_spoked_gear(
        "Gear_Center_Pinion", n_teeth=24, module=m_mod, thickness=0.042,
        hub_r=0.08, rim_r=0.20, n_spokes=4, spoke_w=0.035,
        col=col_watch, mat=mats["steel_polished"], parent=gear_center,
        location=(0, 0, 0.070), solid=True
    )

    # Third Wheel (32 teeth -> R = 0.384), EXACT mesh with Center Wheel: d = 0.480+0.384 = 0.864
    gear_third = create_spoked_gear(
        "Gear_Third", n_teeth=32, module=m_mod, thickness=0.040,
        hub_r=0.095, rim_r=0.305, n_spokes=5, spoke_w=0.042,
        col=col_watch, mat=mats["rose_brushed"], parent=layers["Gears"],
        location=(-0.818, 0.278, 0.025)
    )
    create_ruby_chaton("Third_Jewel", 0.052, col_watch, mats, gear_third, location=(0, 0, 0.028), height=0.028)

    # Fourth Wheel (28 teeth -> R = 0.336), EXACT mesh with Third Wheel: d = 0.384+0.336 = 0.720
    gear_fourth = create_spoked_gear(
        "Gear_Fourth", n_teeth=28, module=m_mod, thickness=0.040,
        hub_r=0.088, rim_r=0.262, n_spokes=5, spoke_w=0.038,
        col=col_watch, mat=mats["brass_gear"], parent=layers["Gears"],
        location=(-0.780, -0.441, 0.025)
    )
    create_ruby_chaton("Fourth_Jewel", 0.050, col_watch, mats, gear_fourth, location=(0, 0, 0.028), height=0.028)

    # Transmission / Motion Wheel (36 teeth -> R = 0.432), EXACT mesh with Center Wheel: d = 0.912
    gear_trans = create_spoked_gear(
        "Gear_Transmission", n_teeth=36, module=m_mod, thickness=0.042,
        hub_r=0.11, rim_r=0.352, n_spokes=5, spoke_w=0.046,
        col=col_watch, mat=mats["brass_gear"], parent=layers["Gears"],
        location=(0.838, 0.360, 0.025)
    )
    create_ruby_chaton("Trans_Jewel", 0.054, col_watch, mats, gear_trans, location=(0, 0, 0.028), height=0.028)

    # Swiss Club-Tooth Escape Wheel (15 sharp angled teeth) at (+0.76, -0.45)
    gear_escape = create_spoked_gear(
        "Gear_Escape", n_teeth=15, module=0.031, thickness=0.034,
        hub_r=0.068, rim_r=0.195, n_spokes=3, spoke_w=0.028,
        col=col_watch, mat=mats["brass_gear"], parent=layers["Gears"],
        location=(0.760, -0.450, 0.055), escape_style=True, bevel_w=0.002
    )
    create_ruby_chaton("Escape_Jewel", 0.044, col_watch, mats, gear_escape, location=(0, 0, 0.026), height=0.026)

    # Winding Crown Clutch Wheel at (+1.02, 0.0) (slightly raised along Z so it meets stem!)
    gear_clutch = create_spoked_gear(
        "Gear_Winding_Clutch", n_teeth=26, module=0.022, thickness=0.048,
        hub_r=0.08, rim_r=0.22, n_spokes=4, spoke_w=0.035,
        col=col_watch, mat=mats["steel_polished"], parent=layers["Gears"],
        location=(1.02, 0.0, -0.025), solid=True
    )

    # 7. Mainplate (Dark Rhodium Anthracite CNC Plate with clean open circular wells)
    create_revolved_profile(
        "Mainplate_Outer",
        [
            (1.18, -0.115),
            (1.56, -0.115),
            (1.58, -0.030),
            (1.56, -0.015),
            (1.18, -0.015),
        ],
        84, col_watch, mats["rhodium_dark"], layers["Mainplate"], smooth=True
    )
    # Recessed lower inner disc leaving architectural stepped frame
    create_revolved_profile(
        "Mainplate_Core",
        [
            (0.18, -0.125),
            (1.22, -0.125),
            (1.22, -0.055),
            (0.18, -0.055),
        ],
        84, col_watch, mats["rhodium_dark"], layers["Mainplate"], smooth=True
    )
    # Cross skeleton structural spokes on mainplate so light shines cleanly through in exploded view!
    for idx, (ang_deg, r_mid, length) in enumerate([
        (90, 0.85, 0.90), (210, 0.72, 0.76), (330, 0.72, 0.76), (0, 0.82, 0.84), (180, 0.82, 0.84)
    ]):
        bm_mp = bmesh.new()
        mat_mp = (
            Matrix.Rotation(math.radians(ang_deg), 4, "Z")
            @ Matrix.Translation((r_mid, 0.0, -0.04))
            @ Matrix.Diagonal((length, 0.14, 0.048, 1.0))
        )
        bmesh.ops.create_cube(bm_mp, size=1.0, matrix=mat_mp)
        mesh_object_from_bmesh(f"Mainplate_Rib_{idx}", bm_mp, col_watch, mats["steel_brushed"],
                               layers["Mainplate"], smooth=False, auto_bevel=0.008)
    for i in range(6):
        ang = math.radians(i * 60.0 + 30.0)
        create_blued_screw(f"Mainplate_Screw_{i}", 0.052, col_watch, mats, layers["Mainplate"],
                           location=(1.38 * math.cos(ang), 1.38 * math.sin(ang), -0.012), angle=ang)
    for j, pos in enumerate([(0.0, 0.0, -0.048), (-0.818, 0.278, -0.048), (-0.78, -0.441, -0.048),
                             (0.838, 0.360, -0.048), (0.760, -0.450, -0.048)]):
        create_ruby_chaton(f"Mainplate_Jewel_{j}", 0.056, col_watch, mats, layers["Mainplate"],
                           location=pos, height=0.032)

    # 8. Sculpted Middle Case + Real Drilled Crown Bore + Crown Tube + Lugs + Crown Guards
    case_body = create_revolved_profile(
        "Case_Middle_Body",
        [
            (1.56, -0.35),
            (1.94, -0.35),
            (2.04, -0.25),
            (2.07, -0.02),
            (2.04, 0.20),
            (1.98, 0.295),
            (1.56, 0.295),
        ],
        96, col_watch, mats["steel_brushed"], layers["Case"], smooth=True, auto_bevel=0.0
    )

    # Drill real cylindrical crown-stem bore right through 3 o'clock (+X) flank!
    bm_cut = bmesh.new()
    mat_cut = Matrix.Translation((1.84, 0.0, -0.025)) @ Matrix.Rotation(math.radians(90.0), 4, "Y")
    bmesh.ops.create_cone(bm_cut, cap_ends=True, segments=48, radius1=0.098, radius2=0.098, depth=1.05, matrix=mat_cut)
    cutter = mesh_object_from_bmesh("_Crown_Bore_Cutter", bm_cut, col_studio, None, smooth=False)
    bool_mod = case_body.modifiers.new("CrownBore", "BOOLEAN")
    bool_mod.operation = "DIFFERENCE"
    bool_mod.solver = "EXACT"
    bool_mod.object = cutter
    bpy.context.view_layer.objects.active = case_body
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

    # Re-apply crisp machined bevel + edge split around the newly drilled crown opening
    bv_case = case_body.modifiers.new("Bevel", "BEVEL")
    bv_case.width = 0.011
    bv_case.segments = 2
    bv_case.limit_method = "ANGLE"
    bv_case.angle_limit = math.radians(32.0)
    bv_case.use_clamp_overlap = True
    es_case = case_body.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es_case.split_angle = math.radians(36.0)

    # Hollow machined Swiss steel crown tube sleeve seated flush in the drilled 3 o'clock bore!
    create_revolved_profile(
        "Crown_Tube_Sleeve",
        [
            (0.074, 0.0),
            (0.122, 0.0),
            (0.122, 0.215),
            (0.074, 0.215),
        ],
        48, col_watch, mats["steel_polished"], layers["Case"],
        location=(1.91, 0.0, -0.025), smooth=True, auto_bevel=0.005, bevel_segs=2
    ).rotation_euler = (0.0, math.radians(90.0), 0.0)
    # Dark threaded inner bore gasket ring so the hollow opening reads vividly when exploded!
    create_revolved_profile(
        "Crown_Tube_Gasket_Bore",
        [
            (0.068, 0.0),
            (0.076, 0.0),
            (0.076, 0.54),
            (0.068, 0.54),
        ],
        36, col_watch, mats["dial_obsidian"], layers["Case"],
        location=(1.57, 0.0, -0.025), smooth=True, auto_bevel=0.0
    ).rotation_euler = (0.0, math.radians(90.0), 0.0)
    # 4 curved sculptural lugs
    for y_s, yn in ((1, "Top"), (-1, "Bot")):
        for x_s, xn in ((-1, "L"), (1, "R")):
            create_curved_lug(f"Lug_{yn}_{xn}", y_s, x_s, col_watch, mats["steel_brushed"], layers["Case"])

    # Twin crown guards flanking 3 o'clock (+X)
    for y_s, yn in ((1, "Upper"), (-1, "Lower")):
        bm_g = bmesh.new()
        mat_g = (
            Matrix.Translation((2.06, y_s * 0.30, -0.02))
            @ Matrix.Rotation(math.radians(-y_s * 18.0), 4, "Z")
            @ Matrix.Diagonal((0.30, 0.145, 0.36, 1.0))
        )
        bmesh.ops.create_cube(bm_g, size=1.0, matrix=mat_g)
        mesh_object_from_bmesh(f"Crown_Guard_{yn}", bm_g, col_watch, mats["steel_brushed"],
                               layers["Case"], smooth=True, auto_bevel=0.032, bevel_segs=3)

    # 9. Fluted Rose-Gold Winding Crown + Steel Winding Stem (slides out along +X!)
    bm_stem = bmesh.new()
    mat_st = Matrix.Translation((1.56, 0.0, -0.025)) @ Matrix.Rotation(math.radians(90.0), 4, "Y")
    bmesh.ops.create_cone(bm_stem, cap_ends=True, segments=20, radius1=0.056, radius2=0.056, depth=1.18, matrix=mat_st)
    mesh_object_from_bmesh("Winding_Stem", bm_stem, col_watch, mats["steel_polished"],
                           layers["Crown"], smooth=True)
    # Crown core cylinder
    bm_cr = bmesh.new()
    mat_cr = Matrix.Translation((2.28, 0.0, -0.025)) @ Matrix.Rotation(math.radians(90.0), 4, "Y")
    bmesh.ops.create_cone(bm_cr, cap_ends=True, segments=48, radius1=0.255, radius2=0.255, depth=0.31, matrix=mat_cr)
    mesh_object_from_bmesh("Crown_Body", bm_cr, col_watch, mats["rose_polished"],
                           layers["Crown"], smooth=True, auto_bevel=0.022, bevel_segs=3)
    # 24 crisp radial knurled flutes around crown circumference
    bm_fl = bmesh.new()
    for i in range(24):
        ang = 2.0 * math.pi * i / 24.0
        mat_fl = (
            Matrix.Translation((2.28, 0.0, -0.025))
            @ Matrix.Rotation(ang, 4, "X")
            @ Matrix.Translation((0.0, 0.258, 0.0))
            @ Matrix.Diagonal((0.25, 0.028, 0.034, 1.0))
        )
        bmesh.ops.create_cube(bm_fl, size=1.0, matrix=mat_fl)
    mesh_object_from_bmesh("Crown_Flutes", bm_fl, col_watch, mats["rose_brushed"],
                           layers["Crown"], smooth=False, auto_bevel=0.005)
    # Subtle recessed rose-gold end medallion cap on crown
    bm_cap = bmesh.new()
    mat_cp = Matrix.Translation((2.44, 0.0, -0.025)) @ Matrix.Rotation(math.radians(90.0), 4, "Y")
    bmesh.ops.create_cone(bm_cap, cap_ends=True, segments=32, radius1=0.14, radius2=0.11, depth=0.045, matrix=mat_cp)
    mesh_object_from_bmesh("Crown_Cap", bm_cap, col_watch, mats["rose_polished"],
                           layers["Crown"], smooth=True, auto_bevel=0.008)

    # 10. Rear Côtes de Genève Bridges (seen through exhibition caseback & exploded!)
    create_arc_plate(
        "Bridge_Barrel_Geneva", r_in=0.52, r_out=1.52,
        a_start=math.radians(15), a_end=math.radians(165),
        z_bot=-0.23, z_top=-0.165, segs=44,
        col=col_watch, mat=mats["cotes_geneve"], parent=layers["Bridges"], bevel_w=0.012
    )
    create_arc_plate(
        "Bridge_Train_Geneva", r_in=0.50, r_out=1.50,
        a_start=math.radians(190), a_end=math.radians(315),
        z_bot=-0.23, z_top=-0.165, segs=36,
        col=col_watch, mat=mats["cotes_geneve"], parent=layers["Bridges"], bevel_w=0.012
    )
    for i, ang_d in enumerate([35, 90, 145, 205, 255, 300]):
        ang = math.radians(ang_d)
        create_blued_screw(f"Bridge_Screw_{i}", 0.056, col_watch, mats, layers["Bridges"],
                           location=(1.26 * math.cos(ang), 1.26 * math.sin(ang), -0.234), angle=ang)
        if i in (1, 3, 4):
            create_ruby_chaton(f"Bridge_Jewel_{i}", 0.062, col_watch, mats, layers["Bridges"],
                               location=(0.86 * math.cos(ang), 0.86 * math.sin(ang), -0.228), height=0.036)

    # 11. Skeletonized 18k Rose-Gold Oscillating Rotor
    rotor_pivot = make_empty("Rotor_Pivot", col_watch, parent=layers["Rotor"], location=(0, 0, -0.305))
    # Heavy outer semi-circular gold mass rim
    create_arc_plate(
        "Rotor_Heavy_Mass", r_in=1.18, r_out=1.50,
        a_start=math.radians(188), a_end=math.radians(352),
        z_bot=-0.038, z_top=0.022, segs=56,
        col=col_watch, mat=mats["rose_brushed"], parent=rotor_pivot, bevel_w=0.010
    )
    # Thin upper bevel lip along outer mass
    create_arc_plate(
        "Rotor_Mass_Rim", r_in=1.06, r_out=1.21,
        a_start=math.radians(190), a_end=math.radians(350),
        z_bot=-0.018, z_top=0.016, segs=52,
        col=col_watch, mat=mats["rose_polished"], parent=rotor_pivot, bevel_w=0.006
    )
    # 3 sleek skeletonized rotor arms
    bm_ra = bmesh.new()
    for ang_d in (212, 270, 328):
        ang = math.radians(ang_d)
        mat_ra = (
            Matrix.Rotation(ang, 4, "Z")
            @ Matrix.Translation((0.68, 0.0, -0.004))
            @ Matrix.Diagonal((0.92, 0.072, 0.028, 1.0))
        )
        bmesh.ops.create_cube(bm_ra, size=1.0, matrix=mat_ra)
    mesh_object_from_bmesh("Rotor_Arms", bm_ra, col_watch, mats["rose_polished"],
                           rotor_pivot, smooth=False, auto_bevel=0.006)
    # Central ball-bearing race + 7 micro steel bearing balls
    create_revolved_profile(
        "Rotor_Bearing_Ring",
        [
            (0.14, -0.025),
            (0.29, -0.025),
            (0.29, 0.025),
            (0.14, 0.025),
        ],
        40, col_watch, mats["steel_brushed"], rotor_pivot, smooth=True
    )
    bm_balls = bmesh.new()
    for i in range(7):
        ang = 2.0 * math.pi * i / 7.0
        mat_b = Matrix.Translation((0.215 * math.cos(ang), 0.215 * math.sin(ang), -0.025))
        bmesh.ops.create_uvsphere(bm_balls, u_segments=12, v_segments=8, radius=0.032, matrix=mat_b)
    mesh_object_from_bmesh("Rotor_Bearing_Balls", bm_balls, col_watch, mats["steel_polished"],
                           rotor_pivot, smooth=True)

    # 12. Exhibition Caseback Ring (with 6 machined wrench notches)
    create_revolved_profile(
        "Caseback_Ring",
        [
            (1.48, -0.455),
            (1.94, -0.455),
            (2.00, -0.375),
            (1.98, -0.340),
            (1.48, -0.340),
        ],
        84, col_watch, mats["steel_brushed"], layers["Caseback"], smooth=True
    )
    # 6 polished radial accents / grip notches around caseback chamfer
    bm_cbn = bmesh.new()
    for i in range(6):
        ang = math.radians(i * 60.0 + 30.0)
        mat_n = (
            Matrix.Rotation(ang, 4, "Z")
            @ Matrix.Translation((1.79, 0.0, -0.460))
            @ Matrix.Diagonal((0.18, 0.095, 0.022, 1.0))
        )
        bmesh.ops.create_cube(bm_cbn, size=1.0, matrix=mat_n)
    mesh_object_from_bmesh("Caseback_Notches", bm_cbn, col_watch, mats["rose_polished"],
                           layers["Caseback"], smooth=False, auto_bevel=0.005)

    # 13. Rear Sapphire Exhibition Crystal
    create_dome_disc(
        "Sapphire_Crystal_Back",
        r_outer=1.50, z_base=-0.46, thickness=0.045, dome_height=0.0,
        radial_segs=64, ring_segs=4,
        col=col_watch, mat=mats["sapphire"], parent=layers["Crystal_Back"]
    )

    # -----------------------------------------------------------------------
    # Studio Lighting Tent & Subtle Dark Environment
    # -----------------------------------------------------------------------
    world = bpy.data.worlds.new("WatchStudioWorld")
    scene.world = world
    if not world.use_nodes:
        world.use_nodes = True
    wnt = world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground")
    wbg.inputs["Color"].default_value = (0.006, 0.007, 0.011, 1.0)
    wbg.inputs["Strength"].default_value = 0.45
    wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

    def add_area_light(name, location, target, energy, color, size_x, size_y, spread_deg=85.0):
        ldata = bpy.data.lights.new(name, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = size_x
        ldata.size_y = size_y
        ldata.energy = energy
        ldata.color = color
        if hasattr(ldata, "spread"):
            ldata.spread = math.radians(spread_deg)
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = location
        direction = Vector(target) - Vector(location)
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        lobj.visible_camera = False
        link_to_collection(lobj, col_studio)
        return lobj

    # 1. Key strip light (upper front-left, warm white — carves sharp watch speculars)
    add_area_light("Key_Strip_Warm", (-8.8, -5.8, 6.8), (0, 0, 0), 540.0, (1.0, 0.93, 0.85), 2.0, 10.5, 68)
    # 2. Cool rim strip (rear-right — crisp silver/blue edge contour on teeth & lugs)
    add_area_light("Rim_Strip_Cool", (8.8, 5.2, 5.4), (0, 0, 0), 680.0, (0.74, 0.86, 1.0), 1.6, 11.5, 64)
    # 3. Warm gold accent kicker (low front-right — ignites rose gold, brass, rubies)
    add_area_light("Kicker_Gold", (7.4, -6.8, -2.0), (0, 0, 0), 340.0, (1.0, 0.80, 0.58), 2.8, 6.5, 74)
    # 4. Soft overhead diffuser (keeps open-heart dial & ticks legible without washing out dark obsidian)
    add_area_light("Overhead_Fill", (0.2, -1.2, 10.2), (0, 0, 0), 185.0, (0.94, 0.96, 1.0), 7.5, 5.5, 96)
    # 5. Back-side exhibition light (lights Côtes de Genève bridges & gold rotor)
    add_area_light("Rear_Bridge_Strip", (-5.2, 8.6, -1.2), (0, 0, -1.0), 560.0, (0.92, 0.95, 1.0), 2.8, 9.0, 74)

    # Subtle invisible-to-camera softbox reflection cards for authentic zebra metallic gradients
    def add_refl_card(name, location, target, sx, sy, color, strength):
        bm_c = bmesh.new()
        bmesh.ops.create_grid(bm_c, x_segments=1, y_segments=1, size=0.5)
        mat_e = bpy.data.materials.new(f"Mat_{name}")
        if not mat_e.use_nodes:
            mat_e.use_nodes = True
        ent = mat_e.node_tree
        ent.nodes.clear()
        eo = ent.nodes.new("ShaderNodeOutputMaterial")
        em = ent.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color, 1.0)
        em.inputs["Strength"].default_value = strength
        ent.links.new(em.outputs["Emission"], eo.inputs["Surface"])
        card = mesh_object_from_bmesh(name, bm_c, col_studio, mat_e, location=location, smooth=False)
        card.scale = (sx, sy, 1.0)
        direction = Vector(target) - Vector(location)
        card.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        card.visible_camera = False
        card.visible_shadow = False
        return card

    add_refl_card("ReflCard_LeftWhite", (-9.8, 1.2, 1.8), (0, 0, 0), 1.4, 11.0, (0.95, 0.97, 1.0), 1.15)
    add_refl_card("ReflCard_TopWarm", (2.6, -5.2, 9.2), (0, 0, 0), 7.5, 0.95, (1.0, 0.90, 0.78), 0.95)

    # -----------------------------------------------------------------------
    # Camera + Track-To Empty
    # -----------------------------------------------------------------------
    cam_target = make_empty("Camera_Target", col_studio, location=(0.0, 0.0, 0.0))
    cam_data = bpy.data.cameras.new("WatchCamera")
    cam_data.lens = 55.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 150.0
    cam_data.dof.use_dof = True
    cam_data.dof.focus_object = cam_target
    cam_data.dof.aperture_fstop = 11.0

    cam_obj = bpy.data.objects.new("WatchCamera", cam_data)
    link_to_collection(cam_obj, col_studio)
    scene.camera = cam_obj

    track = cam_obj.constraints.new("TRACK_TO")
    track.target = cam_target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    # -----------------------------------------------------------------------
    # Keyframe Choreography (Frames 1 -> 120, perfect for 16:9 scroll scrubbing)
    # -----------------------------------------------------------------------
    # Explosion target Z offsets (balanced around center so full stack spans ~9.1 BU horizontally/diagonally!)
    explode_z = {
        "Crystal_Top": 3.85,
        "Bezel": 2.95,
        "Hands": 2.15,
        "Dial": 1.35,
        "Escapement": 0.55,
        "Gears": -0.25,
        "Mainplate": -1.05,
        "Case": -1.90,
        "Crown": -1.90,
        "Bridges": -2.85,
        "Rotor": -3.55,
        "Caseback": -4.25,
        "Crystal_Back": -4.85,
    }

    # Sub-layer hand coaxial separation during explosion
    hand_offsets = [
        (hand_hour, 0.33, 0.05),
        (hand_min, 0.375, 0.25),
        (hand_sec, 0.415, 0.46),
    ]

    # Explosion factor timeline:
    # 1..14: Closed hero (0.0)
    # 14..52: Smooth glide open to 1.0 (staggered slight wave feel!)
    # 52..88: Hold fully exploded (1.0) while camera sweeps from front-3/4 to rear-3/4!
    # 88..116: Smooth precision reassembly back to 0.0!
    # 116..120: Rest at gleaming hero finale!
    for ln, emp in layers.items():
        dz = explode_z[ln]
        is_crown = (ln == "Crown")
        # Stagger lead slightly for organic mechanical cascade
        lead = {"Crystal_Top": -3, "Bezel": -2, "Hands": -1, "Crystal_Back": -2, "Caseback": -1}.get(ln, 0)
        f_open_start = max(1, 14 + lead)
        f_open_end = min(56, 52 + lead)
        f_close_start = max(84, 88 - lead)
        f_close_end = min(119, 114 - lead)

        def loc_at(factor):
            return (1.58 * factor if is_crown else 0.0, 0.0, dz * factor)

        set_key(emp, "location", 1, loc_at(0.0))
        set_key(emp, "location", f_open_start, loc_at(0.0))
        set_key(emp, "location", f_open_end, loc_at(1.0))
        set_key(emp, "location", f_close_start, loc_at(1.0))
        set_key(emp, "location", f_close_end, loc_at(0.0))
        set_key(emp, "location", TOTAL_FRAMES, loc_at(0.0))

    # Micro-separate the 3 watch hands along Z when exploded
    for h_obj, z_closed, z_extra in hand_offsets:
        set_key(h_obj, "location", 1, (0, 0, z_closed))
        set_key(h_obj, "location", 14, (0, 0, z_closed))
        set_key(h_obj, "location", 52, (0, 0, z_closed + z_extra))
        set_key(h_obj, "location", 88, (0, 0, z_closed + z_extra))
        set_key(h_obj, "location", 114, (0, 0, z_closed))
        set_key(h_obj, "location", TOTAL_FRAMES, (0, 0, z_closed))

    # WatchRoot orientation:
    # Upright hero facing viewer at Frame 1 -> swings smoothly diagonal-3/4
    # across the 16:9 widescreen frame during Frames 52..88 (so EVERY dial/gear/bridge face reads!) -> crisp hero finale!
    set_key(root, "rotation_euler", 1, Euler((math.radians(78), math.radians(-16), math.radians(-18))))
    set_key(root, "rotation_euler", 14, Euler((math.radians(76), math.radians(-18), math.radians(-20))))
    set_key(root, "rotation_euler", 52, Euler((math.radians(82), math.radians(-12), math.radians(-58))))
    set_key(root, "rotation_euler", 74, Euler((math.radians(86), math.radians(6), math.radians(-122))))
    set_key(root, "rotation_euler", 88, Euler((math.radians(84), math.radians(10), math.radians(-108))))
    set_key(root, "rotation_euler", 116, Euler((math.radians(78), math.radians(14), math.radians(16))))
    set_key(root, "rotation_euler", TOTAL_FRAMES, Euler((math.radians(78), math.radians(12), math.radians(14))))

    # Camera choreography (exact pinhole framing for 55mm lens, 16:9 widescreen!)
    set_key(cam_obj, "location", 1, (0.0, -19.2, 1.95))
    set_key(cam_obj, "location", 16, (0.3, -19.8, 2.10))
    set_key(cam_obj, "location", 52, (-0.45, -21.4, 2.55))
    set_key(cam_obj, "location", 74, (0.85, -21.0, 1.95))
    set_key(cam_obj, "location", 88, (0.55, -21.2, 2.15))
    set_key(cam_obj, "location", 116, (0.0, -19.0, 1.85))
    set_key(cam_obj, "location", TOTAL_FRAMES, (0.0, -18.8, 1.80))

    # Slight camera target tracking so watch visual center remains dead-center in 16:9
    set_key(cam_target, "location", 1, (0.0, 0.0, -0.05))
    set_key(cam_target, "location", 52, (-0.45, 0.0, 0.0))
    set_key(cam_target, "location", 74, (0.20, 0.0, 0.0))
    set_key(cam_target, "location", 116, (0.0, 0.0, -0.04))

    # Subtle live watch animations (gears mesh at inverse tooth ratios, balance oscillates, rotor swings!)
    base_turns = 2.0 * math.pi * 0.75  # graceful mechanical sweep across scroll
    gear_ratios = [
        (gear_center, 1.0),
        (gear_barrel, -40.0 / 44.0),
        (gear_third, -40.0 / 32.0),
        (gear_fourth, 40.0 / 28.0),
        (gear_trans, -40.0 / 36.0),
        (gear_escape, 40.0 / 15.0),
        (gear_clutch, -40.0 / 26.0),
    ]
    for g_obj, ratio in gear_ratios:
        set_key(g_obj, "rotation_euler", 1, Euler((0.0, 0.0, 0.0)), interp="LINEAR")
        set_key(g_obj, "rotation_euler", TOTAL_FRAMES, Euler((0.0, 0.0, base_turns * ratio)), interp="LINEAR")

    # Seconds hand glides smoothly forward by 18 degrees
    set_key(hand_sec, "rotation_euler", 1, Euler((0, 0, math.radians(-42.0))), interp="LINEAR")
    set_key(hand_sec, "rotation_euler", TOTAL_FRAMES, Euler((0, 0, math.radians(-115.0))), interp="LINEAR")

    # Balance wheel oscillates smoothly back-and-forth across the scroll
    for f in range(1, TOTAL_FRAMES + 1, 8):
        amp = math.radians(42.0) * (1.0 if ((f // 8) % 2 == 0) else -1.0)
        set_key(balance_pivot, "rotation_euler", f, Euler((0, 0, amp)))
    set_key(balance_pivot, "rotation_euler", TOTAL_FRAMES, Euler((0, 0, math.radians(24.0))))

    # Oscillating rose-gold rotor swings gracefully
    set_key(rotor_pivot, "rotation_euler", 1, Euler((0, 0, math.radians(-18.0))))
    set_key(rotor_pivot, "rotation_euler", 50, Euler((0, 0, math.radians(82.0))))
    set_key(rotor_pivot, "rotation_euler", 82, Euler((0, 0, math.radians(-64.0))))
    set_key(rotor_pivot, "rotation_euler", TOTAL_FRAMES, Euler((0, 0, math.radians(10.0))))

    # -----------------------------------------------------------------------
    # Render Settings — Cycles OptiX (RTX 4070!) with crisp AgX color management
    # -----------------------------------------------------------------------
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.cycles.sample_clamp_indirect = 8.0

    # Enable RTX 4070 GPU cleanly via CUDA (avoids OptiX PTX mismatch on Blender 5.2.2)
    cprefs = bpy.context.preferences.addons.get("cycles")
    if cprefs:
        for backend in ("CUDA", "CPU"):
            try:
                cprefs.preferences.compute_device_type = backend
                cprefs.preferences.get_devices()
                gpu_found = False
                for dev in cprefs.preferences.devices:
                    if dev.type == backend:
                        dev.use = True
                        gpu_found = True
                    else:
                        dev.use = False
                if gpu_found:
                    scene.cycles.device = "GPU" if backend == "CUDA" else "CPU"
                    try:
                        scene.cycles.denoiser = "OPENIMAGEDENOISE"
                    except Exception:
                        pass
                    print(f"[INFO] Enabled Cycles backend: {backend}")
                    break
            except Exception as e:
                print(f"[WARN] Backend {backend} failed: {e}")

    # Color management
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        try:
            scene.view_settings.view_transform = "Filmic"
        except Exception:
            pass
    scene.view_settings.exposure = -0.15

    # Resolution & output defaults
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 86

    # Save reproducible blend file
    os.makedirs(SCRIPT_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[DONE] Saved {BLEND_OUT} with {len(bpy.data.objects)} objects and {TOTAL_FRAMES} frames.")


if __name__ == "__main__":
    build_watch()
