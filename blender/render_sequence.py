import os
import sys
import time
import bpy


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
BLEND_PATH = os.path.join(SCRIPT_DIR, "mechanical_watch.blend")
PREVIEW_DIR = os.path.join(SCRIPT_DIR, "previews")
FRAMES_DIR = os.path.join(PROJECT_DIR, "frames")


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []

    cfg = {
        "mode": "preview",
        "samples": 48,
        "res_x": 1280,
        "res_y": 720,
        "frames": [1, 34, 54, 74, 98, 120],
        "quality": 86,
        "start": 1,
        "end": 120,
        "step": 1,
        "out_dir": None,
    }
    for a in argv:
        if a.startswith("--mode="):
            cfg["mode"] = a.split("=", 1)[1]
        elif a.startswith("--samples="):
            cfg["samples"] = int(a.split("=", 1)[1])
        elif a.startswith("--res="):
            w, h = a.split("=", 1)[1].lower().split("x")
            cfg["res_x"], cfg["res_y"] = int(w), int(h)
        elif a.startswith("--frames="):
            cfg["frames"] = [int(x) for x in a.split("=", 1)[1].split(",") if x.strip()]
        elif a.startswith("--quality="):
            cfg["quality"] = int(a.split("=", 1)[1])
        elif a.startswith("--start="):
            cfg["start"] = int(a.split("=", 1)[1])
        elif a.startswith("--end="):
            cfg["end"] = int(a.split("=", 1)[1])
        elif a.startswith("--step="):
            cfg["step"] = int(a.split("=", 1)[1])
        elif a.startswith("--out="):
            cfg["out_dir"] = a.split("=", 1)[1]
    return cfg


def configure_render(scene, cfg):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.samples = cfg["samples"]
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.render.resolution_x = cfg["res_x"]
    scene.render.resolution_y = cfg["res_y"]
    scene.render.resolution_percentage = 100

    # Ensure CUDA GPU is active (OptiX hits PTX compiler error on current driver + Blender 5.2.2)
    cprefs = bpy.context.preferences.addons.get("cycles")
    if cprefs:
        for backend in ("CUDA", "CPU"):
            try:
                cprefs.preferences.compute_device_type = backend
                cprefs.preferences.get_devices()
                used = []
                for dev in cprefs.preferences.devices:
                    if dev.type == backend:
                        dev.use = True
                        used.append(dev.name)
                    else:
                        dev.use = False
                if used:
                    scene.cycles.device = "GPU" if backend == "CUDA" else "CPU"
                    try:
                        scene.cycles.denoiser = "OPENIMAGEDENOISE"
                    except Exception:
                        pass
                    print(f"[INFO] Cycles backend={backend}, devices={used}", flush=True)
                    break
            except Exception as e:
                print(f"[WARN] Backend {backend} failed: {e}", flush=True)


def main():
    cfg = parse_args()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    configure_render(scene, cfg)

    if cfg["mode"] == "preview":
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        scene.render.image_settings.file_format = "PNG"
        for f in cfg["frames"]:
            scene.frame_set(f)
            out_path = os.path.join(PREVIEW_DIR, f"preview_{f:04d}.png")
            scene.render.filepath = out_path
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[PREVIEW] frame={f:04d} saved={out_path} dt={time.time() - t0:.2f}s", flush=True)
    elif cfg["mode"] == "sequence":
        out_dir = cfg["out_dir"] or FRAMES_DIR
        os.makedirs(out_dir, exist_ok=True)
        scene.render.image_settings.file_format = "WEBP"
        scene.render.image_settings.quality = cfg["quality"]
        total_t0 = time.time()
        count = 0
        for f in range(cfg["start"], cfg["end"] + 1, cfg["step"]):
            count += 1
            scene.frame_set(f)
            out_path = os.path.join(out_dir, f"frame_{count:04d}.webp")
            scene.render.filepath = out_path
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[SEQ] out={count:04d} src_frame={f:04d} dt={time.time() - t0:.2f}s", flush=True)
        print(f"[DONE] Rendered {count} frames in {time.time() - total_t0:.1f}s -> {out_dir}", flush=True)
    else:
        raise ValueError(f"Unknown mode: {cfg['mode']}")


if __name__ == "__main__":
    main()
