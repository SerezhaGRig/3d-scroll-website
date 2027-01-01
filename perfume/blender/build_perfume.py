import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND_OUT = os.path.join(SCRIPT_DIR, "luxury_perfume.blend")
TOTAL_FRAMES = 120
FPS = 30


# ---------------------------------------------------------------------------
# Helpers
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


def make_empty(name, col, parent=None, location=(0, 0, 0), rotation=(0, 0, 0)):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_size = 0.25
    emp.empty_display_type = "PLAIN_AXES"
    emp.location = location
    emp.rotation_euler = rotation
    link_to_collection(emp, col)
    if parent is not None:
        emp.parent = parent
    return emp


def mesh_from_bm(
    name,
    bm,
    col,
    mat=None,
    parent=None,
    location=(0, 0, 0),
    rotation=(0, 0, 0),
    smooth=True,
    auto_bevel=0.0,
    bevel_segs=2,
    edge_split_deg=0.0,
):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set("use_smooth", [smooth] * len(mesh.polygons))
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    link_to_collection(obj, col)
    if mat is not None:
        obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent

    if auto_bevel > 0.0:
        bv = obj.modifiers.new("Bevel", "BEVEL")
        bv.width = auto_bevel
        bv.segments = bevel_segs
        bv.limit_method = "ANGLE"
        bv.angle_limit = math.radians(32.0)
        bv.use_clamp_overlap = True

    if edge_split_deg > 0.0:
        es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
        es.split_angle = math.radians(edge_split_deg)
    return obj


def set_key(obj, data_path, frame, value, interp="BEZIER"):
    setattr(obj, data_path, value)
    obj.keyframe_insert(data_path=data_path, frame=frame)
    if obj.animation_data and obj.animation_data.action:
        act = obj.animation_data.action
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
# Haute Parfumerie Chiaroscuro Materials (v2 — Deep Smoked Crystal & Cognac)
# ---------------------------------------------------------------------------
def build_materials():
    mats = {}

    def new_bsdf(name):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (700, 0)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (220, 0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf, out

    def set_inp(node, k, v):
        if k in node.inputs:
            node.inputs[k].default_value = v

    # 1. Heavy Leaded Architectural Crystal Glass (razor-clear with golden internal caustics)
    m, nt, bsdf, out = new_bsdf("Fluted_Crystal_Glass")
    set_inp(bsdf, "Base Color", (0.99, 0.97, 0.93, 1.0))
    set_inp(bsdf, "Metallic", 0.0)
    set_inp(bsdf, "Roughness", 0.008)
    set_inp(bsdf, "IOR", 1.56)
    set_inp(bsdf, "Transmission Weight", 1.0)
    set_inp(bsdf, "Coat Weight", 0.45)
    set_inp(bsdf, "Coat Roughness", 0.008)
    set_inp(bsdf, "Thin Film Thickness", 90.0)
    set_inp(bsdf, "Thin Film IOR", 1.38)

    lp = nt.nodes.new("ShaderNodeLightPath")
    lp.location = (60, 260)
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.location = (220, 260)
    trans.inputs["Color"].default_value = (0.97, 0.92, 0.84, 1.0)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.location = (470, 100)
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
    for lk in list(out.inputs["Surface"].links):
        nt.links.remove(lk)
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["glass"] = m

    # 2. Refined Pale Champagne / Crystal Honey-Rosé Eau de Parfum Liquid (true Volume Absorption!)
    m, nt, bsdf, out = new_bsdf("Amber_Perfume_Liquid")
    set_inp(bsdf, "Base Color", (0.98, 0.87, 0.66, 1.0))
    set_inp(bsdf, "Metallic", 0.0)
    set_inp(bsdf, "Roughness", 0.008)
    set_inp(bsdf, "IOR", 1.37)
    set_inp(bsdf, "Transmission Weight", 0.99)
    set_inp(bsdf, "Emission Color", (0.96, 0.83, 0.60, 1.0))
    set_inp(bsdf, "Emission Strength", 0.028)

    lp = nt.nodes.new("ShaderNodeLightPath")
    lp.location = (60, 260)
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.location = (220, 260)
    trans.inputs["Color"].default_value = (0.98, 0.88, 0.70, 1.0)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.location = (470, 100)
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
    for lk in list(out.inputs["Surface"].links):
        nt.links.remove(lk)
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

    # Delicate luminous champagne volume absorption — harmonizes seamlessly with silky ivory mist!
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.location = (440, -180)
    vol.inputs["Color"].default_value = (0.96, 0.82, 0.56, 1.0)
    vol.inputs["Density"].default_value = 0.85
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    mats["amber_liquid"] = m

    # 3. Satin Brushed 18k Champagne Gold (collar, knurled ring, wide halo ring)
    m, nt, bsdf, _ = new_bsdf("Gold_Satin")
    set_inp(bsdf, "Base Color", (0.94, 0.72, 0.34, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Roughness", 0.15)
    set_inp(bsdf, "Anisotropic", 0.60)
    mats["gold_satin"] = m

    # 4. Mirror Polished 18k Gold (medallion, atomizer, droplets, rings)
    m, nt, bsdf, _ = new_bsdf("Gold_Mirror")
    set_inp(bsdf, "Base Color", (0.98, 0.77, 0.38, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Roughness", 0.038)
    mats["gold_mirror"] = m

    # 4b. Luminous Satin Hot-Foil Champagne Gold Engraving (razor-legible at EVERY camera angle!)
    m, nt, bsdf, _ = new_bsdf("Gold_Plaque_Engraving")
    set_inp(bsdf, "Base Color", (0.99, 0.81, 0.40, 1.0))
    set_inp(bsdf, "Metallic", 0.86)
    set_inp(bsdf, "Roughness", 0.28)
    set_inp(bsdf, "Emission Color", (0.96, 0.76, 0.36, 1.0))
    set_inp(bsdf, "Emission Strength", 0.16)
    mats["gold_engraving"] = m

    # 5. Deep Piano-Black Lacquered Obsidian Cap (razor-sharp gold edge glints, NEVER dull grey!)
    m, nt, bsdf, _ = new_bsdf("Obsidian_Piano")
    set_inp(bsdf, "Base Color", (0.004, 0.004, 0.005, 1.0))
    set_inp(bsdf, "Metallic", 0.05)
    set_inp(bsdf, "Roughness", 0.12)
    set_inp(bsdf, "Specular IOR Level", 0.48)
    set_inp(bsdf, "Coat Weight", 1.0)
    set_inp(bsdf, "Coat Roughness", 0.025)
    mats["obsidian_cap"] = m

    # 6. Ultra-Deep Velvet Matte Jet-Black Label Face (zero pale glare at ANY angle!)
    m, nt, bsdf, _ = new_bsdf("Obsidian_Label_Velvet")
    set_inp(bsdf, "Base Color", (0.003, 0.003, 0.004, 1.0))
    set_inp(bsdf, "Metallic", 0.0)
    set_inp(bsdf, "Roughness", 0.68)
    set_inp(bsdf, "Specular IOR Level", 0.06)
    set_inp(bsdf, "Coat Weight", 0.0)
    mats["obsidian_label"] = m

    # 7. Seamless Dark Smoked Mirror Stage (tight reflection under bottle ONLY — ZERO sweep-light rectangles!)
    m, nt, bsdf, out = new_bsdf("Stage_Mirror_Fade")
    set_inp(bsdf, "Base Color", (0.002, 0.002, 0.002, 1.0))
    set_inp(bsdf, "Metallic", 0.06)
    set_inp(bsdf, "Roughness", 0.07)
    set_inp(bsdf, "Specular IOR Level", 0.28)
    set_inp(bsdf, "Coat Weight", 0.16)
    set_inp(bsdf, "Coat Roughness", 0.04)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-600, -240)
    len_n = nt.nodes.new("ShaderNodeVectorMath")
    len_n.operation = "LENGTH"
    len_n.location = (-380, -240)
    nt.links.new(tc.outputs["Object"], len_n.inputs[0])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.location = (-160, -240)
    mr.clamp = True
    mr.inputs["From Min"].default_value = 0.45
    mr.inputs["From Max"].default_value = 1.48
    mr.inputs["To Min"].default_value = 0.62
    mr.inputs["To Max"].default_value = 0.0
    mr.interpolation_type = "SMOOTHERSTEP"
    nt.links.new(len_n.outputs["Value"], mr.inputs["Value"])

    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.location = (220, -240)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.location = (480, -60)
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    for lk in list(out.inputs["Surface"].links):
        nt.links.remove(lk)
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["stage_floor"] = m

    # 8. Delicate Pearlescent Ivory & Whisper-Champagne Micro-Mist Dew Droplets
    m, nt, bsdf, _ = new_bsdf("Mist_Pearl_White")
    set_inp(bsdf, "Base Color", (1.0, 0.99, 0.97, 1.0))
    set_inp(bsdf, "Metallic", 0.15)
    set_inp(bsdf, "Roughness", 0.08)
    set_inp(bsdf, "Emission Color", (0.99, 0.97, 0.95, 1.0))
    set_inp(bsdf, "Emission Strength", 0.52)
    mats["mist_gold"] = m

    m, nt, bsdf, _ = new_bsdf("Mist_Champagne_Dew")
    set_inp(bsdf, "Base Color", (1.0, 0.95, 0.88, 1.0))
    set_inp(bsdf, "Metallic", 0.05)
    set_inp(bsdf, "Roughness", 0.04)
    set_inp(bsdf, "Transmission Weight", 0.88)
    set_inp(bsdf, "Emission Color", (0.99, 0.94, 0.86, 1.0))
    set_inp(bsdf, "Emission Strength", 0.36)
    mats["mist_amber"] = m

    # 9. Silky Luminous Pearl-Ivory Fragrance Mist Veil (ZERO poison mustard/yellow tint!)
    m = bpy.data.materials.new("Fragrance_Mist_Volume")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (920, 0)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-780, 0)

    # Radial soft falloff (0 at outer boundary -> 1 at core) so mesh bounds are 100% invisible!
    len_v = nt.nodes.new("ShaderNodeVectorMath")
    len_v.operation = "LENGTH"
    len_v.location = (-540, 140)
    nt.links.new(tc.outputs["Object"], len_v.inputs[0])

    mr_rad = nt.nodes.new("ShaderNodeMapRange")
    mr_rad.location = (-320, 140)
    mr_rad.clamp = True
    mr_rad.inputs["From Min"].default_value = 0.08
    mr_rad.inputs["From Max"].default_value = 0.96
    mr_rad.inputs["To Min"].default_value = 1.0
    mr_rad.inputs["To Max"].default_value = 0.0
    mr_rad.interpolation_type = "SMOOTHERSTEP"
    nt.links.new(len_v.outputs["Value"], mr_rad.inputs["Value"])

    # Organic swirling 3D perfume vapor ribbons (curling wisps, NEVER a uniform oval puff!)
    map_n = nt.nodes.new("ShaderNodeMapping")
    map_n.location = (-540, -140)
    map_n.inputs["Scale"].default_value = (1.45, 1.45, 0.90)
    nt.links.new(tc.outputs["Object"], map_n.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-320, -140)
    noise.inputs["Scale"].default_value = 3.4
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.62
    noise.inputs["Distortion"].default_value = 1.15
    nt.links.new(map_n.outputs["Vector"], noise.inputs["Vector"])

    mr_n = nt.nodes.new("ShaderNodeMapRange")
    mr_n.location = (-100, -140)
    mr_n.clamp = True
    mr_n.inputs["From Min"].default_value = 0.43
    mr_n.inputs["From Max"].default_value = 0.80
    mr_n.inputs["To Min"].default_value = 0.0
    mr_n.inputs["To Max"].default_value = 1.0
    mr_n.interpolation_type = "SMOOTHSTEP"
    nt.links.new(noise.outputs["Fac"], mr_n.inputs["Value"])

    # Multiply radial mask * wisp noise * animatable master intensity!
    mul_wisp = nt.nodes.new("ShaderNodeMath")
    mul_wisp.operation = "MULTIPLY"
    mul_wisp.location = (120, 40)
    nt.links.new(mr_rad.outputs["Result"], mul_wisp.inputs[0])
    nt.links.new(mr_n.outputs["Result"], mul_wisp.inputs[1])

    fade_val = nt.nodes.new("ShaderNodeValue")
    fade_val.name = "Mist_Fade"
    fade_val.location = (120, -160)
    fade_val.outputs[0].default_value = 1.0

    mul_master = nt.nodes.new("ShaderNodeMath")
    mul_master.operation = "MULTIPLY"
    mul_master.location = (320, 0)
    nt.links.new(mul_wisp.outputs["Value"], mul_master.inputs[0])
    nt.links.new(fade_val.outputs["Value"], mul_master.inputs[1])

    # Pure sunlit alabaster / pearl-ivory silk fragrance vapor (zero mustard/poison cast!)
    mul_dens = nt.nodes.new("ShaderNodeMath")
    mul_dens.operation = "MULTIPLY"
    mul_dens.location = (500, 120)
    mul_dens.inputs[1].default_value = 0.24
    nt.links.new(mul_master.outputs["Value"], mul_dens.inputs[0])

    mul_emit = nt.nodes.new("ShaderNodeMath")
    mul_emit.operation = "MULTIPLY"
    mul_emit.location = (500, -120)
    mul_emit.inputs[1].default_value = 0.16
    nt.links.new(mul_master.outputs["Value"], mul_emit.inputs[0])

    vol_scat = nt.nodes.new("ShaderNodeVolumeScatter")
    vol_scat.location = (640, 120)
    vol_scat.inputs["Color"].default_value = (0.98, 0.96, 0.94, 1.0)
    vol_scat.inputs["Anisotropy"].default_value = 0.62
    nt.links.new(mul_dens.outputs["Value"], vol_scat.inputs["Density"])

    vol_emit = nt.nodes.new("ShaderNodeEmission")
    vol_emit.location = (640, -120)
    vol_emit.inputs["Color"].default_value = (0.97, 0.95, 0.93, 1.0)
    nt.links.new(mul_emit.outputs["Value"], vol_emit.inputs["Strength"])

    add_vol = nt.nodes.new("ShaderNodeAddShader")
    add_vol.location = (790, 0)
    nt.links.new(vol_scat.outputs["Volume"], add_vol.inputs[0])
    nt.links.new(vol_emit.outputs["Emission"], add_vol.inputs[1])
    nt.links.new(add_vol.outputs["Shader"], out.inputs["Volume"])
    mats["mist_volume"] = m
    mats["mist_fade_node"] = fade_val
    mats["mist_mapping_node"] = map_n

    # 12. Fine Glass Dip Tube
    m, nt, bsdf, _ = new_bsdf("Dip_Tube")
    set_inp(bsdf, "Base Color", (0.94, 0.90, 0.84, 1.0))
    set_inp(bsdf, "Roughness", 0.06)
    set_inp(bsdf, "IOR", 1.48)
    set_inp(bsdf, "Transmission Weight", 0.94)
    mats["dip_tube"] = m

    return mats


# ---------------------------------------------------------------------------
# Architectural Couture Flacon, Liquid, Crown Cap & Atomizer
# ---------------------------------------------------------------------------
def superellipse_pt(ang, rx, ry, power=0.52):
    ca, sa = math.cos(ang), math.sin(ang)
    x = math.copysign(abs(ca) ** power, ca) * rx
    y = math.copysign(abs(sa) ** power, sa) * ry
    return x, y


def create_fluted_bottle(name, col, mat, parent):
    """Sculpted tapered couture bottle with 40 crisp vertical crystal flutes & heavy base slab."""
    bm = bmesh.new()
    n_flutes = 40
    n_seg = 160

    # Slight architectural shoulder-to-base taper (broader couture shoulders -> sleek base!)
    # (z, sx, sy, flute_amp, roundness_power)
    levels = [
        (0.00, 0.84, 0.82, 0.000, 0.56),  # crisp chamfered crystal foot
        (0.09, 0.95, 0.94, 0.018, 0.50),
        (0.24, 0.97, 0.96, 0.056, 0.48),  # thick leaded crystal punt zone
        (0.68, 0.98, 0.97, 0.060, 0.48),
        (1.75, 1.01, 1.00, 0.060, 0.48),
        (2.88, 1.03, 1.01, 0.058, 0.48),  # proud couture shoulders!
        (3.16, 0.99, 0.96, 0.024, 0.54),
        (3.36, 0.82, 0.80, 0.000, 0.68),  # beveled architectural shoulder crown
        (3.48, 0.50, 0.50, 0.000, 0.92),
        (3.56, 0.43, 0.43, 0.000, 1.00),
        (3.92, 0.43, 0.43, 0.000, 1.00),
    ]

    rx_base, ry_base = 1.14, 0.78
    rings = []
    for z, sx, sy, amp, pwr in levels:
        ring = []
        for s in range(n_seg):
            ang = 2.0 * math.pi * s / n_seg
            x0, y0 = superellipse_pt(ang, rx_base * sx, ry_base * sy, pwr)
            is_label_zone = (0.90 <= z <= 2.60) and (math.sin(ang) < -0.78) and (abs(math.cos(ang)) < 0.58)
            local_amp = amp * (0.04 if is_label_zone else 1.0)
            flute = (abs(math.cos(n_flutes * 0.5 * ang)) ** 0.72) * local_amp
            rr = math.hypot(x0, y0)
            if rr > 1e-5:
                x = x0 + (x0 / rr) * flute
                y = y0 + (y0 / rr) * flute
            else:
                x, y = x0, y0
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    bot_c = bm.verts.new((0.0, 0.0, 0.05))  # arched heavy punt
    top_c = bm.verts.new((0.0, 0.0, 3.92))
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        bm.faces.new((bot_c, rings[0][sn], rings[0][s]))
        bm.faces.new((top_c, rings[-1][s], rings[-1][sn]))

    return mesh_from_bm(name, bm, col, mat, parent, smooth=True)


def create_liquid_core(name, col, mat, parent):
    """Deep cognac Eau de Parfum core inside thick crystal walls with concave meniscus."""
    bm = bmesh.new()
    n_seg = 72
    levels = [
        (0.68, 0.78, 0.56),
        (0.80, 0.84, 0.49),
        (1.75, 0.87, 0.48),
        (2.88, 0.89, 0.48),
        (2.96, 0.86, 0.52),
    ]
    rx_base, ry_base = 1.09, 0.73
    rings = []
    for z, sc, pwr in levels:
        ring = []
        for s in range(n_seg):
            ang = 2.0 * math.pi * s / n_seg
            x, y = superellipse_pt(ang, rx_base * sc, ry_base * sc, pwr)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    bot_c = bm.verts.new((0.0, 0.0, 0.68))
    top_c = bm.verts.new((0.0, 0.0, 2.89))  # realistic concave surface meniscus
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        bm.faces.new((bot_c, rings[0][sn], rings[0][s]))
        bm.faces.new((top_c, rings[-1][s], rings[-1][sn]))

    return mesh_from_bm(name, bm, col, mat, parent, smooth=True)


def create_torus_ring(name, major_r, minor_rx, minor_rz, segs_u, segs_v, col, mat, parent,
                      location=(0, 0, 0), rotation=(0, 0, 0)):
    bm = bmesh.new()
    rings = []
    for i in range(segs_u):
        u = 2.0 * math.pi * i / segs_u
        cu, su = math.cos(u), math.sin(u)
        ring = []
        for j in range(segs_v):
            v = 2.0 * math.pi * j / segs_v
            cv, sv = math.cos(v), math.sin(v)
            rr = major_r + minor_rx * cv
            ring.append(bm.verts.new((rr * cu, rr * su, minor_rz * sv)))
        rings.append(ring)
    for i in range(segs_u):
        in_ = (i + 1) % segs_u
        for j in range(segs_v):
            jn = (j + 1) % segs_v
            bm.faces.new((rings[i][j], rings[in_][j], rings[in_][jn], rings[i][jn]))
    return mesh_from_bm(name, bm, col, mat, parent, location=location, rotation=rotation, smooth=True)


def create_couture_cap(name, col, mats, parent):
    """Architectural fluted piano-black obsidian magnetic cap with twin 18k gold crown rings."""
    bm = bmesh.new()
    n_flutes = 24
    n_seg = 96
    # Subtle sculptural flare toward top crown (haute parfumerie silhouette!)
    levels = [
        (3.92, 0.50, 0.000),
        (3.99, 0.55, 0.015),
        (4.10, 0.57, 0.032),
        (5.18, 0.62, 0.036),
        (5.36, 0.61, 0.012),
        (5.46, 0.55, 0.000),
        (5.52, 0.46, 0.000),
    ]
    rings = []
    for z, rad, amp in levels:
        ring = []
        for s in range(n_seg):
            ang = 2.0 * math.pi * s / n_seg
            flute = (abs(math.cos(n_flutes * 0.5 * ang)) ** 0.78) * amp
            r = rad + flute
            ring.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), z)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    bot_c = bm.verts.new((0.0, 0.0, 3.92))
    top_c = bm.verts.new((0.0, 0.0, 5.52))
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        bm.faces.new((bot_c, rings[0][sn], rings[0][s]))
        bm.faces.new((top_c, rings[-1][s], rings[-1][sn]))

    cap = mesh_from_bm(name, bm, col, mats["obsidian_cap"], parent, smooth=True)

    # Lower mirror-gold magnetic trim collar
    create_torus_ring("Cap_Gold_Rim_Bot", 0.585, 0.036, 0.044, 72, 16,
                      col, mats["gold_mirror"], cap, location=(0, 0, 3.98))
    # Upper mirror-gold crown accent ring
    create_torus_ring("Cap_Gold_Rim_Top", 0.575, 0.024, 0.026, 72, 14,
                      col, mats["gold_mirror"], cap, location=(0, 0, 5.44))
    # Top inlaid gold monogram crest medallion
    bm_md = bmesh.new()
    bmesh.ops.create_cone(bm_md, cap_ends=True, segments=64, radius1=0.42, radius2=0.40, depth=0.045)
    mesh_from_bm("Cap_Top_Medallion", bm_md, col, mats["gold_mirror"], cap,
                 location=(0, 0, 5.53), smooth=True, auto_bevel=0.010, edge_split_deg=38)
    return cap


def create_label_plaque(col, mats, parent):
    """Velvet jet-black recessed plaque with double-stepped 18k gold frame & crisp 3D lettering."""
    # Outer mirror gold chamfered frame
    bm_g = bmesh.new()
    bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Diagonal((1.34, 0.056, 1.62, 1.0)))
    plaque = mesh_from_bm("Label_Gold_Frame", bm_g, col, mats["gold_mirror"], parent,
                          location=(0.0, -0.81, 1.78), smooth=False, auto_bevel=0.014, bevel_segs=2)

    # Inner recessed velvet jet-black matte panel (NEVER glares grey!)
    bm_i = bmesh.new()
    bmesh.ops.create_cube(bm_i, size=1.0, matrix=Matrix.Diagonal((1.24, 0.060, 1.52, 1.0)))
    mesh_from_bm("Label_Obsidian_Face", bm_i, col, mats["obsidian_label"], plaque,
                 location=(0.0, -0.012, 0.0), smooth=False, auto_bevel=0.006)

    # Fine inner gold pinstripe frame
    for (w, h, x, z) in [
        (1.06, 0.012, 0.0, 0.64),
        (1.06, 0.012, 0.0, -0.64),
        (0.012, 1.29, -0.53, 0.0),
        (0.012, 1.29, 0.53, 0.0),
    ]:
        bm_p = bmesh.new()
        bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Diagonal((w, 0.010, h, 1.0)))
        mesh_from_bm(f"Label_Pin_{x:.2f}_{z:.2f}", bm_p, col, mats["gold_engraving"], plaque,
                     location=(x, -0.043, z), smooth=False)

    # Raised 3D hot-foil satin champagne-gold typography (crisp & readable at EVERY angle!)
    def add_3d_text(name, body, size, z_off, extrude=0.008, bevel=0.0016, space_char=1.18):
        cu = bpy.data.curves.new(name, type="FONT")
        cu.body = body
        cu.size = size
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        cu.extrude = extrude
        cu.bevel_depth = bevel
        cu.space_character = space_char
        obj = bpy.data.objects.new(name, cu)
        obj.location = (0.0, -0.044, z_off)
        obj.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        link_to_collection(obj, col)
        obj.data.materials.append(mats["gold_engraving"])
        obj.parent = plaque
        return obj

    add_3d_text("Label_Text_Brand", "NOIR D'OR", 0.172, 0.28, extrude=0.009, bevel=0.0018, space_char=1.14)
    add_3d_text("Label_Text_No", "N° 04", 0.140, -0.02, extrude=0.008, bevel=0.0015, space_char=1.20)
    add_3d_text("Label_Text_Sub", "EAU DE PARFUM", 0.078, -0.36, extrude=0.004, bevel=0.0007, space_char=1.22)

    bm_bar = bmesh.new()
    bmesh.ops.create_cube(bm_bar, size=1.0, matrix=Matrix.Diagonal((0.46, 0.010, 0.013, 1.0)))
    mesh_from_bm("Label_Gold_Divider", bm_bar, col, mats["gold_engraving"], plaque,
                 location=(0.0, -0.044, -0.19), smooth=False)
    return plaque


def create_faceted_prism(name, style, radius, height, col, mat, parent, location=(0, 0, 0), rotation=(0, 0, 0)):
    """Razor-sharp architectural faceted crystal or amber prism shard (flat mirror facets!)."""
    bm = bmesh.new()
    if style == "obelisk":
        # Elongated hexagonal double-terminated crystal prism (Baccarat / raw quartz elegance)
        n = 6
        h_body = height * 0.52
        h_tip = height * 0.50
        ring_bot = []
        ring_top = []
        for i in range(n):
            ang = 2.0 * math.pi * i / n
            # Subtle asymmetric architectural proportions so facets catch distinct angles
            r_loc = radius * (1.0 + 0.14 * math.cos(2.0 * ang))
            x, y = r_loc * math.cos(ang), r_loc * math.sin(ang)
            ring_bot.append(bm.verts.new((x * 0.88, y * 0.88, -h_body * 0.5)))
            ring_top.append(bm.verts.new((x * 1.02, y * 1.02, h_body * 0.5)))
        v_bot = bm.verts.new((0.0, 0.0, -h_tip))
        v_top = bm.verts.new((0.0, 0.0, h_tip))
        for i in range(n):
            in_ = (i + 1) % n
            bm.faces.new((ring_bot[i], ring_bot[in_], ring_top[in_], ring_top[i]))
            bm.faces.new((v_bot, ring_bot[in_], ring_bot[i]))
            bm.faces.new((v_top, ring_top[i], ring_top[in_]))
    else:
        # Step-cut architectural crystal octahedron / emerald-cut gem shard
        n = 4
        r_mid = radius * 1.15
        r_cap = radius * 0.45
        z_mid = height * 0.18
        z_cap = height * 0.50
        r_lo, r_hi, r_tlo, r_thi = [], [], [], []
        for i in range(n):
            ang = math.pi * 0.25 + 2.0 * math.pi * i / n
            sx = 1.25 if (i % 2 == 0) else 0.82
            ca, sa = math.cos(ang), math.sin(ang)
            r_lo.append(bm.verts.new((r_mid * sx * ca, r_mid * sa, -z_mid)))
            r_hi.append(bm.verts.new((r_mid * sx * ca, r_mid * sa, z_mid)))
            r_tlo.append(bm.verts.new((r_cap * sx * ca, r_cap * sa, -z_cap)))
            r_thi.append(bm.verts.new((r_cap * sx * ca, r_cap * sa, z_cap)))
        for i in range(n):
            in_ = (i + 1) % n
            bm.faces.new((r_lo[i], r_lo[in_], r_hi[in_], r_hi[i]))
            bm.faces.new((r_hi[i], r_hi[in_], r_thi[in_], r_thi[i]))
            bm.faces.new((r_tlo[i], r_tlo[in_], r_lo[in_], r_lo[i]))
        bm.faces.new(tuple(r_thi))
        bm.faces.new(tuple(reversed(r_tlo)))

    # Flat facets (`smooth=False`) with micro-bevel catch blazing crisp specular edges!
    return mesh_from_bm(
        name, bm, col, mat, parent, location=location, rotation=rotation,
        smooth=False, auto_bevel=radius * 0.045, bevel_segs=1
    )


def create_helical_spring(name, radius, z_bot, z_top, turns, col, mat, parent):
    """Miniature golden compression spring revealed inside the deconstructed atomizer."""
    cu = bpy.data.curves.new(name, type="CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.012
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    steps = turns * 24
    sp.points.add(steps)
    for i in range(steps + 1):
        t = i / steps
        a = t * turns * 2.0 * math.pi
        z = z_bot + (z_top - z_bot) * t
        sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), z, 1.0)
    obj = bpy.data.objects.new(name, cu)
    link_to_collection(obj, col)
    obj.data.materials.append(mat)
    obj.parent = parent
    return obj


# ---------------------------------------------------------------------------
# Build Full Perfume v2 Scene & Chiaroscuro Choreography
# ---------------------------------------------------------------------------
def build_perfume():
    clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS

    mats = build_materials()
    col_prod = get_or_create_collection("Perfume")
    col_studio = get_or_create_collection("Studio")

    turntable = make_empty("Turntable_Root", col_prod)
    cap_layer = make_empty("Cap_Layer", col_prod, parent=turntable)
    pump_layer = make_empty("Pump_Layer", col_prod, parent=turntable)
    orbit_layer = make_empty("Orbit_Layer", col_prod, location=(0.0, 0.0, 3.05))

    # 1. Bottle, Smoked Cognac Liquid Core & Velvet Obsidian Label Plaque
    create_fluted_bottle("Bottle_Glass_Fluted", col_prod, mats["glass"], turntable)
    create_liquid_core("Perfume_Liquid_Amber", col_prod, mats["amber_liquid"], turntable)
    create_label_plaque(col_prod, mats, turntable)

    # 2. Curved Translucent Dip Tube inside cognac liquid
    dt_curve = bpy.data.curves.new("Dip_Tube", type="CURVE")
    dt_curve.dimensions = "3D"
    dt_curve.bevel_depth = 0.030
    dt_curve.bevel_resolution = 4
    dt_curve.resolution_u = 10
    sp = dt_curve.splines.new("NURBS")
    pts = [(0.0, 0.0, 3.72), (0.01, 0.0, 2.65), (0.10, 0.03, 1.48), (0.28, 0.06, 0.72)]
    sp.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        sp.points[i].co = (x, y, z, 1.0)
    sp.use_endpoint_u = True
    sp.order_u = 3
    dt_obj = bpy.data.objects.new("Dip_Tube", dt_curve)
    link_to_collection(dt_obj, col_prod)
    dt_obj.data.materials.append(mats["dip_tube"])
    dt_obj.parent = turntable

    # 3. Stepped Brushed-Gold Atomizer Collar + Compact Seated Spray Actuator (ZERO stretching!)
    bm_col = bmesh.new()
    bmesh.ops.create_cone(bm_col, cap_ends=True, segments=64, radius1=0.52, radius2=0.49, depth=0.46)
    mesh_from_bm("Atomizer_Collar", bm_col, col_prod, mats["gold_satin"], turntable,
                 location=(0, 0, 3.72), smooth=True, auto_bevel=0.022, edge_split_deg=38)
    create_torus_ring("Atomizer_Grip_Ring", 0.515, 0.024, 0.020, 64, 14,
                      col_prod, mats["gold_mirror"], turntable, location=(0, 0, 3.58))

    # Spray pump actuator head stays cleanly seated flush on the collar at ALL frames!
    bm_hd = bmesh.new()
    bmesh.ops.create_cone(bm_hd, cap_ends=True, segments=56, radius1=0.275, radius2=0.268, depth=0.42)
    mesh_from_bm("Atomizer_Pump_Head", bm_hd, col_prod, mats["gold_mirror"], pump_layer,
                 location=(0, 0, 4.14), smooth=True, auto_bevel=0.022, edge_split_deg=38)
    # Recessed jet-black spray nozzle aperture on -Y
    bm_nz = bmesh.new()
    bmesh.ops.create_cone(bm_nz, cap_ends=True, segments=24, radius1=0.064, radius2=0.054, depth=0.04)
    mesh_from_bm("Atomizer_Nozzle", bm_nz, col_prod, mats["obsidian_cap"], pump_layer,
                 location=(0, -0.268, 4.19), rotation=(math.radians(90.0), 0.0, 0.0), smooth=True)

    # 4. Sculpted Piano-Obsidian & Twin-Gold Crown Cap
    create_couture_cap("Cap_Couture_Obsidian", col_prod, mats, cap_layer)

    # 5. Seamless Smoked Obsidian Mirror Floor (tight bottle-only puddle — ZERO strip-light glare!)
    bm_fl = bmesh.new()
    bmesh.ops.create_circle(bm_fl, cap_ends=True, cap_tris=False, segments=96, radius=1.65)
    mesh_from_bm("Chiaroscuro_Floor", bm_fl, col_studio, mats["stage_floor"],
                 location=(0.0, 0.0, -0.003), smooth=True)

    # 6. Pure Minimalist Fragrance Mist Cloud (ZERO floating prism stones!)
    # Layer A: Soft volumetric curling pearl-ivory silk vapor rising cleanly behind the cap
    bm_mv = bmesh.new()
    bmesh.ops.create_uvsphere(bm_mv, u_segments=32, v_segments=20, radius=1.0)
    mist_veil_main = mesh_from_bm(
        "Fragrance_Mist_Veil_Main", bm_mv, col_prod, mats["mist_volume"],
        location=(0.0, 0.55, 4.45), smooth=True
    )
    mist_veil_main.visible_shadow = False
    bm_mv2 = bmesh.new()
    bmesh.ops.create_uvsphere(bm_mv2, u_segments=28, v_segments=18, radius=1.0)
    mist_veil_upper = mesh_from_bm(
        "Fragrance_Mist_Veil_Upper", bm_mv2, col_prod, mats["mist_volume"],
        location=(0.20, 0.72, 5.20), smooth=True
    )
    mist_veil_upper.visible_shadow = False

    # Layer B: 96 ultra-fine pearlescent ivory & champagne micro-mist droplets billowing from nozzle!
    rng = random.Random(408)
    mist_particles = []
    nozzle_origin = (0.0, -0.25, 4.24)
    for i in range(96):
        az = rng.uniform(-math.pi, math.pi)
        spread_r = rng.uniform(0.32, 2.75) ** 0.88
        rise_z = rng.uniform(0.08, 2.45)
        x1 = spread_r * math.cos(az) * 1.15
        y1 = 0.22 + spread_r * math.sin(az) * 0.75
        z1 = 4.18 + rise_z
        x2 = x1 * 1.18 + rng.uniform(-0.18, 0.18)
        y2 = y1 * 1.10 + rng.uniform(-0.12, 0.12)
        z2 = z1 + rng.uniform(0.30, 0.76)
        rad_m = rng.uniform(0.008, 0.021)
        bm_m = bmesh.new()
        bmesh.ops.create_icosphere(bm_m, subdivisions=2, radius=rad_m)
        m_mat = mats["mist_gold"] if (i % 3 != 0) else mats["mist_amber"]
        m_obj = mesh_from_bm(f"Mist_Micro_{i:02d}", bm_m, col_prod, m_mat, location=nozzle_origin, smooth=True)
        t_delay = rng.randint(0, 12)
        mist_particles.append((m_obj, nozzle_origin, (x1, y1, z1), (x2, y2, z2), t_delay))

    # -----------------------------------------------------------------------
    # World Studio Slits (Camera sees pure #000000; fluted glass & gold see
    # razor-thin molten gold light slits against deep chiaroscuro shadow!)
    # -----------------------------------------------------------------------
    world = bpy.data.worlds.new("PerfumeStudioWorld")
    scene.world = world
    wnt = world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wout.location = (640, 0)

    bg_cam = wnt.nodes.new("ShaderNodeBackground")
    bg_cam.location = (220, 180)
    bg_cam.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    bg_cam.inputs["Strength"].default_value = 0.0

    tc = wnt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-740, -100)
    wave = wnt.nodes.new("ShaderNodeTexWave")
    wave.location = (-500, -100)
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 3.2
    wave.inputs["Distortion"].default_value = 0.08
    wnt.links.new(tc.outputs["Generated"], wave.inputs["Vector"])

    ramp = wnt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-260, -100)
    el = ramp.color_ramp.elements
    el[0].position = 0.52
    el[0].color = (0.005, 0.004, 0.003, 1.0)  # wide deep shadow bands -> dramatic crystal contrast!
    el[1].position = 0.86
    el[1].color = (1.0, 0.68, 0.24, 1.0)      # razor-sharp molten golden reflection slits!
    e_hi = ramp.color_ramp.elements.new(0.95)
    e_hi.color = (1.0, 0.94, 0.82, 1.0)
    wnt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])

    bg_refl = wnt.nodes.new("ShaderNodeBackground")
    bg_refl.location = (220, -80)
    bg_refl.inputs["Strength"].default_value = 1.15
    wnt.links.new(ramp.outputs["Color"], bg_refl.inputs["Color"])

    lp_w = wnt.nodes.new("ShaderNodeLightPath")
    lp_w.location = (200, 320)
    mix_w = wnt.nodes.new("ShaderNodeMixShader")
    mix_w.location = (440, 60)
    wnt.links.new(lp_w.outputs["Is Camera Ray"], mix_w.inputs["Fac"])
    wnt.links.new(bg_refl.outputs["Background"], mix_w.inputs[1])
    wnt.links.new(bg_cam.outputs["Background"], mix_w.inputs[2])
    wnt.links.new(mix_w.outputs["Shader"], wout.inputs["Surface"])

    # -----------------------------------------------------------------------
    # Synchronized Dual Sweeping Chiaroscuro Light Rig (NO floor glare blob!)
    # -----------------------------------------------------------------------
    def add_area_light(name, loc, target, energy, color, sx, sy, spread_deg=55.0):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        lo.visible_camera = False
        link_to_collection(lo, col_studio)
        return lo

    # Sweeping twin champagne strips orbit smoothly around the fluted crystal!
    light_pivot = make_empty("Sweep_Light_Pivot", col_studio, location=(0, 0, 2.4))
    sweep_key_l = add_area_light("Key_Gold_Sweep_L", (-8.4, -4.8, 3.8), (0, 0, 2.3),
                                 900.0, (1.0, 0.91, 0.78), 1.2, 10.5, 48)
    sweep_key_l.parent = light_pivot

    sweep_rim_r = add_area_light("Rim_Gold_Sweep_R", (8.2, 4.6, 4.6), (0, 0, 2.8),
                                 720.0, (0.98, 0.96, 0.92), 1.0, 11.5, 52)
    sweep_rim_r.parent = light_pivot

    # Pure luminous champagne-ivory bottle-heart backlight (illuminates pale liquid & silky ivory mist!)
    add_area_light("Backlight_Amber_High", (0.0, 7.4, 3.0), (0, 0, 1.75),
                   560.0, (1.0, 0.93, 0.82), 2.2, 4.2, 48)

    # Soft front-left golden key ignites the 3D satin champagne-gold NOIR D'OR engraving
    add_area_light("Label_Gold_Key", (-3.8, -10.2, 3.8), (0, -0.8, 1.8),
                   310.0, (1.0, 0.90, 0.72), 2.8, 3.6, 54)

    # Overhead rim kiss highlights the fluted obsidian cap crown & gold medallion
    add_area_light("Cap_Crown_Top", (1.2, -2.6, 10.4), (0, 0, 5.2),
                   320.0, (1.0, 0.88, 0.68), 3.4, 2.6, 56)

    # -----------------------------------------------------------------------
    # Camera + Track-To
    # -----------------------------------------------------------------------
    cam_target = make_empty("Camera_Target", col_studio, location=(0.0, 0.0, 2.60))
    cam_data = bpy.data.cameras.new("PerfumeCamera")
    cam_data.lens = 68.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 150.0
    cam_data.dof.use_dof = False

    cam_obj = bpy.data.objects.new("PerfumeCamera", cam_data)
    link_to_collection(cam_obj, col_studio)
    scene.camera = cam_obj
    tr = cam_obj.constraints.new("TRACK_TO")
    tr.target = cam_target
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"

    # -----------------------------------------------------------------------
    # Sensual Chiaroscuro Scroll Choreography (1 -> 120)
    # -----------------------------------------------------------------------
    # Turntable dramatic 3/4 showcase sweep
    set_key(turntable, "rotation_euler", 1, Euler((0, 0, math.radians(-20))))
    set_key(turntable, "rotation_euler", 14, Euler((0, 0, math.radians(-17))))
    set_key(turntable, "rotation_euler", 54, Euler((0, 0, math.radians(40))))
    set_key(turntable, "rotation_euler", 84, Euler((0, 0, math.radians(22))))
    set_key(turntable, "rotation_euler", 116, Euler((0, 0, math.radians(14))))
    set_key(turntable, "rotation_euler", TOTAL_FRAMES, Euler((0, 0, math.radians(12))))

    # Heavy fluted obsidian cap lifts cleanly +1.68 with graceful 28° twist (generous headroom!)
    set_key(cap_layer, "location", 1, (0, 0, 0.0))
    set_key(cap_layer, "location", 14, (0, 0, 0.0))
    set_key(cap_layer, "location", 52, (0, 0, 1.68))
    set_key(cap_layer, "location", 86, (0, 0, 1.68))
    set_key(cap_layer, "location", 112, (0, 0, 0.0))
    set_key(cap_layer, "location", TOTAL_FRAMES, (0, 0, 0.0))

    set_key(cap_layer, "rotation_euler", 1, Euler((0, 0, 0.0)))
    set_key(cap_layer, "rotation_euler", 14, Euler((0, 0, 0.0)))
    set_key(cap_layer, "rotation_euler", 52, Euler((0, 0, math.radians(-28))))
    set_key(cap_layer, "rotation_euler", 86, Euler((0, 0, math.radians(-42))))
    set_key(cap_layer, "rotation_euler", 112, Euler((0, 0, 0.0)))
    set_key(cap_layer, "rotation_euler", TOTAL_FRAMES, Euler((0, 0, 0.0)))

    # Spray head stays solidly seated flush on collar (ZERO awkward stretching!)
    pump_layer.location = (0, 0, 0.0)

    # Sweeping champagne light rig glides smoothly 180° across every crystal flute!
    set_key(light_pivot, "rotation_euler", 1, Euler((0, 0, math.radians(-10))), interp="LINEAR")
    set_key(light_pivot, "rotation_euler", TOTAL_FRAMES, Euler((0, 0, math.radians(175))), interp="LINEAR")

    # Volumetric golden fragrance mist veil billows upward as atomizer clears & fades cleanly on close!
    mist_fade = mats["mist_fade_node"].outputs[0]
    for f, v in [(1, 0.0), (24, 0.0), (42, 0.85), (60, 1.0), (84, 0.92), (104, 0.0), (TOTAL_FRAMES, 0.0)]:
        mist_fade.default_value = v
        mist_fade.keyframe_insert(data_path="default_value", frame=f)

    # Gently drift the noise texture upward so the fragrance vapor curls organically!
    mist_loc = mats["mist_mapping_node"].inputs["Location"]
    mist_loc.default_value = (0.0, 0.0, 0.0)
    mist_loc.keyframe_insert(data_path="default_value", frame=24)
    mist_loc.default_value = (0.25, -0.15, -1.65)
    mist_loc.keyframe_insert(data_path="default_value", frame=104)

    # Place golden mist veils gracefully BEHIND the floating obsidian cap so cap stays razor-crisp black!
    set_key(mist_veil_main, "location", 24, (0.0, 0.45, 4.42))
    set_key(mist_veil_main, "location", 56, (-0.20, 0.65, 5.10))
    set_key(mist_veil_main, "location", 92, (0.25, 0.75, 5.55))
    set_key(mist_veil_main, "scale", 1, (0.01, 0.01, 0.01))
    set_key(mist_veil_main, "scale", 24, (0.25, 0.25, 0.25))
    set_key(mist_veil_main, "scale", 56, (2.65, 1.15, 1.50))
    set_key(mist_veil_main, "scale", 92, (3.10, 1.25, 1.85))
    set_key(mist_veil_main, "scale", 108, (0.01, 0.01, 0.01))

    set_key(mist_veil_upper, "location", 28, (0.18, 0.72, 4.65))
    set_key(mist_veil_upper, "location", 62, (0.48, 0.90, 5.55))
    set_key(mist_veil_upper, "location", 96, (-0.32, 0.95, 6.05))
    set_key(mist_veil_upper, "scale", 1, (0.01, 0.01, 0.01))
    set_key(mist_veil_upper, "scale", 28, (0.20, 0.20, 0.20))
    set_key(mist_veil_upper, "scale", 62, (2.40, 1.05, 1.30))
    set_key(mist_veil_upper, "scale", 96, (2.85, 1.15, 1.55))
    set_key(mist_veil_upper, "scale", 108, (0.01, 0.01, 0.01))

    # 64 fine golden & amber micro-mist droplets spray outward and drift gently upward!
    for m_obj, p_orig, p_mid, p_high, delay in mist_particles:
        f_start = 22 + delay
        f_peak = min(66, f_start + 30)
        f_hold = min(92, f_peak + 24)
        f_end = 108

        set_key(m_obj, "scale", 1, (0.001, 0.001, 0.001))
        set_key(m_obj, "scale", f_start, (0.001, 0.001, 0.001))
        set_key(m_obj, "scale", f_start + 8, (1.0, 1.0, 1.0))
        set_key(m_obj, "scale", f_hold, (0.92, 0.92, 0.92))
        set_key(m_obj, "scale", f_end, (0.001, 0.001, 0.001))
        set_key(m_obj, "scale", TOTAL_FRAMES, (0.001, 0.001, 0.001))

        set_key(m_obj, "location", 1, p_orig)
        set_key(m_obj, "location", f_start, p_orig)
        set_key(m_obj, "location", f_peak, p_mid)
        set_key(m_obj, "location", f_hold, p_high)
        set_key(m_obj, "location", f_end, p_orig)
        set_key(m_obj, "location", TOTAL_FRAMES, p_orig)

    # Cinema camera arcs smoothly higher & wider during orbital reveal (balanced headroom throughout!)
    set_key(cam_obj, "location", 1, (0.0, -22.6, 3.25))
    set_key(cam_obj, "location", 14, (0.4, -22.9, 3.45))
    set_key(cam_obj, "location", 54, (-1.7, -29.6, 5.10))
    set_key(cam_obj, "location", 86, (1.7, -29.2, 4.85))
    set_key(cam_obj, "location", 98, (0.85, -27.2, 4.20))
    set_key(cam_obj, "location", 114, (0.0, -22.6, 3.25))
    set_key(cam_obj, "location", TOTAL_FRAMES, (0.0, -22.4, 3.15))

    set_key(cam_target, "location", 1, (0.0, 0.0, 2.60))
    set_key(cam_target, "location", 54, (0.0, 0.0, 3.48))
    set_key(cam_target, "location", 86, (0.0, 0.0, 3.42))
    set_key(cam_target, "location", 98, (0.0, 0.0, 3.18))
    set_key(cam_target, "location", 114, (0.0, 0.0, 2.60))

    # -----------------------------------------------------------------------
    # Cycles CUDA Render Settings
    # -----------------------------------------------------------------------
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.028
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 6
    scene.cycles.volume_bounces = 0
    scene.cycles.volume_step_rate = 1.2
    scene.cycles.volume_max_steps = 64
    scene.cycles.sample_clamp_indirect = 8.0

    cprefs = bpy.context.preferences.addons.get("cycles")
    if cprefs:
        for backend in ("CUDA", "CPU"):
            try:
                cprefs.preferences.compute_device_type = backend
                cprefs.preferences.get_devices()
                found = False
                for d in cprefs.preferences.devices:
                    if d.type == backend:
                        d.use = True
                        found = True
                    else:
                        d.use = False
                if found:
                    scene.cycles.device = "GPU" if backend == "CUDA" else "CPU"
                    try:
                        scene.cycles.denoiser = "OPENIMAGEDENOISE"
                    except Exception:
                        pass
                    print(f"[INFO] Enabled Cycles backend: {backend}")
                    break
            except Exception as e:
                print(f"[WARN] Backend {backend} failed: {e}")

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -0.15

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 92

    os.makedirs(SCRIPT_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[DONE] Saved {BLEND_OUT} with {len(bpy.data.objects)} objects and {TOTAL_FRAMES} frames.")


if __name__ == "__main__":
    build_perfume()
