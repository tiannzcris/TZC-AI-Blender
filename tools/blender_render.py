"""Render settings + render, tumatakbo SA LOOB ng Blender (background). Para sa Blender 4.2+ (na-test sa 5.2).

    "<blender.exe>" -b <Project>/blender/scene.blend --python tools/blender_render.py -- [options]

Options (pagkatapos ng "--"):
    --preset landscape|vertical   1920x1080 o 1080x1920 (default: landscape)
    --quality draft|final         draft: 50% resolution, 16 samples. final: 100%, 64 samples (default: draft)
    --fps 30                      (default: 30)
    --frames 1-120                frame range (default: ang nasa .blend)
    --out <path>                  output na walang extension; .mp4 o .png ang idadagdag
                                  (default: <Project>/renders/<blend-name>_<quality>)
    --still [frame]               isang PNG lang (Lite mode screenshot / preview). Default frame: current
    --samples N                   override ng Eevee render samples
    --save                        i-save ang settings sa .blend (default: hindi binabago ang .blend)

Halimbawa:
    blender -b E-LIKAS-Video/blender/intro.blend --python tools/blender_render.py -- --preset vertical --still 1
    blender -b E-LIKAS-Video/blender/intro.blend --python tools/blender_render.py -- --preset vertical --quality final
"""
import argparse
import os
import sys

import bpy

PRESETS = {"landscape": (1920, 1080), "vertical": (1080, 1920)}
QUALITY = {"draft": (50, 16), "final": (100, 64)}


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(prog="blender_render.py")
    ap.add_argument("--preset", choices=PRESETS, default="landscape")
    ap.add_argument("--quality", choices=QUALITY, default="draft")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--frames")
    ap.add_argument("--out")
    ap.add_argument("--still", nargs="?", const="current")
    ap.add_argument("--samples", type=int)
    ap.add_argument("--save", action="store_true")
    return ap.parse_args(argv)


def default_out(quality):
    blend = bpy.data.filepath
    if not blend:
        return os.path.abspath(os.path.join("renders", f"untitled_{quality}"))
    blend_dir = os.path.dirname(blend)
    project = os.path.dirname(blend_dir) if os.path.basename(blend_dir).lower() == "blender" else blend_dir
    name = os.path.splitext(os.path.basename(blend))[0]
    return os.path.join(project, "renders", f"{name}_{quality}")


def set_engine(scene):
    items = [e.identifier for e in scene.render.bl_rna.properties["engine"].enum_items]
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):  # 5.x / 4.2–4.4
        if eng in items:
            scene.render.engine = eng
            return eng
    raise RuntimeError(f"Walang Eevee engine: {items}")


def set_media(im, video):
    if "media_type" in im.bl_rna.properties:  # Blender 5.0+
        im.media_type = "VIDEO" if video else "IMAGE"
    im.file_format = "FFMPEG" if video else "PNG"


def main():
    a = parse()
    scene = bpy.context.scene
    r = scene.render
    eng = set_engine(scene)

    w, h = PRESETS[a.preset]
    pct, samples = QUALITY[a.quality]
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, pct
    r.pixel_aspect_x = r.pixel_aspect_y = 1
    r.fps, r.fps_base = a.fps, 1.0
    scene.eevee.taa_render_samples = a.samples or samples
    if a.frames:
        s, _, e = a.frames.partition("-")
        scene.frame_start, scene.frame_end = int(s), int(e or s)

    out = os.path.abspath(a.out) if a.out else default_out(a.quality)
    out = os.path.splitext(out)[0] if out.lower().endswith((".mp4", ".png")) else out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    r.use_file_extension = True

    if a.still is not None:
        if a.still != "current":
            scene.frame_set(int(a.still))
        set_media(r.image_settings, video=False)
        r.image_settings.color_mode = "RGB"
        r.filepath = f"{out}_f{scene.frame_current:04d}.png"
        print(f"[blender_render] still: {eng} {w}x{h} @{pct}% samples={scene.eevee.taa_render_samples} -> {r.filepath}")
        bpy.ops.render.render(write_still=True)
    else:
        set_media(r.image_settings, video=True)
        r.image_settings.color_mode = "RGB"
        f = r.ffmpeg
        f.format, f.codec = "MPEG4", "H264"
        f.constant_rate_factor = "HIGH" if a.quality == "final" else "MEDIUM"
        f.ffmpeg_preset = "GOOD"
        f.gopsize = a.fps
        has_audio = bool(scene.sequence_editor) and any(
            s.type == "SOUND" for s in getattr(scene.sequence_editor, "strips_all",
                                               getattr(scene.sequence_editor, "sequences_all", [])))
        f.audio_codec = "AAC" if has_audio else "NONE"
        if has_audio:
            f.audio_bitrate, f.audio_mixrate, f.audio_channels = 192, 48000, "STEREO"
        r.filepath = out + ".mp4"
        n = scene.frame_end - scene.frame_start + 1
        print(f"[blender_render] video: {eng} {w}x{h} @{pct}% {a.fps}fps frames {scene.frame_start}-{scene.frame_end} "
              f"({n / a.fps:.1f}s) samples={scene.eevee.taa_render_samples} audio={f.audio_codec} -> {r.filepath}")
        bpy.ops.render.render(animation=True)

    if a.save and bpy.data.filepath:
        bpy.ops.wm.save_mainfile()
        print(f"[blender_render] saved settings: {bpy.data.filepath}")
    print("[blender_render] done")


main()
