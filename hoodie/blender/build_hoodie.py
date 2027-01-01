import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND_OUT = os.path.join(SCRIPT_DIR, "luxury_hoodie.blend")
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


def mesh_from_bm(name, bm, col, mat=None, parent=None, location=(0, 0, 0), rotation=(0, 0, 0),
                 smooth=True, solidify=0.0, subdiv=0, bevel=0.0):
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

    if solidify > 0.0:
        sf = obj.modifiers.new("Solidify", "SOLIDIFY")
        sf.thickness = solidify
        sf.offset = -1.0
        sf.use_rim = True

    if subdiv > 0:
        sd = obj.modifiers.new("Subsurf", "SUBSURF")
        sd.levels = subdiv
        sd.render_levels = subdiv

    if bevel > 0.0:
        bv = obj.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
        bv.limit_method = "ANGLE"
        bv.angle_limit = math.radians(32.0)
        bv.use_clamp_overlap = True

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
# Heavyweight 520gsm Cotton French Terry Materials
# ---------------------------------------------------------------------------
def build_materials():
    mats = {}

    def new_bsdf(name):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (680, 0)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (240, 0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf, out

    def set_inp(node, k, v):
        if k in node.inputs:
            node.inputs[k].default_value = v

    def add_cotton_weave(name, base_rgb, ao_rgb, sheen=0.72, bump_str=0.22, rib=False, scale=72.0, inner_dark=False):
        m, nt, bsdf, _ = new_bsdf(name)
        set_inp(bsdf, "Metallic", 0.0)
        set_inp(bsdf, "Roughness", 0.90)
        set_inp(bsdf, "Specular IOR Level", 0.18)
        set_inp(bsdf, "Sheen Weight", sheen)
        set_inp(bsdf, "Sheen Roughness", 0.45)
        set_inp(bsdf, "Sheen Tint", (0.94, 0.90, 0.84, 1.0))

        # AO crevice shading deepens folds naturally
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.location = (-500, 280)
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.72

        mix_c = nt.nodes.new("ShaderNodeMix")
        mix_c.data_type = "RGBA"
        mix_c.location = (-220, 240)
        mix_c.inputs["A"].default_value = (*ao_rgb, 1.0)
        mix_c.inputs["B"].default_value = (*base_rgb, 1.0)
        nt.links.new(ao.outputs["AO"], mix_c.inputs["Factor"])

        if inner_dark:
            # Ghost-mannequin authentic darker charcoal lining on interior backfaces!
            geom = nt.nodes.new("ShaderNodeNewGeometry")
            geom.location = (-220, 420)
            mix_in = nt.nodes.new("ShaderNodeMix")
            mix_in.data_type = "RGBA"
            mix_in.location = (10, 280)
            mix_in.inputs["B"].default_value = (0.10, 0.095, 0.09, 1.0)
            nt.links.new(geom.outputs["Backfacing"], mix_in.inputs["Factor"])
            nt.links.new(mix_c.outputs["Result"], mix_in.inputs["A"])
            nt.links.new(mix_in.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])

        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.location = (-860, -80)
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.location = (-660, -80)
        mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

        if rib:
            w = nt.nodes.new("ShaderNodeTexWave")
            w.location = (-400, -100)
            w.wave_type = "BANDS"
            w.bands_direction = "X"
            w.inputs["Scale"].default_value = scale
            w.inputs["Distortion"].default_value = 0.25
            w.inputs["Detail"].default_value = 4.0
            nt.links.new(mp.outputs["Vector"], w.inputs["Vector"])
            tex_out = w.outputs["Fac"]
        else:
            n1 = nt.nodes.new("ShaderNodeTexNoise")
            n1.location = (-420, -180)
            n1.inputs["Scale"].default_value = scale
            n1.inputs["Detail"].default_value = 10.0
            n1.inputs["Roughness"].default_value = 0.65
            nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"])

            w = nt.nodes.new("ShaderNodeTexWave")
            w.location = (-420, -20)
            w.wave_type = "BANDS"
            w.bands_direction = "DIAGONAL"
            w.inputs["Scale"].default_value = scale * 0.85
            w.inputs["Distortion"].default_value = 1.8
            w.inputs["Detail"].default_value = 3.0
            nt.links.new(mp.outputs["Vector"], w.inputs["Vector"])

            m_tex = nt.nodes.new("ShaderNodeMath")
            m_tex.operation = "MULTIPLY_ADD"
            m_tex.location = (-180, -100)
            m_tex.inputs[1].default_value = 0.55
            nt.links.new(n1.outputs["Fac"], m_tex.inputs[0])
            nt.links.new(w.outputs["Fac"], m_tex.inputs[2])
            tex_out = m_tex.outputs["Value"]

        bump = nt.nodes.new("ShaderNodeBump")
        bump.location = (20, -180)
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.015
        nt.links.new(tex_out, bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    # 1. Main Heavyweight Warm Dove-Taupe Cotton Fleece (dramatic sculpted folds!)
    mats["fleece"] = add_cotton_weave(
        "Cotton_Fleece_Stone",
        base_rgb=(0.50, 0.46, 0.41),
        ao_rgb=(0.14, 0.125, 0.11),
        sheen=0.80, bump_str=0.25, rib=False, scale=68.0, inner_dark=True
    )

    # 2. Rib-Knit Cuffs & Waistband Hem (slightly deeper taut tone)
    mats["rib_knit"] = add_cotton_weave(
        "Cotton_RibKnit_Stone",
        base_rgb=(0.44, 0.40, 0.36),
        ao_rgb=(0.12, 0.105, 0.095),
        sheen=0.68, bump_str=0.30, rib=True, scale=38.0
    )

    # 3. Braided Cotton Drawstrings (lighter warm ecru contrast)
    mats["cord"] = add_cotton_weave(
        "Cotton_Drawcord_Ecru",
        base_rgb=(0.68, 0.63, 0.56),
        ao_rgb=(0.24, 0.21, 0.18),
        sheen=0.60, bump_str=0.22, rib=True, scale=50.0
    )

    # 4. Inner Hood Lining (deep warm slate charcoal contrast inside the hood cowl!)
    mats["lining"] = add_cotton_weave(
        "Hood_Lining_Charcoal",
        base_rgb=(0.14, 0.14, 0.16),
        ao_rgb=(0.04, 0.04, 0.05),
        sheen=0.55, bump_str=0.12, rib=False, scale=85.0
    )

    # 5. Matte Antique Gold / Brushed Brass Hardware (eyelets & aglets)
    m, nt, bsdf, _ = new_bsdf("Brass_Hardware")
    set_inp(bsdf, "Base Color", (0.86, 0.66, 0.34, 1.0))
    set_inp(bsdf, "Metallic", 1.0)
    set_inp(bsdf, "Roughness", 0.20)
    mats["brass"] = m

    # 6. Woven Charcoal Label / Embroidery Patch
    m, nt, bsdf, _ = new_bsdf("Label_Charcoal")
    set_inp(bsdf, "Base Color", (0.09, 0.09, 0.10, 1.0))
    set_inp(bsdf, "Metallic", 0.05)
    set_inp(bsdf, "Roughness", 0.72)
    set_inp(bsdf, "Sheen Weight", 0.40)
    mats["patch"] = m

    # 7. Subtle Tonal Stitch Piping / Raised Back Graphic
    m, nt, bsdf, _ = new_bsdf("Stitch_Dark")
    set_inp(bsdf, "Base Color", (0.34, 0.30, 0.27, 1.0))
    set_inp(bsdf, "Roughness", 0.78)
    set_inp(bsdf, "Sheen Weight", 0.50)
    mats["stitch"] = m

    return mats


# ---------------------------------------------------------------------------
# Sculptural Hoodie Geometry Helpers
# ---------------------------------------------------------------------------
def superellipse(ang, rx, ry, pwr=0.62):
    ca, sa = math.cos(ang), math.sin(ang)
    return math.copysign(abs(ca) ** pwr, ca) * rx, math.copysign(abs(sa) ** pwr, sa) * ry


def create_torso(col, mat, parent):
    """Boxy oversized drop-shoulder hoodie body with organic 520gsm drapery folds."""
    bm = bmesh.new()
    n_seg = 72
    # (z, rx, ry, pwr, fold_amp, shoulder_flatten)
    levels = [
        (-1.60, 1.06, 0.56, 0.68, 0.048, 0.00),
        (-1.20, 1.15, 0.61, 0.62, 0.056, 0.00),
        (-0.65, 1.19, 0.63, 0.60, 0.046, 0.00),
        (-0.05, 1.24, 0.65, 0.58, 0.036, 0.00),
        (0.55,  1.30, 0.64, 0.56, 0.028, 0.04),
        (0.96,  1.32, 0.59, 0.56, 0.018, 0.14),
        (1.18,  1.16, 0.50, 0.62, 0.010, 0.22),
        (1.30,  0.76, 0.42, 0.78, 0.005, 0.24),
        (1.34,  0.48, 0.37, 0.92, 0.000, 0.24),
    ]
    rings = []
    for z, rx, ry, pwr, damp, sh_drop in levels:
        ring = []
        for s in range(n_seg):
            ang = 2.0 * math.pi * s / n_seg
            x0, y0 = superellipse(ang, rx, ry, pwr)
            # Soft natural vertical drape waves around waist/sides/back
            fold = (
                math.sin(ang * 7.0 + 0.6) * 0.55
                + math.sin(ang * 13.0 - 0.9) * 0.30
                + math.cos(ang * 3.0 + 1.2) * 0.15
            ) * damp
            # Subtle shoulder slope downward at ±X
            dz = -sh_drop * (abs(math.cos(ang)) ** 1.6)
            # Gentle front neckline scoop at -Y near collar
            if z > 1.20 and math.sin(ang) < -0.35:
                dz -= (z - 1.20) * 0.62 * (abs(math.sin(ang)) ** 1.8)
            rr = max(1e-4, math.hypot(x0, y0))
            x = x0 + (x0 / rr) * fold
            y = y0 + (y0 / rr) * fold
            # Gentle chest curve slight forward puff at -Y
            if -0.4 <= z <= 0.95 and math.sin(ang) < 0:
                y -= 0.045 * (abs(math.sin(ang)) ** 1.2) * math.cos((z - 0.30) * 1.4)
            ring.append(bm.verts.new((x, y, z + dz)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    return mesh_from_bm("Hoodie_Torso", bm, col, mat, parent,
                        smooth=True, solidify=0.042, subdiv=1)


def create_ribbed_band(name, z_bot, z_top, rx_b, ry_b, rx_t, ry_t, n_ribs, amp,
                       col, mat, parent, pwr=0.68, rot=(0, 0, 0), loc=(0, 0, 0)):
    """Vertical rib-knit cuff or waistband collar ring."""
    bm = bmesh.new()
    n_seg = n_ribs * 4
    rings = []
    for t in (0.0, 0.25, 0.55, 0.85, 1.0):
        z = z_bot + (z_top - z_bot) * t
        rx = rx_b + (rx_t - rx_b) * t
        ry = ry_b + (ry_t - ry_b) * t
        # Soft barrel cinch curve
        bulge = math.sin(t * math.pi) * 0.018
        ring = []
        for s in range(n_seg):
            ang = 2.0 * math.pi * s / n_seg
            x0, y0 = superellipse(ang, rx + bulge, ry + bulge, pwr)
            rib = abs(math.cos(n_ribs * 0.5 * ang)) ** 0.85 * amp
            rr = max(1e-4, math.hypot(x0, y0))
            ring.append(bm.verts.new((x0 + (x0 / rr) * rib, y0 + (y0 / rr) * rib, z)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    return mesh_from_bm(name, bm, col, mat, parent, location=loc, rotation=rot,
                        smooth=True, solidify=0.044)


def create_sleeve(name, side, col, mats, parent, cuff_parent):
    """Curved drop-shoulder voluminous sleeve tucked smoothly into the shoulder seam."""
    bm = bmesh.new()
    n_seg = 40
    # Starts tucked seamlessly INSIDE torso shoulder with rounded dome cap!
    path = [
        (side * 0.90, -0.02,  0.90, 0.26, 0.32, 0.004),
        (side * 1.10, -0.02,  0.80, 0.41, 0.44, 0.012),
        (side * 1.28, -0.01,  0.54, 0.42, 0.42, 0.022),
        (side * 1.44,  0.03,  0.18, 0.40, 0.39, 0.032),
        (side * 1.56,  0.06, -0.22, 0.39, 0.38, 0.042),  # elbow crease drape
        (side * 1.65,  0.02, -0.62, 0.38, 0.36, 0.038),
        (side * 1.70, -0.06, -0.96, 0.37, 0.35, 0.046),  # stacked wrist volume!
        (side * 1.72, -0.10, -1.22, 0.30, 0.29, 0.022),
        (side * 1.73, -0.12, -1.36, 0.24, 0.24, 0.006),
    ]

    rings = []
    centers = [Vector((p[0], p[1], p[2])) for p in path]
    for i, (cx, cy, cz, ry, rz, camp) in enumerate(path):
        c = centers[i]
        if i == 0:
            tang = (centers[1] - centers[0]).normalized()
        elif i == len(centers) - 1:
            tang = (centers[-1] - centers[-2]).normalized()
        else:
            tang = (centers[i + 1] - centers[i - 1]).normalized()
        up_ref = Vector((0, 1, 0))
        u_axis = tang.cross(up_ref).normalized()
        v_axis = u_axis.cross(tang).normalized()

        ring = []
        for s in range(n_seg):
            ang = 2.0 * math.pi * s / n_seg
            crease = (math.sin(ang * 4.0 + i * 1.9) * 0.6 + math.cos(i * 2.8) * 0.4) * camp
            local_p = u_axis * ((ry + crease) * math.cos(ang)) + v_axis * ((rz + crease) * math.sin(ang))
            ring.append(bm.verts.new(c + local_p))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    # Cap inner shoulder dome cleanly so no open pipe ever shows
    bm.faces.new(list(reversed(rings[0])))

    sleeve = mesh_from_bm(name, bm, col, mats["fleece"], parent,
                          smooth=True, solidify=0.036, subdiv=1)

    # Matching vertical rib-knit wrist cuff seated snugly into the gathered sleeve end (zero gap!)
    cuff = create_ribbed_band(
        f"{name}_Cuff",
        z_bot=-0.18, z_top=0.16,
        rx_b=0.205, ry_b=0.205, rx_t=0.245, ry_t=0.245,
        n_ribs=28, amp=0.015,
        col=col, mat=mats["rib_knit"], parent=cuff_parent, pwr=0.92,
        loc=(side * 1.73, -0.13, -1.40),
        rot=(math.radians(6.0), math.radians(-side * 4.0), 0.0)
    )
    return sleeve, cuff


def create_hood_cowl(col, mats, parent):
    """Sculptural double-layered oversized hoodie hood with deep shadowy front opening."""
    bm = bmesh.new()
    # Parametric hood: arches from neck base (t=0) over back crown (t=0.55) to top lip (t=1.0)
    n_u = 36  # around horseshoe front-to-back arc
    n_v = 22  # base -> crown profile
    grid = []
    for iv in range(n_v):
        v = iv / (n_v - 1)  # 0 = neck rim, 1 = top back peak
        # Tilt forward softly near peak like a relaxed heavy cotton hood
        z_lvl = 1.18 + 1.08 * (math.sin(v * math.pi * 0.56) ** 0.92)
        depth_back = 0.36 + 0.58 * math.sin(v * math.pi * 0.78)
        width_x = 0.52 + 0.22 * math.sin(v * math.pi * 0.85) - 0.16 * (v ** 2.4)
        arc_span = math.radians(244.0) * (1.0 - 0.55 * (v ** 2.2))

        row = []
        for iu in range(n_u):
            u = iu / (n_u - 1)
            ang = math.pi * 0.5 + (u - 0.5) * arc_span
            ca, sa = math.cos(ang), math.sin(ang)
            x = width_x * ca
            y = depth_back * sa + 0.12 * (v ** 1.3)
            z = z_lvl - 0.12 * (1.0 - v) * (1.0 - abs(u - 0.5) * 0.4)
            slump = math.sin(v * 10.0 + abs(u - 0.5) * 5.0) * 0.044 * math.sin(v * math.pi)
            y += slump * 0.75
            x += math.copysign(slump * 0.5, x)
            if v > 0.80:
                pinch = (v - 0.80) / 0.20
                y = y * (1.0 - 0.35 * pinch) + 0.22 * pinch
                x = x * (1.0 - 0.54 * pinch)
                z -= 0.09 * (pinch ** 2)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    for iv in range(n_v - 1):
        for iu in range(n_u - 1):
            bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))

    top_row = grid[-1]
    peak = bm.verts.new((0.0, 0.24, 2.16))
    for iu in range(n_u - 1):
        bm.faces.new((top_row[iu], top_row[iu + 1], peak))

    # Hollow ghost-mannequin hood (ZERO ball head inside!) with thick double-layer edge!
    hood = mesh_from_bm("Hoodie_Hood", bm, col, mats["fleece"], parent,
                        smooth=True, solidify=0.068, subdiv=1)
    return hood


def create_kangaroo_pocket(col, mats, parent):
    """Curved flush-fitting front kangaroo pocket wrapping torso curvature + raised stitch border."""
    bm = bmesh.new()
    nu, nv = 24, 14
    grid = []
    for iv in range(nv):
        v = iv / (nv - 1)  # 0 bottom (-1.38), 1 top (-0.28)
        z = -1.36 + 1.08 * v
        # Wider bottom, tapers smoothly inward along angled hand-entry openings
        half_w = 0.78 if v < 0.32 else 0.78 - 0.34 * ((v - 0.32) / 0.68) ** 0.95
        row = []
        for iu in range(nu):
            u = iu / (nu - 1)
            x = -half_w + 2.0 * half_w * u
            # Hug torso ellipse curvature nicely + outward double-fabric thickness puff
            t_curv = (x / 1.18) ** 2
            y = -0.645 * math.sqrt(max(0.15, 1.0 - t_curv)) - 0.045
            # Slight pillow puff across pocket belly
            puff = math.sin(u * math.pi) * math.sin(v * math.pi) * 0.045
            row.append(bm.verts.new((x, y - puff, z)))
        grid.append(row)

    for iv in range(nv - 1):
        for iu in range(nu - 1):
            bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))

    pocket = mesh_from_bm("Hoodie_Kangaroo_Pocket", bm, col, mats["fleece"], parent,
                          smooth=True, solidify=0.036, subdiv=1)

    # Raised angled pocket entry lip strips on left & right
    for side in (-1, 1):
        c = bpy.data.curves.new(f"Pocket_Lip_{side}", type="CURVE")
        c.dimensions = "3D"
        c.bevel_depth = 0.018
        c.bevel_resolution = 3
        sp = c.splines.new("POLY")
        pts = [
            (side * 0.78, -0.525, -1.00),
            (side * 0.62, -0.605, -0.62),
            (side * 0.44, -0.662, -0.28),
        ]
        sp.points.add(len(pts) - 1)
        for i, (px, py, pz) in enumerate(pts):
            sp.points[i].co = (px, py, pz, 1.0)
        lo = bpy.data.objects.new(f"Pocket_Lip_{side}", c)
        link_to_collection(lo, col)
        lo.data.materials.append(mats["rib_knit"])
        lo.parent = pocket
    return pocket


def create_drawstrings(col, mats, parent):
    """Metal eyelets + softly draped cotton drawcords + antique-brass aglet tips."""
    for side in (-1, 1):
        # Grommet eyelet at hood collar edge
        bm_e = bmesh.new()
        bmesh.ops.create_cone(bm_e, cap_ends=True, segments=24, radius1=0.044, radius2=0.044, depth=0.030)
        mesh_from_bm(f"Eyelet_{side}", bm_e, col, mats["brass"], parent,
                     location=(side * 0.24, -0.44, 1.32),
                     rotation=(math.radians(78.0), 0.0, math.radians(side * 16.0)),
                     smooth=True, bevel=0.008)

        # Draped cotton drawcord hanging naturally across chest
        c = bpy.data.curves.new(f"Drawcord_{side}", type="CURVE")
        c.dimensions = "3D"
        c.bevel_depth = 0.022
        c.bevel_resolution = 4
        c.resolution_u = 12
        sp = c.splines.new("NURBS")
        z_end = 0.14 if side < 0 else 0.02
        pts = [
            (side * 0.24, -0.48, 1.31),
            (side * 0.27, -0.66, 0.96),
            (side * 0.23, -0.72, 0.56),
            (side * 0.26, -0.72, z_end + 0.12),
            (side * 0.25, -0.71, z_end),
        ]
        sp.points.add(len(pts) - 1)
        for i, (px, py, pz) in enumerate(pts):
            sp.points[i].co = (px, py, pz, 1.0)
        sp.use_endpoint_u = True
        sp.order_u = 3
        cord = bpy.data.objects.new(f"Drawcord_{side}", c)
        link_to_collection(cord, col)
        cord.data.materials.append(mats["cord"])
        cord.parent = parent

        # Brass aglet tip
        bm_a = bmesh.new()
        bmesh.ops.create_cone(bm_a, cap_ends=True, segments=20, radius1=0.026, radius2=0.028, depth=0.14)
        mesh_from_bm(f"Aglet_{side}", bm_a, col, mats["brass"], parent,
                     location=(side * 0.25, -0.71, z_end - 0.06), smooth=True, bevel=0.005)


def create_minimal_branding(col, mats, parent):
    """Minimalist woven front chest patch + subtle raised back crest for 360° editorial reveal."""
    # Small left-chest charcoal woven emblem bar seated flush against curved chest
    bm_p = bmesh.new()
    bmesh.ops.create_cube(bm_p, size=1.0, matrix=Matrix.Diagonal((0.34, 0.022, 0.10, 1.0)))
    patch = mesh_from_bm("Chest_Patch", bm_p, col, mats["patch"], parent,
                         location=(0.56, -0.665, 0.54),
                         rotation=(math.radians(-4.0), 0.0, math.radians(-14.0)),
                         smooth=False, bevel=0.006)
    cu_f = bpy.data.curves.new("Chest_Text", type="FONT")
    cu_f.body = "ATELIER 05"
    cu_f.size = 0.046
    cu_f.align_x = "CENTER"
    cu_f.align_y = "CENTER"
    cu_f.extrude = 0.003
    cu_f.space_character = 1.18
    tf = bpy.data.objects.new("Chest_Text", cu_f)
    tf.location = (0.0, -0.015, 0.0)
    tf.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    link_to_collection(tf, col)
    tf.data.materials.append(mats["brass"])
    tf.parent = patch

    # Upper back tonal raised typography seated FLUSH against the curved upper back!
    cu_b = bpy.data.curves.new("Back_Text_Main", type="FONT")
    cu_b.body = "ATELIER 05"
    cu_b.size = 0.22
    cu_b.align_x = "CENTER"
    cu_b.align_y = "CENTER"
    cu_b.extrude = 0.009
    cu_b.bevel_depth = 0.002
    cu_b.space_character = 1.16
    tb = bpy.data.objects.new("Back_Text_Main", cu_b)
    tb.location = (0.0, 0.692, 0.36)
    tb.rotation_euler = (math.radians(90.0), 0.0, math.radians(180.0))
    link_to_collection(tb, col)
    tb.data.materials.append(mats["patch"])
    tb.parent = parent

    cu_s = bpy.data.curves.new("Back_Text_Sub", type="FONT")
    cu_s.body = "520 GSM · HEAVYWEIGHT COTTON"
    cu_s.size = 0.064
    cu_s.align_x = "CENTER"
    cu_s.align_y = "CENTER"
    cu_s.extrude = 0.006
    cu_s.space_character = 1.22
    ts = bpy.data.objects.new("Back_Text_Sub", cu_s)
    ts.location = (0.0, 0.688, 0.14)
    ts.rotation_euler = (math.radians(90.0), 0.0, math.radians(180.0))
    link_to_collection(ts, col)
    ts.data.materials.append(mats["stitch"])
    ts.parent = parent


# ---------------------------------------------------------------------------
# Build Full Hoodie Scene & Editorial Choreography
# ---------------------------------------------------------------------------
def build_hoodie():
    clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS

    mats = build_materials()
    col_prod = get_or_create_collection("Hoodie")
    col_studio = get_or_create_collection("Studio")

    root = make_empty("Hoodie_Root", col_prod)
    layer_hood = make_empty("Layer_Hood", col_prod, parent=root)
    layer_cords = make_empty("Layer_Drawcords", col_prod, parent=root)
    layer_pocket = make_empty("Layer_Pocket", col_prod, parent=root)
    layer_hem = make_empty("Layer_Hem", col_prod, parent=root)
    layer_cuff_l = make_empty("Layer_Cuff_L", col_prod, parent=root)
    layer_cuff_r = make_empty("Layer_Cuff_R", col_prod, parent=root)

    # Assemble tailored hoodie parts
    create_torso(col_prod, mats["fleece"], root)
    create_ribbed_band(
        "Hoodie_Waistband_Hem",
        z_bot=-1.92, z_top=-1.56,
        rx_b=0.96, ry_b=0.50, rx_t=1.08, ry_t=0.57,
        n_ribs=64, amp=0.016,
        col=col_prod, mat=mats["rib_knit"], parent=layer_hem, pwr=0.68
    )
    create_sleeve("Sleeve_L", -1, col_prod, mats, root, layer_cuff_l)
    create_sleeve("Sleeve_R",  1, col_prod, mats, root, layer_cuff_r)
    create_hood_cowl(col_prod, mats, layer_hood)
    create_kangaroo_pocket(col_prod, mats, layer_pocket)
    create_drawstrings(col_prod, mats, layer_cords)
    create_minimal_branding(col_prod, mats, root)

    # -----------------------------------------------------------------------
    # High-Fashion Chiaroscuro Lookbook Lighting (sculpts every fabric fold!)
    # -----------------------------------------------------------------------
    world = bpy.data.worlds.new("HoodieStudioWorld")
    scene.world = world
    wnt = world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground")
    wbg.inputs["Color"].default_value = (0.004, 0.004, 0.006, 1.0)
    wbg.inputs["Strength"].default_value = 0.25
    wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

    def add_area_light(name, loc, target, energy, color, sx, sy, spread_deg=70.0):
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

    # Dramatic side-grazing warm key carves soft velvety cotton shadows across folds!
    add_area_light("Key_Lookbook_Warm", (-9.4, -3.4, 3.2), (0, 0, 0.2), 540.0, (1.0, 0.93, 0.84), 2.8, 8.2, 62)
    # Crisp cool rim strip (right-rear) separates shoulders, sleeves & hood cleanly against black!
    add_area_light("Rim_Lookbook_Cool", (8.2, 4.8, 4.2), (0, 0, 0.4), 520.0, (0.78, 0.87, 1.0), 2.0, 10.5, 62)
    # Soft back-side fill illuminates upper-back ATELIER 05 typography during 360° reveal!
    add_area_light("Back_Fill_Soft", (-3.8, 8.6, 2.2), (0, 0, 0.4), 300.0, (0.98, 0.94, 0.88), 4.6, 6.8, 78)
    # Subtle low-right kicker traces ribbed cuffs and waistband hem!
    add_area_light("Kicker_Hem_Warm", (6.2, -5.4, -3.0), (0, 0, -1.2), 200.0, (1.0, 0.86, 0.68), 3.6, 2.8, 74)

    # -----------------------------------------------------------------------
    # Camera + Track-To
    # -----------------------------------------------------------------------
    cam_target = make_empty("Camera_Target", col_studio, location=(0.0, 0.0, 0.28))
    cam_data = bpy.data.cameras.new("HoodieCamera")
    cam_data.lens = 60.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 150.0
    cam_data.dof.use_dof = False

    cam_obj = bpy.data.objects.new("HoodieCamera", cam_data)
    link_to_collection(cam_obj, col_studio)
    scene.camera = cam_obj
    tr = cam_obj.constraints.new("TRACK_TO")
    tr.target = cam_target
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"

    # -----------------------------------------------------------------------
    # Editorial 360° Turntable + Tailoring Deconstruction (1 -> 120)
    # -----------------------------------------------------------------------
    def animate_loc(emp, p0, p1, f_open_s=18, f_open_e=48, f_close_s=72, f_close_e=104):
        set_key(emp, "location", 1, p0)
        set_key(emp, "location", f_open_s, p0)
        set_key(emp, "location", f_open_e, p1)
        set_key(emp, "location", f_close_s, p1)
        set_key(emp, "location", f_close_e, p0)
        set_key(emp, "location", TOTAL_FRAMES, p0)

    animate_loc(layer_hood,   (0, 0, 0), (0.0, 0.0, 0.44))
    animate_loc(layer_cords,  (0, 0, 0), (0.0, -0.34, 0.14))
    animate_loc(layer_pocket, (0, 0, 0), (0.0, -0.52, -0.05))
    animate_loc(layer_hem,    (0, 0, 0), (0.0, 0.0, -0.42))
    animate_loc(layer_cuff_l, (0, 0, 0), (-0.12, 0.0, -0.36))
    animate_loc(layer_cuff_r, (0, 0, 0), (0.12, 0.0, -0.36))

    # Full 360° editorial turntable sweep (Front 3/4 -> Tailored Deconstruction -> Back Crest -> Front Finale!)
    set_key(root, "rotation_euler", 1, Euler((0, 0, math.radians(-18))))
    set_key(root, "rotation_euler", 16, Euler((0, 0, math.radians(-14))))
    set_key(root, "rotation_euler", 48, Euler((0, 0, math.radians(38))))
    set_key(root, "rotation_euler", 78, Euler((0, 0, math.radians(172))))
    set_key(root, "rotation_euler", 96, Euler((0, 0, math.radians(248))))
    set_key(root, "rotation_euler", 116, Euler((0, 0, math.radians(346))))
    set_key(root, "rotation_euler", TOTAL_FRAMES, Euler((0, 0, math.radians(342))))

    # Camera pulls smoothly back for the expanded tailoring moment, then returns to hero
    set_key(cam_obj, "location", 1, (0.0, -17.2, 0.9))
    set_key(cam_obj, "location", 16, (0.2, -17.5, 1.0))
    set_key(cam_obj, "location", 48, (-0.3, -19.8, 1.2))
    set_key(cam_obj, "location", 78, (0.3, -18.8, 1.1))
    set_key(cam_obj, "location", 116, (0.0, -17.1, 0.9))
    set_key(cam_obj, "location", TOTAL_FRAMES, (0.0, -17.0, 0.9))

    # -----------------------------------------------------------------------
    # Cycles CUDA Render Settings
    # -----------------------------------------------------------------------
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4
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
    scene.render.image_settings.quality = 88

    os.makedirs(SCRIPT_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[DONE] Saved {BLEND_OUT} with {len(bpy.data.objects)} objects and {TOTAL_FRAMES} frames.")


if __name__ == "__main__":
    build_hoodie()
