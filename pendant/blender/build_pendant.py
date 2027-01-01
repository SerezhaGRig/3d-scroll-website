import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler


# ---------------------------------------------------------------------------
# Configuration — MAISON CÉLESTE · Royal Ceylon Sapphire Pear-Drop Pendant
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND_OUT = os.path.join(SCRIPT_DIR, "luxury_pendant.blend")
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
    emp.empty_display_size = 0.22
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
# Parametric Haute Joaillerie Pear-Drop Curve (tip at +Z, plump belly at -Z)
# ---------------------------------------------------------------------------
def pear_xz(t, scale=1.0, expand=0.0):
    """Graceful textbook 1.52:1 pear silhouette in XZ plane (normal faces -Y)."""
    # t = 0 is top sharp tip; t = pi is bottom rounded belly
    sin_t = math.sin(t)
    cos_t = math.cos(t)
    # Tapered tear-drop width envelope
    w_env = (1.0 - 0.56 * cos_t) ** 0.72
    x = 0.565 * sin_t * w_env * scale
    z = (0.94 * cos_t + 0.08 * math.cos(2.0 * t)) * scale

    if abs(expand) > 1e-6:
        # Approximate outward normal via finite difference
        dt = 1e-3
        x1 = 0.565 * math.sin(t + dt) * ((1.0 - 0.56 * math.cos(t + dt)) ** 0.72) * scale
        z1 = (0.94 * math.cos(t + dt) + 0.08 * math.cos(2.0 * (t + dt))) * scale
        tx, tz = x1 - x, z1 - z
        tl = math.hypot(tx, tz) or 1.0
        # CCW winding in XZ -> outward normal is (tz, -tx) when t goes 0->2pi clockwise in XZ?
        # Check t=pi/2: x>0, dx/dt~0, dz/dt<0 -> (tz, -tx) = (-, 0) inward! So outward is (-tz, tx).
        nx, nz = -tz / tl, tx / tl
        x += nx * expand
        z += nz * expand
    return x, z


def pear_normal_xz(t, scale=1.0):
    dt = 2e-3
    x0, z0 = pear_xz(t - dt, scale=scale)
    x1, z1 = pear_xz(t + dt, scale=scale)
    tx, tz = x1 - x0, z1 - z0
    tl = math.hypot(tx, tz) or 1.0
    return -tz / tl, tx / tl


def pear_arc_samples(count, scale=1.0, expand=0.0, half_offset=True):
    """Arc-length resampled pear perimeter points; half_offset flanks the top eyelet symmetrically."""
    dense = 720
    pts = []
    cum = [0.0]
    for i in range(dense + 1):
        t = 2.0 * math.pi * i / dense
        pts.append((t, *pear_xz(t, scale=scale, expand=expand)))
        if i > 0:
            dx = pts[i][1] - pts[i - 1][1]
            dz = pts[i][2] - pts[i - 1][2]
            cum.append(cum[-1] + math.hypot(dx, dz))
    total = cum[-1]
    out = []
    j = 0
    for k in range(count):
        target = (((k + 0.5) if half_offset else k) / count) * total
        while j < dense - 1 and cum[j + 1] < target:
            j += 1
        seg = max(1e-8, cum[j + 1] - cum[j])
        frac = (target - cum[j]) / seg
        t = pts[j][0] + frac * (pts[j + 1][0] - pts[j][0])
        x = pts[j][1] + frac * (pts[j + 1][1] - pts[j][1])
        z = pts[j][2] + frac * (pts[j + 1][2] - pts[j][2])
        out.append((t, x, z))
    return out


# ---------------------------------------------------------------------------
# Cool-Luxury Materials: Royal Ceylon Sapphire + Platinum 950 + Fiery Diamonds
# ---------------------------------------------------------------------------
def build_materials():
    mats = {}

    def new_mat(name):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (760, 0)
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

    # 1. Royal Ceylon Sapphire (deep velvety Kashmir-to-Ceylon royal blue, IOR 1.77)
    m, nt, bsdf, out = new_bsdf("Sapphire_Ceylon")
    set_inp(bsdf, "Base Color", (0.08, 0.30, 0.96, 1.0))
    set_inp(bsdf, "Metallic", 0.0)
    set_inp(bsdf, "Roughness", 0.003)
    set_inp(bsdf, "IOR", 1.77)
    set_inp(bsdf, "Transmission Weight", 1.0)
    set_inp(bsdf, "Coat Weight", 0.55)
    set_inp(bsdf, "Coat Roughness", 0.002)
    set_inp(bsdf, "Emission Color", (0.02, 0.16, 0.78, 1.0))
    set_inp(bsdf, "Emission Strength", 0.014)

    lp = nt.nodes.new("ShaderNodeLightPath")
    lp.location = (180, 260)
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.location = (340, 240)
    trans.inputs["Color"].default_value = (0.16, 0.44, 0.98, 1.0)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    mix_sh.location = (540, 60)
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
    for lk in list(out.inputs["Surface"].links):
        nt.links.remove(lk)
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])

    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.location = (440, -180)
    vol.inputs["Color"].default_value = (0.03, 0.22, 0.94, 1.0)
    vol.inputs["Density"].default_value = 3.45
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    mats["sapphire"] = m

    # 2. Fiery Icy-White Dispersive Brilliant Diamonds
    m, nt, out = new_mat("Diamond_Dispersive")
    g_r = nt.nodes.new("ShaderNodeBsdfGlass")
    g_g = nt.nodes.new("ShaderNodeBsdfGlass")
    g_b = nt.nodes.new("ShaderNodeBsdfGlass")
    g_r.location = (-160, 220)
    g_g.location = (-160, 0)
    g_b.location = (-160, -220)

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

    gl_top = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_top.location = (260, -210)
    gl_top.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    gl_top.inputs["Roughness"].default_value = 0.002

    mix_spec = nt.nodes.new("ShaderNodeMixShader")
    mix_spec.location = (430, -20)
    mix_spec.inputs["Fac"].default_value = 0.22
    nt.links.new(add2.outputs["Shader"], mix_spec.inputs[1])
    nt.links.new(gl_top.outputs["BSDF"], mix_spec.inputs[2])

    lp = nt.nodes.new("ShaderNodeLightPath")
    lp.location = (260, 260)
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.location = (430, 180)
    trans.inputs["Color"].default_value = (0.95, 0.97, 1.0, 1.0)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    mix_sh.location = (580, 40)
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_spec.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    mats["diamond"] = m

    # Watch-grade micro-brushing helper
    def add_brush(nt, bsdf, base_rough, rough_span, wave_scale=52.0, bump_str=0.032):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.location = (-780, -140)
        tex = nt.nodes.new("ShaderNodeTexWave")
        tex.location = (-420, -140)
        tex.wave_type = "BANDS"
        tex.bands_direction = "X"
        tex.inputs["Scale"].default_value = wave_scale
        tex.inputs["Distortion"].default_value = 0.55
        tex.inputs["Detail"].default_value = 4.5
        nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.location = (-130, -140)
        mr.inputs["To Min"].default_value = max(0.03, base_rough - rough_span)
        mr.inputs["To Max"].default_value = min(0.95, base_rough + rough_span)
        nt.links.new(tex.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.location = (70, -260)
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.004
        nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Mirror-Polished Platinum 950 (wires, claws, halo, V-bail, snake chain!)
    m, nt, bsdf, _ = new_bsdf("Platinum_950_Mirror")
    set_inp(bsdf, "Base Color", (0.91, 0.925, 0.96, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Roughness", 0.056)
    mats["pt_mirror"] = m

    # 4. Satin-Brushed White Gold / Platinum Contrast (rear star gallery, micro hinge pin)
    m, nt, bsdf, _ = new_bsdf("Platinum_950_Brushed")
    set_inp(bsdf, "Base Color", (0.81, 0.835, 0.89, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Anisotropic", 0.56)
    add_brush(nt, bsdf, 0.165, 0.055, wave_scale=54.0, bump_str=0.032)
    mats["pt_brushed"] = m

    # 5. Seamless Micro-Articulated Liquid-Platinum Snake Chain Shader
    m, nt, bsdf, _ = new_bsdf("Platinum_Snake_Chain")
    set_inp(bsdf, "Base Color", (0.92, 0.935, 0.965, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Roughness", 0.072)
    tc_s = nt.nodes.new("ShaderNodeTexCoord")
    tc_s.location = (-740, -140)
    w_s = nt.nodes.new("ShaderNodeTexWave")
    w_s.location = (-440, -140)
    w_s.wave_type = "BANDS"
    w_s.bands_direction = "X"
    w_s.inputs["Scale"].default_value = 62.0
    w_s.inputs["Distortion"].default_value = 0.08
    w_s.inputs["Detail"].default_value = 2.0
    nt.links.new(tc_s.outputs["Object"], w_s.inputs["Vector"])
    b_s = nt.nodes.new("ShaderNodeBump")
    b_s.location = (-80, -180)
    b_s.inputs["Strength"].default_value = 0.18
    b_s.inputs["Distance"].default_value = 0.008
    nt.links.new(w_s.outputs["Fac"], b_s.inputs["Height"])
    nt.links.new(b_s.outputs["Normal"], bsdf.inputs["Normal"])
    mats["pt_snake"] = m

    return mats


# ---------------------------------------------------------------------------
# Faceted Pear-Cut Sapphire, Tolkowsky Diamonds & Delicate Openwork Platinum
# ---------------------------------------------------------------------------
def build_pear_brilliant_sapphire(name, col, mat, parent, location=(0, 0, 0), scale=1.0):
    """Authentic multi-tier faceted pear-cut Ceylon sapphire (table facing -Y)."""
    bm = bmesh.new()
    n_seg = 16
    # Tiers from table (-Y front) -> crown star -> girdle -> 2 pavilion tiers -> crisp culet keel (+Y back)
    tiers = [
        # (y, pear_scale, rot_phase)
        (-0.24, 0.56, 0.0),
        (-0.15, 0.78, 0.5),
        (-0.025, 1.00, 0.0),
        (0.025, 1.00, 0.0),
        (0.24, 0.70, 0.5),
        (0.46, 0.34, 0.0),
    ]
    rings = []
    for y, sc, phase in tiers:
        ring = []
        for i in range(n_seg):
            t = 2.0 * math.pi * (i + phase) / n_seg
            x, z = pear_xz(t, scale=sc * scale)
            # Slight downward shift on inner tiers balances the sharp top pear tip optically!
            z_bal = z - (1.0 - sc) * 0.09 * scale
            ring.append(bm.verts.new((x, y * scale, z_bal)))
        rings.append(ring)

    # Connect faceted quads / triangulated star bands for crisp diamond-style scintillation
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(n_seg):
            in_ = (i + 1) % n_seg
            if k == 2:
                # Thin flat girdle band
                bm.faces.new((r0[i], r0[in_], r1[in_], r1[i]))
            else:
                # Brilliant triangle facets instead of curved quads!
                bm.faces.new((r0[i], r0[in_], r1[i]))
                bm.faces.new((r0[in_], r1[in_], r1[i]))

    # Flat table face facing -Y
    bm.faces.new(tuple(rings[0]))

    # Sharp culet slightly low toward belly center (+Y back)
    culet = bm.verts.new((0.0, 0.62 * scale, -0.10 * scale))
    lr = rings[-1]
    for i in range(n_seg):
        in_ = (i + 1) % n_seg
        bm.faces.new((lr[i], lr[in_], culet))

    return mesh_from_bm(
        name, bm, col, mat, parent, location=location,
        smooth=False, auto_bevel=0.004, bevel_segs=1
    )


def build_brilliant_diamond_mesh(name, radius=0.102, n_main=8):
    bm = bmesh.new()
    r = radius
    n_girdle = n_main * 2
    r_table, z_table = 0.56 * r, 0.32 * r
    z_g_top, z_g_bot = 0.018 * r, -0.018 * r
    r_star, z_star = 0.78 * r, 0.175 * r
    r_pav_mid, z_pav_mid = 0.24 * r, -0.58 * r
    z_culet = -0.86 * r

    table_v, star_v, pav_mid_v, g_top_v, g_bot_v = [], [], [], [], []
    step_main = 2.0 * math.pi / n_main
    step_girdle = 2.0 * math.pi / n_girdle

    for i in range(n_main):
        a = i * step_main
        ah = a + 0.5 * step_main
        table_v.append(bm.verts.new((r_table * math.cos(a), r_table * math.sin(a), z_table)))
        star_v.append(bm.verts.new((r_star * math.cos(ah), r_star * math.sin(ah), z_star)))
        pav_mid_v.append(bm.verts.new((r_pav_mid * math.cos(ah), r_pav_mid * math.sin(ah), z_pav_mid)))
    for j in range(n_girdle):
        ag = j * step_girdle
        ca, sa = math.cos(ag), math.sin(ag)
        g_top_v.append(bm.verts.new((r * ca, r * sa, z_g_top)))
        g_bot_v.append(bm.verts.new((r * ca, r * sa, z_g_bot)))
    culet = bm.verts.new((0.0, 0.0, z_culet))

    bm.faces.new(table_v)
    for i in range(n_main):
        in_ = (i + 1) % n_main
        ip = (i - 1) % n_main
        gm, gh, gn = 2 * i, 2 * i + 1, (2 * i + 2) % n_girdle
        bm.faces.new((table_v[i], star_v[i], table_v[in_]))
        bm.faces.new((table_v[i], star_v[ip], g_top_v[gm], star_v[i]))
        bm.faces.new((star_v[i], g_top_v[gm], g_top_v[gh]))
        bm.faces.new((star_v[i], g_top_v[gh], g_top_v[gn]))
        bm.faces.new((g_bot_v[gm], pav_mid_v[i], g_bot_v[gh]))
        bm.faces.new((g_bot_v[gh], pav_mid_v[i], g_bot_v[gn]))
        bm.faces.new((g_bot_v[gm], pav_mid_v[ip], culet, pav_mid_v[i]))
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


def spawn_diamond(name, mesh_data, scale_val, col, mat, parent, location=(0, 0, 0), rotation=(math.radians(90.0), 0.0, 0.0)):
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


def create_pear_wire_loop(name, scale, expand, y_pos, tube_r, col, mat, parent, segs_u=84, segs_v=14):
    """Sleek continuous mirror-platinum tubular pear loop in XZ plane."""
    bm = bmesh.new()
    rings = []
    for i in range(segs_u):
        t = 2.0 * math.pi * i / segs_u
        cx, cz = pear_xz(t, scale=scale, expand=expand)
        nx, nz = pear_normal_xz(t, scale=scale)
        ring = []
        for j in range(segs_v):
            v = 2.0 * math.pi * j / segs_v
            cv, sv = math.cos(v), math.sin(v)
            ring.append(bm.verts.new((cx + tube_r * cv * nx, y_pos + tube_r * sv, cz + tube_r * cv * nz)))
        rings.append(ring)
    for i in range(segs_u):
        in_ = (i + 1) % segs_u
        for j in range(segs_v):
            jn = (j + 1) % segs_v
            bm.faces.new((rings[i][j], rings[in_][j], rings[in_][jn], rings[i][jn]))
    return mesh_from_bm(name, bm, col, mat, parent, smooth=True)


def create_curved_tube(name, pts_xyzr, col, mat, parent, res_u=14, bev_res=5):
    cu = bpy.data.curves.new(name, type="CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = bev_res
    cu.resolution_u = res_u
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts_xyzr) - 1)
    for i, (px, py, pz, r) in enumerate(pts_xyzr):
        sp.points[i].co = (px, py, pz, 1.0)
        sp.points[i].radius = r
    sp.use_endpoint_u = True
    sp.order_u = min(3, len(pts_xyzr))
    obj = bpy.data.objects.new(name, cu)
    link_to_collection(obj, col)
    obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    return obj


def create_torus_ring(name, maj_r, min_r, segs_u, segs_v, col, mat, parent, location=(0, 0, 0), rotation=(0, 0, 0)):
    bm = bmesh.new()
    rings = []
    for i in range(segs_u):
        u = 2.0 * math.pi * i / segs_u
        cu, su = math.cos(u), math.sin(u)
        ring = []
        for j in range(segs_v):
            v = 2.0 * math.pi * j / segs_v
            rr = maj_r + min_r * math.cos(v)
            ring.append(bm.verts.new((rr * cu, rr * su, min_r * math.sin(v))))
        rings.append(ring)
    for i in range(segs_u):
        in_ = (i + 1) % segs_u
        for j in range(segs_v):
            jn = (j + 1) % segs_v
            bm.faces.new((rings[i][j], rings[in_][j], rings[in_][jn], rings[i][jn]))
    return mesh_from_bm(name, bm, col, mat, parent, location=location, rotation=rotation, smooth=True)


# ---------------------------------------------------------------------------
# Assemble Complete Refactored Sapphire Pear Pendant Scene
# ---------------------------------------------------------------------------
def build_pendant():
    clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS

    mats = build_materials()
    col_prod = get_or_create_collection("Pendant")
    col_studio = get_or_create_collection("Studio")

    root = make_empty("PendantRoot", col_prod)
    layer_sapphire = make_empty("Layer_Sapphire", col_prod, parent=root)
    layer_basket = make_empty("Layer_Basket", col_prod, parent=root)
    layer_halo = make_empty("Layer_Halo", col_prod, parent=root)
    layer_gallery = make_empty("Layer_Gallery", col_prod, parent=root)
    layer_bail = make_empty("Layer_Bail", col_prod, parent=root)
    layer_pin = make_empty("Layer_Hinge_Pin", col_prod, parent=root)
    layer_chain = make_empty("Layer_Chain", col_prod, parent=root)

    dia_mesh = build_brilliant_diamond_mesh("Mesh_Diamond_Pave", radius=0.095, n_main=8)

    # 1. Centerpiece Royal Ceylon Sapphire (sculptural 1.52:1 pear brilliant)
    build_pear_brilliant_sapphire(
        "Center_Ceylon_Sapphire", col_prod, mats["sapphire"], layer_sapphire,
        location=(0.0, 0.0, -0.02), scale=1.08
    )

    # 2. Ultra-Delicate Open-Back Platinum 950 Basket + V-Tip Chevron Cap + 4 Needle Claws
    create_pear_wire_loop("Basket_Upper_Rail", scale=1.08, expand=0.032, y_pos=0.14,
                          tube_r=0.030, col=col_prod, mat=mats["pt_mirror"], parent=layer_basket)
    create_pear_wire_loop("Basket_Seat_Ring", scale=0.68, expand=0.0, y_pos=0.40,
                          tube_r=0.025, col=col_prod, mat=mats["pt_brushed"], parent=layer_basket)

    # 6 sweeping open-air cathedral ribs connecting upper rail down to pavilion seat
    for idx, ang_deg in enumerate([0, 62, 128, 180, 232, 298]):
        t = math.radians(ang_deg)
        x0, z0 = pear_xz(t, scale=1.08, expand=0.032)
        x1, z1 = pear_xz(t, scale=0.68, expand=0.0)
        z0 -= 0.02
        z1 -= 0.04
        create_curved_tube(
            f"Basket_Rib_{idx}",
            [
                (x0, 0.14, z0, 0.022),
                ((x0 + x1) * 0.52, 0.28, (z0 + z1) * 0.50, 0.019),
                (x1, 0.40, z1, 0.019),
            ],
            col_prod, mats["pt_mirror"], layer_basket, res_u=10, bev_res=4
        )

    # Authentic pointed V-cap platinum chevron hugging the delicate pear tip (t = 0)
    for sx in (-1, 1):
        create_curved_tube(
            f"Claw_VTip_{sx}",
            [
                (sx * 0.075, 0.16, 0.99, 0.025),
                (sx * 0.056, -0.05, 1.13, 0.029),
                (sx * 0.015, -0.24, 1.03, 0.022),
            ],
            col_prod, mats["pt_mirror"], layer_basket, res_u=12, bev_res=5
        )

    # 4 needle-fine tapered claws gripping the upper flanks & bottom belly
    for idx, ang_deg in enumerate([74, 146, 214, 286]):
        t = math.radians(ang_deg)
        xb, zb = pear_xz(t, scale=1.08, expand=0.032)
        xt, zt = pear_xz(t, scale=0.98, expand=-0.020)
        xm, zm = pear_xz(t, scale=1.08, expand=0.055)
        create_curved_tube(
            f"Claw_Needle_{idx}",
            [
                (xb, 0.18, zb - 0.02, 0.023),
                (xm, -0.02, zm - 0.02, 0.026),
                (xt, -0.21, zt - 0.02, 0.016),
            ],
            col_prod, mats["pt_mirror"], layer_basket, res_u=10, bev_res=4
        )

    # 3. Suspended Open-Wire Platinum Halo Collar + 26 Graduated Fiery White Diamonds!
    halo_scale = 1.08
    halo_expand = 0.255
    create_pear_wire_loop("Halo_Outer_Rail", scale=halo_scale, expand=halo_expand + 0.044, y_pos=0.038,
                          tube_r=0.019, col=col_prod, mat=mats["pt_mirror"], parent=layer_halo)
    create_pear_wire_loop("Halo_Inner_Rail", scale=halo_scale, expand=halo_expand - 0.044, y_pos=0.038,
                          tube_r=0.017, col=col_prod, mat=mats["pt_mirror"], parent=layer_halo)

    # 26 arc-length evenly spaced halo diamonds flanking top eyelet symmetrically!
    halo_samples = pear_arc_samples(26, scale=halo_scale, expand=halo_expand, half_offset=True)
    halo_nodes = []
    for i, (t, hx, hz) in enumerate(halo_samples):
        # Smooth graduation: 1.0 at bottom belly (cos t = -1), 0.62 at sharp apex (cos t = +1)
        grad = 0.66 + 0.34 * (0.5 * (1.0 - math.cos(t)))
        hz_off = hz - 0.02
        nx, nz = pear_normal_xz(t, scale=halo_scale)
        emp = make_empty(f"Halo_Dia_Node_{i:02d}", col_prod, parent=layer_halo, location=(hx, -0.015, hz_off))
        spawn_diamond(f"Halo_Dia_{i:02d}", dia_mesh, grad * 1.05, col_prod, mats["diamond"], emp)
        # Tiny shared-prong platinum bead between diamond girdle & inner/outer wire rails
        for tag, ro in (("O", 0.068 * grad), ("I", -0.064 * grad)):
            bm_b = bmesh.new()
            bmesh.ops.create_uvsphere(bm_b, u_segments=10, v_segments=6, radius=0.016 * (0.85 + 0.15 * grad))
            mesh_from_bm(f"Halo_Bead_{tag}_{i:02d}", bm_b, col_prod, mats["pt_mirror"], layer_halo,
                         location=(hx + nx * ro, -0.020, hz_off + nz * ro), smooth=True)
        halo_nodes.append((emp, hx, hz_off, nx, nz))

    # 4. Rear Brushed Platinum Openwork Gallery (delicate collar + tiny culet eyelet — NO front bullseye!)
    create_pear_wire_loop("Gallery_Rear_Collar", scale=0.92, expand=0.14, y_pos=0.40,
                          tube_r=0.028, col=col_prod, mat=mats["pt_brushed"], parent=layer_gallery)
    create_torus_ring("Gallery_Center_Oculus", 0.13, 0.016, 32, 10, col_prod, mats["pt_brushed"],
                      layer_gallery, location=(0.0, 0.42, -0.10), rotation=(math.radians(90.0), 0.0, 0.0))
    for idx, ang_deg in enumerate([0, 120, 240]):
        t = math.radians(ang_deg)
        tx, tz = pear_xz(t, scale=0.92, expand=0.12)
        sx0 = 0.13 * math.sin(t)
        sz0 = -0.10 + 0.13 * math.cos(t)
        create_curved_tube(
            f"Gallery_Spoke_{idx}",
            [
                (sx0, 0.42, sz0, 0.015),
                ((sx0 + tx) * 0.5, 0.41, (sz0 + tz) * 0.5, 0.014),
                (tx, 0.40, tz, 0.016),
            ],
            col_prod, mats["pt_brushed"], layer_gallery, res_u=8, bev_res=4
        )

    # Top jump-ring eyelet integrated right on the halo apex
    create_torus_ring("Halo_Top_Eyelet", 0.115, 0.028, 32, 12, col_prod, mats["pt_mirror"],
                      layer_halo, location=(0.0, 0.04, 1.40), rotation=(0.0, math.radians(90.0), 0.0))

    # 5. Articulated Sculptural V-Bail + 3 Graduated Floating Collar Diamonds + Micro Hinge Pin
    # Twin graceful converging ribbons forming a sleek Parisian V-bail loop!
    for sx in (-1, 1):
        create_curved_tube(
            f"Bail_VRibbon_{sx}",
            [
                (sx * 0.065, -0.06, 1.42, 0.036),
                (sx * 0.125, -0.16, 1.72, 0.044),
                (sx * 0.088,  0.02, 2.02, 0.040),
                (sx * 0.065,  0.20, 1.70, 0.035),
                (sx * 0.042,  0.10, 1.42, 0.032),
            ],
            col_prod, mats["pt_mirror"], layer_bail, res_u=14, bev_res=5
        )
    # 3 graduated icy white diamonds stacked down the front V-bail spine!
    for idx, (by, bz, sc) in enumerate([(-0.185, 1.54, 0.72), (-0.235, 1.73, 0.88), (-0.175, 1.92, 0.66)]):
        spawn_diamond(f"Bail_Dia_{idx}", dia_mesh, sc, col_prod, mats["diamond"], layer_bail,
                      location=(0.0, by, bz), rotation=(math.radians(82.0 + idx * 14), 0.0, 0.0))
        # Tiny bezel cradle behind each bail stone
        create_torus_ring(f"Bail_Collet_{idx}", 0.064 * sc, 0.016, 20, 10, col_prod, mats["pt_mirror"],
                          layer_bail, location=(0.0, by + 0.025, bz), rotation=(math.radians(82.0 + idx * 14), 0.0, 0.0))

    # Brushed platinum micro hinge pin with mirror domed rivet caps (slides cleanly out +X!)
    bm_hp = bmesh.new()
    mat_hp = Matrix.Translation((0.0, 0.02, 1.42)) @ Matrix.Rotation(math.radians(90.0), 4, "Y")
    bmesh.ops.create_cone(bm_hp, cap_ends=True, segments=24, radius1=0.026, radius2=0.026, depth=0.22, matrix=mat_hp)
    mesh_from_bm("Bail_Hinge_Pin", bm_hp, col_prod, mats["pt_brushed"], layer_pin, smooth=True, auto_bevel=0.005)
    for sx in (-1, 1):
        bm_cap = bmesh.new()
        bmesh.ops.create_uvsphere(bm_cap, u_segments=14, v_segments=8, radius=0.032)
        mesh_from_bm(f"Bail_Pin_Cap_{sx}", bm_cap, col_prod, mats["pt_mirror"], layer_pin,
                     location=(sx * 0.11, 0.02, 1.42), smooth=True)

    # 6. Seamless Ultra-Fine Liquid-Platinum Snake Chain (single unbroken catenary sweep through bail!)
    chain_pts = []
    n_ctrl = 19
    for k in range(n_ctrl):
        u = -1.0 + 2.0 * k / (n_ctrl - 1)  # -1 (left) -> 0 (bail center) -> +1 (right)
        ax = abs(u)
        x = u * 3.45
        z = 1.94 + 2.52 * (ax ** 1.38)
        y = 0.02 + 0.44 * (ax ** 1.45)
        chain_pts.append((x, y, z, 0.029))
    create_curved_tube(
        "Platinum_Snake_Chain", chain_pts, col_prod, mats["pt_snake"], layer_chain,
        res_u=16, bev_res=6
    )

    # -----------------------------------------------------------------------
    # Watch-Grade Cool-Luxury Platinum Studio + Sparkle Dome
    # -----------------------------------------------------------------------
    world = bpy.data.worlds.new("SapphirePendantWorld")
    scene.world = world
    wnt = world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wout.location = (860, 0)

    bg_cam = wnt.nodes.new("ShaderNodeBackground")
    bg_cam.location = (380, 260)
    bg_cam.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    bg_cam.inputs["Strength"].default_value = 0.0

    bg_metal = wnt.nodes.new("ShaderNodeBackground")
    bg_metal.location = (380, 80)
    bg_metal.inputs["Color"].default_value = (0.020, 0.024, 0.032, 1.0)
    bg_metal.inputs["Strength"].default_value = 0.62

    tc_w = wnt.nodes.new("ShaderNodeTexCoord")
    tc_w.location = (-780, -180)
    wave = wnt.nodes.new("ShaderNodeTexWave")
    wave.location = (-540, -180)
    wave.wave_type = "BANDS"
    wave.bands_direction = "DIAGONAL"
    wave.inputs["Scale"].default_value = 3.0
    wave.inputs["Distortion"].default_value = 0.16
    wave.inputs["Detail"].default_value = 1.2
    wnt.links.new(tc_w.outputs["Generated"], wave.inputs["Vector"])

    ramp_dia = wnt.nodes.new("ShaderNodeValToRGB")
    ramp_dia.location = (-240, -180)
    de = ramp_dia.color_ramp.elements
    de[0].position = 0.27
    de[0].color = (0.02, 0.03, 0.055, 1.0)
    de[1].position = 0.55
    de[1].color = (1.0, 1.0, 1.0, 1.0)
    d_mid = ramp_dia.color_ramp.elements.new(0.42)
    d_mid.color = (0.88, 0.94, 1.0, 1.0)
    wnt.links.new(wave.outputs["Fac"], ramp_dia.inputs["Fac"])

    bg_dia = wnt.nodes.new("ShaderNodeBackground")
    bg_dia.location = (380, -140)
    bg_dia.inputs["Strength"].default_value = 2.75
    wnt.links.new(ramp_dia.outputs["Color"], bg_dia.inputs["Color"])

    lp_w = wnt.nodes.new("ShaderNodeLightPath")
    lp_w.location = (60, 400)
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

    # Cool Platinum & Electric Sapphire Studio Strip Lights
    def add_area_light(name, loc, target, energy, color, sx, sy, spread_deg=60.0):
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

    add_area_light("Key_Strip_Platinum", (-7.4, -5.8, 5.2), (0, 0, 0.2), 620.0, (0.96, 0.98, 1.0), 1.6, 10.2, 60)
    add_area_light("Rim_Strip_IceBlue", (7.8, 4.4, 4.8), (0, 0, 0.3), 760.0, (0.76, 0.89, 1.0), 1.5, 10.8, 60)
    add_area_light("Front_Accent_Silver", (5.8, -8.6, 3.6), (0, 0, 0.2), 230.0, (0.95, 0.97, 1.0), 1.6, 7.6, 66)
    add_area_light("Kicker_Warm_Spark", (5.2, -6.2, -3.8), (0, 0, -0.1), 290.0, (1.0, 0.96, 0.90), 2.2, 5.0, 70)
    # Focused royal-tinted core backlight offset up-right so Ceylon sapphire glows velvety blue without flat box!
    add_area_light("Backlight_Sapphire_Core", (0.8, 7.6, 1.5), (0, 0, -0.1), 360.0, (0.68, 0.86, 1.0), 1.8, 2.4, 34)
    add_area_light("Rear_Chain_Shimmer", (-4.4, 7.2, 4.8), (0, 0, 2.2), 520.0, (0.94, 0.97, 1.0), 4.8, 3.8, 68)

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

    add_refl_card("ReflCard_LeftIce", (-8.6, 0.4, 1.4), (0, 0, 0.2), 1.2, 10.5, (0.94, 0.98, 1.0), 1.55)
    add_refl_card("ReflCard_TopPearl", (2.0, -5.2, 8.2), (0, 0, 0.4), 6.5, 0.9, (0.96, 0.98, 1.0), 1.35)
    add_refl_card("ReflCard_FrontGradL", (-3.8, -11.6, 1.2), (0, 0, 0.0), 3.2, 8.2, (0.95, 0.97, 1.0), 0.55)
    add_refl_card("ReflCard_FrontGradR", (4.0, -11.8, -1.6), (0, 0, 0.0), 3.0, 7.2, (0.86, 0.93, 1.0), 0.44)

    # -----------------------------------------------------------------------
    # Camera + Track-To
    # -----------------------------------------------------------------------
    cam_target = make_empty("Camera_Target", col_studio, location=(0.0, 0.0, 0.56))
    cam_data = bpy.data.cameras.new("PendantCamera")
    cam_data.lens = 68.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 150.0
    cam_data.dof.use_dof = False

    cam_obj = bpy.data.objects.new("PendantCamera", cam_data)
    link_to_collection(cam_obj, col_studio)
    scene.camera = cam_obj
    tr = cam_obj.constraints.new("TRACK_TO")
    tr.target = cam_target
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"

    # -----------------------------------------------------------------------
    # Zero-Clipping Exploded Scroll Choreography (1 -> 120)
    # -----------------------------------------------------------------------
    def animate_loc(emp, p_closed, p_open, lead=0):
        f1 = max(1, 16 + lead)
        f2 = min(56, 52 + lead)
        f3 = max(84, 88 - lead)
        f4 = min(118, 114 - lead)
        set_key(emp, "location", 1, p_closed)
        set_key(emp, "location", f1, p_closed)
        set_key(emp, "location", f2, p_open)
        set_key(emp, "location", f3, p_open)
        set_key(emp, "location", f4, p_closed)
        set_key(emp, "location", TOTAL_FRAMES, p_closed)

    animate_loc(layer_sapphire, (0, 0, 0.0), (0.0, -1.28, 0.0), lead=-2)
    animate_loc(layer_basket,   (0, 0, 0.0), (0.0, -0.58, 0.0), lead=-1)
    animate_loc(layer_halo,     (0, 0, 0.0), (0.0,  0.00, 0.0), lead=0)
    animate_loc(layer_gallery,  (0, 0, 0.0), (0.0,  0.66, 0.0), lead=1)
    animate_loc(layer_bail,     (0, 0, 0.0), (0.0,  0.00, 0.54), lead=-1)
    animate_loc(layer_pin,      (0, 0, 0.0), (0.66, 0.00, 0.54), lead=-1)
    animate_loc(layer_chain,    (0, 0, 0.0), (0.0,  0.05, 0.96), lead=-2)

    # 26 graduated pavé halo diamonds blossom into a luminous teardrop constellation!
    for emp, hx, hz, dx, dz in halo_nodes:
        animate_loc(emp, (hx, -0.015, hz), (hx + dx * 0.28, -0.15, hz + dz * 0.28), lead=0)

    # Theatrical hero poise -> crisp 3/4 exploded profile -> opposing rear 3/4 -> mirrored hero
    set_key(root, "rotation_euler", 1, Euler((math.radians(-4), math.radians(2), math.radians(-15))))
    set_key(root, "rotation_euler", 14, Euler((math.radians(-4), math.radians(2), math.radians(-12))))
    set_key(root, "rotation_euler", 54, Euler((math.radians(-2), math.radians(0), math.radians(52))))
    set_key(root, "rotation_euler", 74, Euler((math.radians(4), math.radians(0), math.radians(-52))))
    set_key(root, "rotation_euler", 88, Euler((math.radians(2), math.radians(0), math.radians(-38))))
    set_key(root, "rotation_euler", 116, Euler((math.radians(-4), math.radians(-2), math.radians(15))))
    set_key(root, "rotation_euler", TOTAL_FRAMES, Euler((math.radians(-4), math.radians(-2), math.radians(13))))

    set_key(cam_obj, "location", 1, (0.0, -15.3, 0.72))
    set_key(cam_obj, "location", 14, (0.15, -15.4, 0.78))
    set_key(cam_obj, "location", 54, (-0.35, -17.9, 1.15))
    set_key(cam_obj, "location", 74, (0.35, -17.9, 1.00))
    set_key(cam_obj, "location", 116, (0.0, -15.3, 0.72))
    set_key(cam_obj, "location", TOTAL_FRAMES, (0.0, -15.2, 0.68))

    set_key(cam_target, "location", 1, (0.0, 0.0, 0.60))
    set_key(cam_target, "location", 54, (0.0, -0.1, 0.80))
    set_key(cam_target, "location", 74, (0.0, -0.1, 0.80))
    set_key(cam_target, "location", 116, (0.0, 0.0, 0.60))

    # -----------------------------------------------------------------------
    # Cycles CUDA Render Settings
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
    scene.cycles.volume_bounces = 0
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
    scene.view_settings.exposure = -0.06

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 92

    os.makedirs(SCRIPT_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[DONE] Saved {BLEND_OUT} with {len(bpy.data.objects)} objects and {TOTAL_FRAMES} frames.")


if __name__ == "__main__":
    build_pendant()
