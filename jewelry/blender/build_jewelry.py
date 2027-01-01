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
BLEND_OUT = os.path.join(SCRIPT_DIR, "luxury_jewelry.blend")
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
    emp.empty_display_size = 0.2
    emp.empty_display_type = "PLAIN_AXES"
    emp.location = location
    emp.rotation_euler = rotation
    link_to_collection(emp, col)
    if parent is not None:
        emp.parent = parent
    return emp


def mesh_from_bm(name, bm, col, mat=None, parent=None, location=(0, 0, 0), rotation=(0, 0, 0),
                 smooth=True, auto_bevel=0.0, bevel_segs=2, edge_split_deg=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    else:
        mesh.polygons.foreach_set("use_smooth", [False] * len(mesh.polygons))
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
# Haute Joaillerie Materials (Dispersive Cycles Diamond + Platinum + Rose Gold)
# ---------------------------------------------------------------------------
def build_materials():
    mats = {}

    def new_mat(name):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (720, 0)
        return m, nt, out

    def new_bsdf(name):
        m, nt, out = new_mat(name)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (280, 0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf, out

    def set_inp(node, k, v):
        if k in node.inputs:
            node.inputs[k].default_value = v

    # 1. Real RGB-Dispersive Diamond (authentic fire + razor-sharp white brilliance!)
    m, nt, out = new_mat("Diamond_Dispersive")
    g_r = nt.nodes.new("ShaderNodeBsdfGlass")
    g_g = nt.nodes.new("ShaderNodeBsdfGlass")
    g_b = nt.nodes.new("ShaderNodeBsdfGlass")
    g_r.location = (-160, 220)
    g_g.location = (-160, 0)
    g_b.location = (-160, -220)

    # Authentic diamond Abbe dispersion spread: dazzling white brilliance + crisp blue/amber fire!
    g_r.inputs["Color"].default_value = (1.0, 0.0, 0.0, 1.0)
    g_r.inputs["Roughness"].default_value = 0.0
    g_r.inputs["IOR"].default_value = 2.398

    g_g.inputs["Color"].default_value = (0.0, 1.0, 0.0, 1.0)
    g_g.inputs["Roughness"].default_value = 0.0
    g_g.inputs["IOR"].default_value = 2.418

    g_b.inputs["Color"].default_value = (0.0, 0.0, 1.0, 1.0)
    g_b.inputs["Roughness"].default_value = 0.0
    g_b.inputs["IOR"].default_value = 2.452

    add1 = nt.nodes.new("ShaderNodeAddShader")
    add1.location = (80, 100)
    add2 = nt.nodes.new("ShaderNodeAddShader")
    add2.location = (260, 0)
    nt.links.new(g_r.outputs["BSDF"], add1.inputs[0])
    nt.links.new(g_g.outputs["BSDF"], add1.inputs[1])
    nt.links.new(add1.outputs["Shader"], add2.inputs[0])
    nt.links.new(g_b.outputs["BSDF"], add2.inputs[1])

    # Mirror-sharp pure crystal crown specular flashes (zero hazy dulling!)
    gl_top = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_top.location = (260, -210)
    gl_top.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    gl_top.inputs["Roughness"].default_value = 0.002

    mix_spec = nt.nodes.new("ShaderNodeMixShader")
    mix_spec.location = (430, -20)
    mix_spec.inputs["Fac"].default_value = 0.20
    nt.links.new(add2.outputs["Shader"], mix_spec.inputs[1])
    nt.links.new(gl_top.outputs["BSDF"], mix_spec.inputs[2])

    # Transparent shadow rays so diamonds never cast dead black shadows on prongs/gallery
    lp = nt.nodes.new("ShaderNodeLightPath")
    lp.location = (260, 260)
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.location = (430, 180)
    trans.inputs["Color"].default_value = (0.94, 0.96, 1.0, 1.0)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    mix_sh.location = (580, 40)
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_spec.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    mats["diamond"] = m

    # Watch-grade procedural micro-brushing helper (exact noble horology sheen!)
    def add_watch_brush(nt, bsdf, base_rough, rough_span, scale_vec, bump_strength=0.045,
                        radial=False, wave_scale=42.0):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.location = (-820, -140)
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.location = (-620, -140)
        mp.inputs["Scale"].default_value = scale_vec
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

        if radial:
            tex = nt.nodes.new("ShaderNodeTexWave")
            tex.location = (-360, -140)
            tex.wave_type = "RINGS"
            tex.rings_direction = "Y"  # concentric along ring finger axis!
            tex.inputs["Scale"].default_value = wave_scale
            tex.inputs["Distortion"].default_value = 0.75
            tex.inputs["Detail"].default_value = 6.0
            nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
            src = tex.outputs["Fac"]
        else:
            tex = nt.nodes.new("ShaderNodeTexNoise")
            tex.location = (-360, -140)
            tex.inputs["Scale"].default_value = 48.0
            tex.inputs["Detail"].default_value = 8.0
            tex.inputs["Roughness"].default_value = 0.6
            nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
            src = tex.outputs["Fac"]

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.location = (-110, -140)
        mr.inputs["To Min"].default_value = max(0.03, base_rough - rough_span)
        mr.inputs["To Max"].default_value = min(0.95, base_rough + rough_span)
        nt.links.new(src, mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.location = (60, -280)
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.005
        nt.links.new(src, bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Watch-Grade Mirror Polished 18k Champagne-Yellow Gold (outer shank, prongs, halo, cathedral)
    # Exact noble metallic approach from Watch's RoseGold_Polished — crisp, never plastic or neon!
    m, nt, bsdf, _ = new_bsdf("Gold_18k_Polished")
    set_inp(bsdf, "Base Color", (0.89, 0.70, 0.39, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Roughness", 0.068)
    mats["platinum"] = m

    # 3. Watch-Grade Anisotropic Brushed 18k Gold
    m, nt, bsdf, _ = new_bsdf("Gold_18k_Brushed")
    set_inp(bsdf, "Base Color", (0.83, 0.64, 0.35, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Anisotropic", 0.58)
    add_watch_brush(nt, bsdf, 0.21, 0.075, (1.0, 1.0, 1.0), bump_strength=0.042, radial=True, wave_scale=44.0)
    mats["platinum_satin"] = m

    # 4. Watch-Grade Satin Brushed 22k Gold (telescoping inner comfort sleeve & gallery contrast!)
    m, nt, bsdf, _ = new_bsdf("Gold_22k_Brushed")
    set_inp(bsdf, "Base Color", (0.86, 0.60, 0.29, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Anisotropic", 0.62)
    add_watch_brush(nt, bsdf, 0.21, 0.075, (1.0, 1.0, 1.0), bump_strength=0.046, radial=True, wave_scale=48.0)
    mats["rose_gold"] = m

    # 5. Subtle Linear Satin Warm 22k Gold
    m, nt, bsdf, _ = new_bsdf("Gold_22k_Satin")
    set_inp(bsdf, "Base Color", (0.80, 0.55, 0.26, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Anisotropic", 0.55)
    add_watch_brush(nt, bsdf, 0.24, 0.08, (2.0, 48.0, 48.0), bump_strength=0.048, radial=False)
    mats["rose_gold_satin"] = m

    # 6. Pigeon-Blood Hidden Couture Ruby (inner secret signature gem!)
    m, nt, bsdf, _ = new_bsdf("Ruby_Couture")
    set_inp(bsdf, "Base Color", (0.92, 0.03, 0.18, 1.0))
    set_inp(bsdf, "Metallic", 0.0)
    set_inp(bsdf, "Roughness", 0.015)
    set_inp(bsdf, "IOR", 1.77)
    set_inp(bsdf, "Transmission Weight", 0.94)
    set_inp(bsdf, "Emission Color", (0.92, 0.04, 0.20, 1.0))
    set_inp(bsdf, "Emission Strength", 0.40)
    mats["ruby"] = m

    # 7. Subtle Champagne / Diamond Dust Glint Material
    m, nt, bsdf, _ = new_bsdf("Dust_Sparkle")
    set_inp(bsdf, "Base Color", (1.0, 0.96, 0.90, 1.0))
    set_inp(bsdf, "Metallic", 0.4)
    set_inp(bsdf, "Roughness", 0.05)
    set_inp(bsdf, "Emission Color", (0.96, 0.94, 0.90, 1.0))
    set_inp(bsdf, "Emission Strength", 2.4)
    mats["sparkle"] = m

    return mats


# ---------------------------------------------------------------------------
# Exact Tolkowsky 58-Facet Round Brilliant-Cut Diamond Builder
# ---------------------------------------------------------------------------
def build_brilliant_diamond_mesh(name, radius=0.60, n_main=8):
    """Mathematically accurate round brilliant-cut diamond mesh (flat-faceted!)."""
    bm = bmesh.new()
    r = radius
    n_girdle = n_main * 2  # 16

    # Ideal Tolkowsky proportions
    r_table = 0.56 * r
    z_table = 0.32 * r
    z_g_top = 0.018 * r
    z_g_bot = -0.018 * r
    r_star = 0.78 * r
    z_star = 0.175 * r
    r_pav_mid = 0.24 * r
    z_pav_mid = -0.58 * r
    z_culet = -0.86 * r

    # Rings
    table_v = []
    star_v = []
    g_top_v = []
    g_bot_v = []
    pav_mid_v = []

    step_main = 2.0 * math.pi / n_main
    step_girdle = 2.0 * math.pi / n_girdle

    for i in range(n_main):
        a_main = i * step_main
        a_half = a_main + 0.5 * step_main
        table_v.append(bm.verts.new((r_table * math.cos(a_main), r_table * math.sin(a_main), z_table)))
        star_v.append(bm.verts.new((r_star * math.cos(a_half), r_star * math.sin(a_half), z_star)))
        pav_mid_v.append(bm.verts.new((r_pav_mid * math.cos(a_half), r_pav_mid * math.sin(a_half), z_pav_mid)))

    for j in range(n_girdle):
        a_g = j * step_girdle
        ca, sa = math.cos(a_g), math.sin(a_g)
        g_top_v.append(bm.verts.new((r * ca, r * sa, z_g_top)))
        g_bot_v.append(bm.verts.new((r * ca, r * sa, z_g_bot)))

    culet = bm.verts.new((0.0, 0.0, z_culet))

    # 1. Table octagon
    bm.faces.new(table_v)

    for i in range(n_main):
        in_ = (i + 1) % n_main
        ip = (i - 1) % n_main
        g_main = 2 * i
        g_half = 2 * i + 1
        g_next = (2 * i + 2) % n_girdle

        # 2. Star facet (triangle between two adjacent table verts & star mid)
        bm.faces.new((table_v[i], star_v[i], table_v[in_]))

        # 3. Crown bezel / kite facet (quad: table_i, star_prev, girdle_main, star_i)
        bm.faces.new((table_v[i], star_v[ip], g_top_v[g_main], star_v[i]))

        # 4. Two upper girdle facets per sector
        bm.faces.new((star_v[i], g_top_v[g_main], g_top_v[g_half]))
        bm.faces.new((star_v[i], g_top_v[g_half], g_top_v[g_next]))

        # 5. Pavilion lower girdle facets
        bm.faces.new((g_bot_v[g_main], pav_mid_v[i], g_bot_v[g_half]))
        bm.faces.new((g_bot_v[g_half], pav_mid_v[i], g_bot_v[g_next]))

        # 6. Pavilion main kite facet (meets culet cleanly!)
        bm.faces.new((g_bot_v[g_main], pav_mid_v[ip], culet, pav_mid_v[i]))

    # 7. Crisp narrow girdle band facets
    for j in range(n_girdle):
        jn = (j + 1) % n_girdle
        bm.faces.new((g_top_v[j], g_bot_v[j], g_bot_v[jn], g_top_v[jn]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set("use_smooth", [False] * len(mesh.polygons))
    mesh.update()
    return mesh


def spawn_diamond_instance(name, mesh_data, scale_val, col, mat, parent, location=(0, 0, 0), rotation=(0, 0, 0)):
    obj = bpy.data.objects.new(name, mesh_data)
    obj.location = location
    obj.rotation_euler = rotation
    obj.scale = (scale_val, scale_val, scale_val)
    link_to_collection(obj, col)
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    return obj


# ---------------------------------------------------------------------------
# Sculpted Ring Band, Cathedral, Prongs, Halo, Gallery
# ---------------------------------------------------------------------------
def create_ring_band(name, r_in, r_out_bot, r_out_top, w_bot, w_top, profile_curve,
                     a_start, a_end, segs, col, mat, parent, close_ring=True, bevel_w=0.0):
    """Build a smooth rounded comfort-fit ring band in the XZ plane (hole along Y axis)."""
    bm = bmesh.new()
    rings = []
    n_prof = 48  # ultra-smooth cross-section eliminates longitudinal specular ridges on liquid gold!

    count = segs if close_ring else segs + 1
    for i in range(count):
        t = i / segs
        ang = a_start + (a_end - a_start) * t
        # Peak factor at top (+Z, ang = pi/2)
        top_fac = 0.5 + 0.5 * math.sin(ang)
        blend = top_fac ** profile_curve
        r_out = r_out_bot + (r_out_top - r_out_bot) * blend
        hw = 0.5 * (w_bot + (w_top - w_bot) * blend)
        r_mid = 0.5 * (r_in + r_out)
        hr = 0.5 * (r_out - r_in)

        ca, sa = math.cos(ang), math.sin(ang)
        ring = []
        for s in range(n_prof):
            pa = 2.0 * math.pi * s / n_prof
            # Silky court-shape cross-section (continuous curvature for unbroken liquid gold sheen!)
            cp, sp = math.cos(pa), math.sin(pa)
            rx = math.copysign(abs(cp) ** 0.88, cp) * hr
            ry = math.copysign(abs(sp) ** 0.90, sp) * hw
            rad = r_mid + rx
            ring.append(bm.verts.new((rad * ca, ry, rad * sa)))
        rings.append(ring)

    n_rings = len(rings)
    limit = n_rings if close_ring else n_rings - 1
    for i in range(limit):
        r0 = rings[i]
        r1 = rings[(i + 1) % n_rings]
        for s in range(n_prof):
            sn = (s + 1) % n_prof
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    if not close_ring:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])

    return mesh_from_bm(name, bm, col, mat, parent, smooth=True, auto_bevel=bevel_w)


def create_curved_prong(name, angle_rad, r_base, z_base, r_mid, z_mid, r_girdle, z_girdle,
                        r_tip, z_tip, col, mat, parent):
    """Tapered sculpted claw prong hugging a round brilliant diamond girdle."""
    curve_data = bpy.data.curves.new(name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 1.0
    curve_data.bevel_resolution = 4
    curve_data.resolution_u = 10
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new("NURBS")
    pts = [
        (r_base, z_base, 0.044),
        (r_mid, z_mid, 0.042),
        (r_girdle, z_girdle, 0.036),
        (r_tip, z_tip, 0.022),
    ]
    spline.points.add(len(pts) - 1)
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    for i, (rad, zp, thick) in enumerate(pts):
        spline.points[i].co = (rad * ca, rad * sa, zp, 1.0)
        spline.points[i].radius = thick
    spline.use_endpoint_u = True
    spline.order_u = 3

    obj = bpy.data.objects.new(name, curve_data)
    link_to_collection(obj, col)
    obj.data.materials.append(mat)
    obj.parent = parent
    return obj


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


def create_micro_prong(name, radius, height, col, mat, parent, location=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=radius)
    for v in bm.verts:
        v.co.z *= (height / max(radius, 1e-4))
    return mesh_from_bm(name, bm, col, mat, parent, location=location, smooth=True)


# ---------------------------------------------------------------------------
# Main Assembly & Animation
# ---------------------------------------------------------------------------
def build_jewelry():
    clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS

    mats = build_materials()
    col_ring = get_or_create_collection("Ring")
    col_studio = get_or_create_collection("Studio")

    root = make_empty("RingRoot", col_ring)

    # Layer anchors (all at (0,0,0) assembled; exploded smoothly along Z / X!)
    layer_center_dia = make_empty("Layer_Center_Diamond", col_ring, parent=root)
    layer_crown = make_empty("Layer_Crown_Prongs", col_ring, parent=root)
    layer_halo = make_empty("Layer_Halo_Pave", col_ring, parent=root)
    layer_gallery = make_empty("Layer_RoseGold_Gallery", col_ring, parent=root)
    layer_shoulders_l = make_empty("Layer_Shoulders_L", col_ring, parent=root)
    layer_shoulders_r = make_empty("Layer_Shoulders_R", col_ring, parent=root)
    layer_band = make_empty("Layer_Platinum_Band", col_ring, parent=root)
    layer_liner = make_empty("Layer_RoseGold_Liner", col_ring, parent=root)
    layer_dust = make_empty("Layer_Diamond_Dust", col_ring, parent=root)

    # Shared exact Tolkowsky diamond mesh datablocks (1 hero + 1 pavé instance)
    dia_hero_mesh = build_brilliant_diamond_mesh("Mesh_Diamond_Hero", radius=0.62, n_main=8)
    dia_pave_mesh = build_brilliant_diamond_mesh("Mesh_Diamond_Pave", radius=0.14, n_main=8)

    # 1. Centerpiece Solitaire Brilliant Diamond (at Z = 1.88)
    hero_dia = spawn_diamond_instance(
        "Solitaire_Diamond", dia_hero_mesh, 1.0, col_ring, mats["diamond"],
        layer_center_dia, location=(0.0, 0.0, 1.88)
    )

    # 2. Sculpted 6-Prong Platinum Tulip Crown hugging the diamond girdle
    for i in range(6):
        ang = math.radians(i * 60.0 + 30.0)
        create_curved_prong(
            f"Crown_Prong_{i}", ang,
            r_base=0.22, z_base=1.24,
            r_mid=0.47, z_mid=1.50,
            r_girdle=0.648, z_girdle=1.88,
            r_tip=0.545, z_tip=2.03,
            col=col_ring, mat=mats["platinum"], parent=layer_crown
        )
    # Delicate platinum crown base collar holding all 6 prongs
    create_torus_ring(
        "Crown_Base_Collar", major_r=0.23, minor_rx=0.045, minor_rz=0.055,
        segs_u=48, segs_v=14, col=col_ring, mat=mats["platinum"], parent=layer_crown,
        location=(0.0, 0.0, 1.24)
    )

    # 3. 16-Stone Pavé Halo Collar (individually animated to bloom radially outward!)
    halo_frame = create_torus_ring(
        "Halo_Platinum_Rim_Outer", major_r=0.90, minor_rx=0.070, minor_rz=0.078,
        segs_u=72, segs_v=16, col=col_ring, mat=mats["platinum"], parent=layer_halo,
        location=(0.0, 0.0, 1.72)
    )
    create_torus_ring(
        "Halo_RoseGold_Under_Seat", major_r=0.80, minor_rx=0.052, minor_rz=0.055,
        segs_u=72, segs_v=16, col=col_ring, mat=mats["rose_gold"], parent=layer_halo,
        location=(0.0, 0.0, 1.63)
    )

    halo_stones = []
    n_halo = 16
    r_halo_stones = 0.895
    for i in range(n_halo):
        ang = 2.0 * math.pi * i / n_halo
        ca, sa = math.cos(ang), math.sin(ang)
        st_loc = (r_halo_stones * ca, r_halo_stones * sa, 1.79)
        st_rot = Euler((math.radians(-16.0) * sa, math.radians(16.0) * ca, ang))
        emp_h = make_empty(f"Halo_Stone_Node_{i}", col_ring, parent=layer_halo,
                           location=st_loc, rotation=st_rot)
        spawn_diamond_instance(f"Halo_Diamond_{i}", dia_pave_mesh, 1.0, col_ring, mats["diamond"], emp_h)
        # Tiny shared micro-bead prongs between halo stones
        a_mid = ang + math.pi / n_halo
        create_micro_prong(
            f"Halo_Bead_{i}", radius=0.032, height=0.042, col=col_ring, mat=mats["platinum"],
            parent=layer_halo, location=((r_halo_stones + 0.085) * math.cos(a_mid),
                                         (r_halo_stones + 0.085) * math.sin(a_mid), 1.81)
        )
        create_micro_prong(
            f"Halo_Bead_In_{i}", radius=0.026, height=0.036, col=col_ring, mat=mats["platinum"],
            parent=layer_halo, location=((r_halo_stones - 0.11) * math.cos(a_mid),
                                         (r_halo_stones - 0.11) * math.sin(a_mid), 1.82)
        )
        halo_stones.append((emp_h, r_halo_stones, ca, sa))

    # 4. 18k Rose-Gold Sculpted Gallery Bridge + Twin Secret Signature Rubies
    create_torus_ring(
        "Gallery_Gold_Ring_Top", major_r=0.58, minor_rx=0.048, minor_rz=0.042,
        segs_u=64, segs_v=14, col=col_ring, mat=mats["rose_gold"], parent=layer_gallery,
        location=(0.0, 0.0, 1.46)
    )
    create_torus_ring(
        "Gallery_Gold_Ring_Bot", major_r=0.38, minor_rx=0.042, minor_rz=0.040,
        segs_u=56, segs_v=14, col=col_ring, mat=mats["rose_gold"], parent=layer_gallery,
        location=(0.0, 0.0, 1.18)
    )
    # 8 curved rose-gold filigree ribs connecting lower seat up to gallery ring
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        create_curved_prong(
            f"Gallery_Filigree_{i}", ang,
            r_base=0.38, z_base=1.18,
            r_mid=0.52, z_mid=1.32,
            r_girdle=0.59, z_girdle=1.46,
            r_tip=0.78, z_tip=1.62,
            col=col_ring, mat=mats["rose_gold"], parent=layer_gallery
        )
    # Two secret couture pigeon-blood rubies nestled at ±Y on the under-gallery!
    for sgn, lbl in ((1, "Front"), (-1, "Back")):
        create_torus_ring(
            f"Secret_Ruby_Bezel_{lbl}", major_r=0.088, minor_rx=0.025, minor_rz=0.025,
            segs_u=28, segs_v=10, col=col_ring, mat=mats["rose_gold"], parent=layer_gallery,
            location=(0.0, sgn * 0.56, 1.38), rotation=(math.radians(90.0), 0.0, 0.0)
        )
        spawn_diamond_instance(
            f"Secret_Ruby_{lbl}", dia_pave_mesh, 0.58, col_ring, mats["ruby"],
            layer_gallery, location=(0.0, sgn * 0.58, 1.38),
            rotation=(math.radians(-sgn * 90.0), 0.0, 0.0)
        )

    # 5. Outer Sculpted 18k Gold Band (substantial couture Cathedral Shank)
    create_ring_band(
        "Band_Platinum_Outer",
        r_in=1.03, r_out_bot=1.22, r_out_top=1.35,
        w_bot=0.29, w_top=0.41, profile_curve=1.25,
        a_start=math.radians(102.0), a_end=math.radians(438.0),
        segs=128, col=col_ring, mat=mats["platinum"], parent=layer_band, close_ring=False
    )
    # Fuller sculpted cathedral shoulders tapering seamlessly into the band
    for side in (-1, 1):
        curve_data = bpy.data.curves.new(f"Cathedral_Arm_{side}", type="CURVE")
        curve_data.dimensions = "3D"
        curve_data.bevel_depth = 1.0
        curve_data.bevel_resolution = 5
        curve_data.resolution_u = 12
        curve_data.use_fill_caps = True
        spline = curve_data.splines.new("NURBS")
        sx = 1.0 if side > 0 else -1.0
        pts = [
            (sx * 1.24, 0.0, 0.44, 0.026),
            (sx * 1.18, 0.0, 0.78, 0.062),
            (sx * 1.04, 0.0, 1.24, 0.058),
            (sx * 0.74, 0.0, 1.62, 0.046),
        ]
        spline.points.add(len(pts) - 1)
        for i, (px, py, pz, rad) in enumerate(pts):
            spline.points[i].co = (px, py, pz, 1.0)
            spline.points[i].radius = rad
        spline.use_endpoint_u = True
        spline.order_u = 3
        arm_obj = bpy.data.objects.new(f"Cathedral_Arm_{side}", curve_data)
        link_to_collection(arm_obj, col_ring)
        arm_obj.data.materials.append(mats["platinum"])
        arm_obj.parent = layer_band

    # 6. Inner 22k Burnished Gold Signature Comfort-Fit Liner Sleeve (slides coaxially out along -Y finger axis!)
    create_ring_band(
        "Band_RoseGold_Inner_Liner",
        r_in=0.94, r_out_bot=1.022, r_out_top=1.024,
        w_bot=0.31, w_top=0.33, profile_curve=1.0,
        a_start=0.0, a_end=2.0 * math.pi,
        segs=128, col=col_ring, mat=mats["rose_gold"], parent=layer_liner, close_ring=True
    )

    # 7. Pavé Shoulder Accent Diamonds (6 per flank = 12 total, gracefully floating outward when exploded!)
    for side, parent_emp, lbl in ((1, layer_shoulders_r, "R"), (-1, layer_shoulders_l, "L")):
        # Angles running up each shoulder toward the cathedral
        angles_deg = [18, 29, 40, 51, 61, 70]
        for idx, ad in enumerate(angles_deg):
            ang = math.radians(ad if side > 0 else 180.0 - ad)
            top_fac = (0.5 + 0.5 * math.sin(ang)) ** 1.25
            r_out = 1.22 + (1.35 - 1.22) * top_fac
            ca, sa = math.cos(ang), math.sin(ang)
            sc = 0.78 - idx * 0.045
            normal_ang = math.pi * 0.5 - ang
            spawn_diamond_instance(
                f"Shoulder_Dia_{lbl}_{idx}", dia_pave_mesh, sc, col_ring, mats["diamond"],
                parent_emp, location=((r_out + 0.015) * ca, 0.0, (r_out + 0.015) * sa),
                rotation=(0.0, normal_ang, 0.0)
            )
            for y_s in (-1, 1):
                create_micro_prong(
                    f"Shoulder_Bead_{lbl}_{idx}_{y_s}", radius=0.025 * sc, height=0.032 * sc,
                    col=col_ring, mat=mats["platinum"], parent=parent_emp,
                    location=((r_out + 0.012) * ca, y_s * 0.095 * sc, (r_out + 0.012) * sa)
                )

    # -----------------------------------------------------------------------
    # Watch-Grade Dark Studio World + Transmission-Only Diamond Sparkle Dome:
    # - Camera rays -> Pure #000000 black
    # - Gold metal (Glossy/Diffuse rays) -> Subtle dark watch studio room
    #   (0.012, 0.013, 0.018, strength 0.55) so directional warm/cool strip lights
    #   sculpt razor-crisp noble metallic contrast just like CALIBER S-01!
    # - Diamonds (Transmission rays) -> Crisp high-contrast sparkle dome!
    # -----------------------------------------------------------------------
    world = bpy.data.worlds.new("JewelryStudioWorld")
    scene.world = world
    wnt = world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wout.location = (860, 0)

    # 1) Camera Ray -> Pure #000000 black
    bg_cam = wnt.nodes.new("ShaderNodeBackground")
    bg_cam.location = (380, 260)
    bg_cam.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    bg_cam.inputs["Strength"].default_value = 0.0

    # 2) Subtle Dark Studio Environment for Metals (exact Watch recipe with gentle lower silhouette lift!)
    bg_metal = wnt.nodes.new("ShaderNodeBackground")
    bg_metal.location = (380, 80)
    bg_metal.inputs["Color"].default_value = (0.020, 0.022, 0.028, 1.0)
    bg_metal.inputs["Strength"].default_value = 0.65

    # 3) Ultra-Crisp High-Contrast Diamond Sparkle Dome (for ALL rays bouncing inside diamonds!)
    tc_w = wnt.nodes.new("ShaderNodeTexCoord")
    tc_w.location = (-780, -180)
    wave = wnt.nodes.new("ShaderNodeTexWave")
    wave.location = (-540, -180)
    wave.wave_type = "BANDS"
    wave.bands_direction = "DIAGONAL"
    wave.inputs["Scale"].default_value = 2.6
    wave.inputs["Distortion"].default_value = 0.18
    wave.inputs["Detail"].default_value = 1.2
    wnt.links.new(tc_w.outputs["Generated"], wave.inputs["Vector"])

    ramp_dia = wnt.nodes.new("ShaderNodeValToRGB")
    ramp_dia.location = (-240, -180)
    de = ramp_dia.color_ramp.elements
    de[0].position = 0.28
    de[0].color = (0.025, 0.028, 0.038, 1.0)     # crisp dark scintillation contrast for hearts & arrows!
    de[1].position = 0.56
    de[1].color = (1.0, 1.0, 1.0, 1.0)           # pure ice-white blinding diamond softbox ribs!
    d_mid = ramp_dia.color_ramp.elements.new(0.43)
    d_mid.color = (0.94, 0.96, 1.0, 1.0)
    wnt.links.new(wave.outputs["Fac"], ramp_dia.inputs["Fac"])

    bg_dia = wnt.nodes.new("ShaderNodeBackground")
    bg_dia.location = (380, -140)
    bg_dia.inputs["Strength"].default_value = 2.65
    wnt.links.new(ramp_dia.outputs["Color"], bg_dia.inputs["Color"])

    lp_w = wnt.nodes.new("ShaderNodeLightPath")
    lp_w.location = (60, 400)

    # Catch internal diamond TIR bounces (Transmission Depth > 0) AND direct Transmission rays!
    gt_depth = wnt.nodes.new("ShaderNodeMath")
    gt_depth.operation = "GREATER_THAN"
    gt_depth.location = (240, 290)
    gt_depth.inputs[1].default_value = 0.0
    wnt.links.new(lp_w.outputs["Transmission Depth"], gt_depth.inputs[0])

    max_dia = wnt.nodes.new("ShaderNodeMath")
    max_dia.operation = "MAXIMUM"
    max_dia.location = (390, 240)
    wnt.links.new(lp_w.outputs["Is Transmission Ray"], max_dia.inputs[0])
    wnt.links.new(gt_depth.outputs["Value"], max_dia.inputs[1])

    mix_gt = wnt.nodes.new("ShaderNodeMixShader")
    mix_gt.location = (560, -20)
    wnt.links.new(max_dia.outputs["Value"], mix_gt.inputs["Fac"])
    wnt.links.new(bg_metal.outputs["Background"], mix_gt.inputs[1])
    wnt.links.new(bg_dia.outputs["Background"], mix_gt.inputs[2])

    mix_cam = wnt.nodes.new("ShaderNodeMixShader")
    mix_cam.location = (710, 80)
    wnt.links.new(lp_w.outputs["Is Camera Ray"], mix_cam.inputs["Fac"])
    wnt.links.new(mix_gt.outputs["Shader"], mix_cam.inputs[1])
    wnt.links.new(bg_cam.outputs["Background"], mix_cam.inputs[2])
    wnt.links.new(mix_cam.outputs["Shader"], wout.inputs["Surface"])

    def add_area_light(name, loc, target, energy, color, sx, sy, spread_deg=65.0):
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

    # Watch-grade Warm-vs-Cool directional strip rig (exact noble horology metal contrast!)
    add_area_light("Key_Strip_Warm", (-8.5, -5.8, 6.4), (0, 0, 0.7), 620.0, (1.0, 0.94, 0.86), 1.9, 9.8, 66)
    add_area_light("Rim_Strip_Cool", (8.4, 5.0, 5.2), (0, 0, 0.7), 720.0, (0.76, 0.87, 1.0), 1.6, 10.6, 64)
    add_area_light("Kicker_Gold", (7.2, -6.6, -1.8), (0, 0, 0.2), 420.0, (1.0, 0.84, 0.62), 3.0, 6.8, 76)
    add_area_light("Rim_Lower_Right_Cool", (8.2, -3.2, -4.0), (0.6, 0.0, -0.8), 320.0, (0.82, 0.90, 1.0), 2.8, 6.0, 78)
    add_area_light("Overhead_Fill", (0.2, -1.4, 10.0), (0, 0, 1.0), 260.0, (0.95, 0.97, 1.0), 6.8, 5.0, 92)
    add_area_light("Front_Soft_Cool", (-6.8, -8.5, 0.4), (0, -0.5, 0.1), 240.0, (0.90, 0.94, 1.0), 2.2, 7.6, 76)
    add_area_light("Rear_Rim_Warm", (-4.8, 7.6, -0.8), (0, 0, 0.2), 460.0, (0.98, 0.92, 0.84), 2.8, 8.4, 74)

    # Crisp narrow Watch-style reflection cards carve clean specular edges across gold & diamonds!
    def add_refl_card(name, loc, target, sx, sy, color, strength):
        bm_c = bmesh.new()
        bmesh.ops.create_grid(bm_c, x_segments=1, y_segments=1, size=0.5)
        me = bpy.data.materials.new(f"Mat_{name}")
        ent = me.node_tree
        ent.nodes.clear()
        eo = ent.nodes.new("ShaderNodeOutputMaterial")
        em = ent.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color, 1.0)
        em.inputs["Strength"].default_value = strength
        ent.links.new(em.outputs["Emission"], eo.inputs["Surface"])
        card = mesh_from_bm(name, bm_c, col_studio, me, location=loc, smooth=False)
        card.scale = (sx, sy, 1.0)
        card.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        card.visible_camera = False
        card.visible_shadow = False
        return card

    add_refl_card("ReflCard_LeftWhite", (-9.2, 0.8, 1.8), (0, 0, 0.5), 1.35, 10.5, (0.95, 0.97, 1.0), 1.45)
    add_refl_card("ReflCard_TopWarm", (2.4, -5.2, 8.8), (0, 0, 0.6), 7.2, 0.95, (1.0, 0.91, 0.80), 1.20)
    add_refl_card("ReflCard_LowWhite", (-1.5, -7.2, -4.6), (0, -0.4, -0.3), 5.6, 1.15, (0.92, 0.95, 1.0), 1.05)

    # -----------------------------------------------------------------------
    # Camera + Track-To Empty
    # -----------------------------------------------------------------------
    cam_target = make_empty("Camera_Target", col_studio, location=(0.0, 0.0, 0.45))
    cam_data = bpy.data.cameras.new("JewelryCamera")
    cam_data.lens = 65.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 150.0
    cam_data.dof.use_dof = False  # Keep EVERY diamond facet & prong tack-sharp!

    cam_obj = bpy.data.objects.new("JewelryCamera", cam_data)
    link_to_collection(cam_obj, col_studio)
    scene.camera = cam_obj
    tr = cam_obj.constraints.new("TRACK_TO")
    tr.target = cam_target
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"

    # -----------------------------------------------------------------------
    # Keyframe Choreography (1 -> 120, silky bloom & orbit!)
    # -----------------------------------------------------------------------
    def animate_loc(emp, p_closed, p_open, lead=0):
        f1 = max(1, 16 + lead)
        f2 = min(58, 54 + lead)
        f3 = max(84, 88 - lead)
        f4 = min(118, 114 - lead)
        set_key(emp, "location", 1, p_closed)
        set_key(emp, "location", f1, p_closed)
        set_key(emp, "location", f2, p_open)
        set_key(emp, "location", f3, p_open)
        set_key(emp, "location", f4, p_closed)
        set_key(emp, "location", TOTAL_FRAMES, p_closed)

    animate_loc(layer_center_dia, (0, 0, 0.0), (0, 0, 1.48), lead=-2)
    animate_loc(layer_crown,      (0, 0, 0.0), (0, 0, 0.78), lead=-1)
    animate_loc(layer_halo,       (0, 0, 0.0), (0, 0, 0.34), lead=0)
    animate_loc(layer_gallery,    (0, 0, 0.0), (0, 0, -0.10), lead=1)
    animate_loc(layer_shoulders_l, (0, 0, 0.0), (-0.48, 0, 0.14), lead=0)
    animate_loc(layer_shoulders_r, (0, 0, 0.0), (0.48, 0, 0.14), lead=0)
    animate_loc(layer_band,       (0, 0, 0.0), (0, 0, -0.18), lead=1)
    # Match layer_band's Z offset & lead=1 so the coaxial 22k sleeve slides straight out the -Y finger hole with ZERO clipping!
    animate_loc(layer_liner,      (0, 0, 0.0), (0, -1.08, -0.18), lead=1)

    # Individual halo stones bloom radially outward like a crown blossom!
    for emp_h, r0, ca, sa in halo_stones:
        r_exp = r0 * 1.24
        animate_loc(emp_h, (r0 * ca, r0 * sa, 1.79), (r_exp * ca, r_exp * sa, 1.88), lead=0)

    # Solitaire diamond gracefully rotates so Tolkowsky facets flash prismatic fire throughout scroll!
    set_key(hero_dia, "rotation_euler", 1, Euler((0, 0, 0.0)), interp="LINEAR")
    set_key(hero_dia, "rotation_euler", TOTAL_FRAMES, Euler((0, 0, math.radians(180.0))), interp="LINEAR")

    # Gentle diamond-dust drift
    set_key(layer_dust, "rotation_euler", 1, Euler((0, 0, 0.0)), interp="LINEAR")
    set_key(layer_dust, "rotation_euler", TOTAL_FRAMES, Euler((0, 0, math.radians(48.0))), interp="LINEAR")

    # RingRoot theatrical poise & orbit (stays crisp 3/4 view so circular band & crown ALWAYS read!)
    set_key(root, "rotation_euler", 1, Euler((math.radians(24), math.radians(-8), math.radians(-26))))
    set_key(root, "rotation_euler", 16, Euler((math.radians(22), math.radians(-6), math.radians(-22))))
    set_key(root, "rotation_euler", 54, Euler((math.radians(16), math.radians(-2), math.radians(24))))
    set_key(root, "rotation_euler", 74, Euler((math.radians(12), math.radians(4), math.radians(58))))
    set_key(root, "rotation_euler", 88, Euler((math.radians(14), math.radians(2), math.radians(42))))
    set_key(root, "rotation_euler", 116, Euler((math.radians(24), math.radians(6), math.radians(26))))
    set_key(root, "rotation_euler", TOTAL_FRAMES, Euler((math.radians(24), math.radians(4), math.radians(24))))

    # Camera elevated gracefully to showcase the sparkling 58-facet diamond table & 16-stone halo!
    set_key(cam_obj, "location", 1, (0.0, -13.2, 5.2))
    set_key(cam_obj, "location", 16, (0.2, -13.6, 5.4))
    set_key(cam_obj, "location", 54, (-0.2, -19.8, 6.2))
    set_key(cam_obj, "location", 74, (0.4, -19.6, 5.6))
    set_key(cam_obj, "location", 88, (0.2, -19.6, 5.8))
    set_key(cam_obj, "location", 116, (0.0, -13.1, 5.0))
    set_key(cam_obj, "location", TOTAL_FRAMES, (0.0, -13.0, 4.9))

    set_key(cam_target, "location", 1, (0.0, 0.0, 0.48))
    set_key(cam_target, "location", 54, (0.0, 0.0, 0.78))
    set_key(cam_target, "location", 74, (0.0, 0.0, 0.72))
    set_key(cam_target, "location", 116, (0.0, 0.0, 0.48))

    # -----------------------------------------------------------------------
    # Cycles CUDA Render Settings (balanced for fast preview & sparkling fire)
    # -----------------------------------------------------------------------
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.max_bounces = 14
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 5
    scene.cycles.transmission_bounces = 12
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.sample_clamp_indirect = 14.0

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
    scene.render.image_settings.quality = 88

    os.makedirs(SCRIPT_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[DONE] Saved {BLEND_OUT} with {len(bpy.data.objects)} objects and {TOTAL_FRAMES} frames.")


if __name__ == "__main__":
    build_jewelry()
