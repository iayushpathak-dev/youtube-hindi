# Mode Mittar - Blender scene builder + renderer for the classic 2D test.
# Run inside Blender:  exec(open(r'C:\Users\FITPASSUSER\Downloads\ModeMittar\build_scene.py').read())
import bpy, json, math, os, traceback
BASE = r"C:\Users\FITPASSUSER\Downloads\ModeMittar"
PARTS = os.path.join(BASE, "parts")
LOG = []
def L(*a): LOG.append(" ".join(str(x) for x in a))

def main():
    D = json.load(open(os.path.join(PARTS, "parts.json")))
    A = json.load(open(os.path.join(BASE, "anim.json")))
    PX = D["PX"]; U = A["U"]
    sc = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)
    for i in list(bpy.data.images): bpy.data.images.remove(i)

    def mat_for(path, name):
        img = bpy.data.images.load(path, check_existing=True)
        mat = bpy.data.materials.new(name); mat.use_nodes = True
        nt = mat.node_tree; nt.nodes.clear()
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation = 'Cubic'
        em = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader"); out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        try: mat.surface_render_method = 'DITHERED'
        except Exception: pass
        return mat

    def plane(name, part, scale_px=PX, folder=PARTS):
        w, h = part["w"] * scale_px, part["h"] * scale_px
        px, py = part.get("pivot", [part["w"] / 2, part["h"] / 2])
        x0, x1 = -px * scale_px, (part["w"] - px) * scale_px
        z1, z0 = py * scale_px, (py - part["h"]) * scale_px
        me = bpy.data.meshes.new(name)
        me.from_pydata([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new();
        for i, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = co
        me.materials.append(mat_for(os.path.join(folder, part["file"]), name))
        ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
        return ob

    def empty(name, parent=None, loc=(0, 0, 0)):
        e = bpy.data.objects.new(name, None); sc.collection.objects.link(e)
        e.empty_display_size = 0.1
        if parent: e.parent = parent
        e.location = loc; e.rotation_mode = 'XYZ'
        return e

    def child(ob, parent, loc=(0, 0, 0)):
        ob.parent = parent; ob.location = loc; return ob

    rigs = {}
    for name, depth, hip_h in (("bablu", 0.0, 132), ("mummy", -0.30, 120)):
        c = D["chars"][name]; P = c["parts"]
        root = empty(name + "_root", loc=(0, depth, hip_h * U))
        hip = empty(name + "_hip", root)
        sh = plane(name + "_shadow", D["shadow"]); sh.parent = root; sh.location = (0, 0.02, -hip_h * U + 0.01)
        tor = child(plane(name + "_torso", P["torso"]), hip, (0, 0, 0))
        neck = empty(name + "_neck", hip, (0, -0.012, c["neck"][1] * PX))
        heads = {}
        for k in P:
            if k.startswith("head_"):
                heads[k] = child(plane(name + "_" + k, P[k]), neck, (0, 0, 0))
        j = {}
        for side, sgn, dy in (("L", -1, 0.010), ("R", 1, -0.024)):
            s = empty(f"{name}_sh{side}", hip, (sgn * c["shoulder"][0] * PX, dy, c["shoulder"][1] * PX))
            child(plane(f"{name}_uarm{side}", P["upper_arm"]), s)
            el = empty(f"{name}_el{side}", s, (0, -0.001, -c["upper_len"] * PX))
            child(plane(f"{name}_larm{side}", P["lower_arm"]), el)
            wr = empty(f"{name}_wr{side}", el, (0, -0.001, -c["lower_len"] * PX))
            child(plane(f"{name}_hand{side}", P["hand"]), wr, (0, -0.001, 0))
            j["sh" + side], j["el" + side], j["wr" + side] = s, el, wr
        if name == "bablu":
            j["phone"] = child(plane("bablu_phone", D["phone"]), j["wrR"], (0, -0.003, 0.0))
            j["watch"] = child(plane("bablu_watch", D["watch"]), j["elR"], (0, -0.002, -c["lower_len"] * PX * 0.82))
        if "skirt" in P:
            child(plane(name + "_skirt", P["skirt"]), hip, (0, 0.006, 40 * U))
        else:
            for side, sgn in (("L", -1), ("R", 1)):
                hp = empty(f"{name}_hp{side}", hip, (sgn * c["hip"][0] * PX, 0.004, c["hip"][1] * PX))
                child(plane(f"{name}_uleg{side}", P["upper_leg"]), hp)
                kn = empty(f"{name}_kn{side}", hp, (0, -0.001, -c["upper_leg_len"] * PX))
                child(plane(f"{name}_lleg{side}", P["lower_leg"]), kn)
                an = empty(f"{name}_an{side}", kn, (0, -0.001, -c["lower_leg_len"] * PX))
                shoe = child(plane(f"{name}_shoe{side}", P["shoe"]), an, (0, -0.001, 0))
                if sgn < 0: shoe.scale.x = -1
                j["hp" + side], j["kn" + side] = hp, kn
        rigs[name] = dict(root=root, hip=hip, neck=neck, heads=heads, j=j, hip_h=hip_h, depth=depth)

    # background (far) and foreground plant (near) for parallax
    cam_d = 14.2; bg_d = 3.0
    bgp = D["bg"]; s_bg = (10.24 * (cam_d + bg_d) / cam_d) * 1.12 / bgp["h"]
    bg = plane("bg", dict(bgp, pivot=[bgp["w"] / 2, bgp["h"] / 2]), scale_px=s_bg)
    bg.location = (0, bg_d, (1235 - 640) * U)
    fg = plane("fg_plant", D["fg_plant"], scale_px=PX * 1.0); fg.location = (2.35, -3.2, -0.5)

    # camera
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam)
    cam.rotation_euler = (math.radians(90), 0, 0); sc.camera = cam
    cd.lens = 50; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
    cd.dof.use_dof = True; cd.dof.focus_distance = cam_d; cd.dof.aperture_fstop = 2.0
    cd.clip_end = 100

    # render settings
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    sc.render.fps = A["fps"]
    sc.view_settings.view_transform = 'Standard'
    try: sc.eevee.taa_render_samples = 24
    except Exception as ex: L("samples", ex)
    sc.render.use_motion_blur = True
    try: sc.render.motion_blur_shutter = 0.5
    except Exception as ex: L("mblur", ex)
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.render.film_transparent = False

    # keyframes
    F = A["frames"]; sc.frame_start, sc.frame_end = 1, len(F)
    last_vis = {}
    def vis(ob, on, f):
        if last_vis.get(ob.name) == on: return
        last_vis[ob.name] = on
        ob.hide_render = not on; ob.hide_viewport = not on
        ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)
    def rot(ob, deg, f):
        ob.rotation_euler.y = -math.radians(deg); ob.keyframe_insert("rotation_euler", index=1, frame=f)
    for i, fr in enumerate(F):
        f = i + 1
        for name, R in rigs.items():
            v = fr[name]; root = R["root"]
            root.location = (v["x"], R["depth"], R["hip_h"] * U + v["z"]); root.keyframe_insert("location", frame=f)
            sq = v["sq"]; root.scale = (1 / math.sqrt(sq), 1, sq); root.keyframe_insert("scale", frame=f)
            rot(R["hip"], v["lean"] + v.get("sway", 0) * 0.4, f)
            rot(R["neck"], v["tilt"] * 0.8, f)
            j = R["j"]
            rot(j["shL"], v["sL"], f); rot(j["elL"], v["eL"], f)
            rot(j["shR"], v["sR"], f); rot(j["elR"], v["eR"], f)
            if "hpL" in j:
                a, b, c2, d2 = v["legs"]
                rot(j["hpL"], a, f); rot(j["knL"], b, f); rot(j["hpR"], c2, f); rot(j["knR"], d2, f)
            for k, ob in R["heads"].items(): vis(ob, k == v["head"], f)
            if name == "bablu":
                vis(j["phone"], v["prop"], f); vis(j["watch"], not v["prop"], f)
                # right arm behind the body when hiding the watch
                dy = 0.012 if v["behind_r"] else -0.024
                if abs(j["shR"].location.y - dy) > 1e-6 or f == 1:
                    j["shR"].location.y = dy; j["shR"].keyframe_insert("location", index=1, frame=f)
        cv = fr["cam"]
        cam.location = (cv["x"], -cam_d, cv["z"]); cam.keyframe_insert("location", frame=f)
        cd.lens = 50 * cv["zoom"]; cd.keyframe_insert("lens", frame=f)
    # constant interpolation for visibility keys
    for ob in sc.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in getattr(ad.action, "fcurves", []):
                if fc.data_path.startswith("hide") or (fc.data_path == "location" and ob.name == "bablu_shR"):
                    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    L("built", len(sc.objects), "objects,", len(F), "frames")

def render(mode="still", frame=60):
    sc = bpy.context.scene
    if mode == "still":
        sc.frame_set(frame); sc.render.filepath = os.path.join(BASE, f"still_{frame:03d}.png")
        sc.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True); L("still ok", sc.render.filepath)
    else:
        ims = sc.render.image_settings
        try:
            ims.media_type = 'VIDEO'
            ims.file_format = 'FFMPEG'
            sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
            sc.render.ffmpeg.constant_rate_factor = 'HIGH'
            sc.render.filepath = os.path.join(BASE, "blender_test_video_only.mp4")
        except Exception as ex:
            L("video fallback to jpg", ex)
            try: ims.media_type = 'IMAGE'
            except Exception: pass
            ims.file_format = 'JPEG'; ims.quality = 92
            os.makedirs(os.path.join(BASE, "frames"), exist_ok=True)
            sc.render.filepath = os.path.join(BASE, "frames", "f_")
        bpy.ops.render.render(animation=True); L("video ok", sc.render.filepath)

try:
    main()
    MODE = globals().get("MM_MODE", "still")
    if MODE == "still":
        for fr_ in (10, 40, 90, 150, 245): render("still", fr_)
    else:
        render("video")
except Exception:
    L("ERROR", traceback.format_exc())
open(os.path.join(BASE, "build_log.txt"), "w").write("\n".join(LOG))
