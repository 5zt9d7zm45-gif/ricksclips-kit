"""Generate RicksClips-style shots with the Runway API.

Pipeline per shot (MASTER_ALGORITHM.md §3):
  1. text_to_image  -> vertical keyframe: flat 2D character composited into a 3D scene
  2. image_to_video -> short clip animated from that keyframe (slow camera, ambient motion)
Outputs are downloaded to out/<title>/ (Runway URLs expire in 24-48 h).

Usage:
  python generate_shots.py shots.example.json --dry-run     # print prompts + credit estimate, no API calls
  python generate_shots.py shots.example.json               # live run (needs RUNWAYML_API_SECRET)
  python generate_shots.py shots.json --only 01_hook --images-only
"""
import argparse, base64, json, mimetypes, os, pathlib, sys, urllib.request

IMAGE_MODEL = "gen4_image"      # 1080:1920 supported; 8 credits per 1080p image
IMAGE_RATIO = "1080:1920"
VIDEO_MODELS = {
    # model: (ratio, allowed durations, credits per second)
    "veo3.1_fast": ("1080:1920", [4, 6, 8], 10),   # native 1080x1920, audio off
    "gen4.5":      ("720:1280", list(range(2, 11)), 12),
    "gen4_turbo":  ("720:1280", list(range(2, 11)), 5),
}
IMAGE_CREDITS = 8

SCENE_TMPL = (
    "{scene}. Realistic Unreal Engine 5 render, PBR materials, volumetric fog, one warm practical light "
    "({light}) casting long soft shadows, cool blue sky fill, shallow depth of field, subtle film grain, "
    "muted cinematic grade, 35mm lens, vertical 9:16."
)
CHAR_TMPL = (
    "A flat 2D cartoon character @{tag} ({desc}), drawn in a simple meme-comic style: perfectly round white head, "
    "tiny solid black dot eyes, minimal straight-line mouth, thin stick-like limbs, flat colored clothing, "
    "bold black outline, composited into a photorealistic 3D scene: "
)
CHAR_TAIL = (
    " Character {pose}, occupying about 1/5 of the vertical frame, completely flat 2D, "
    "no cast shadow from the character, no 3D shading on the character."
)
MOTION_TMPL = (
    "{camera}. The flat 2D cartoon character stays flat and barely moves (small pose shift only). "
    "No camera shake, no rotation, no cuts."
)


def as_uri(path_or_url):
    """Local file -> data URI; URLs pass through."""
    if path_or_url.startswith(("http://", "https://", "data:")):
        return path_or_url
    mime = mimetypes.guess_type(path_or_url)[0] or "image/png"
    return f"data:{mime};base64," + base64.b64encode(pathlib.Path(path_or_url).read_bytes()).decode()


def image_prompt(shot, characters):
    scene = SCENE_TMPL.format(scene=shot["scene"], light=shot.get("light", "an oil lamp"))
    tag = shot.get("character")
    if not tag:
        return scene, []
    c = characters[tag]
    refs = [{"uri": as_uri(c["image"]), "tag": tag}] if c.get("image") else []
    prompt = CHAR_TMPL.format(tag=tag, desc=c["description"]) + scene + CHAR_TAIL.format(pose=shot.get("pose", "standing"))
    if not refs:  # no reference image: drop the @tag mention
        prompt = prompt.replace(f"@{tag} ", "")
    return prompt, refs


def snap_duration(seconds, allowed):
    return min(allowed, key=lambda d: (abs(d - seconds), -d))


def download(url, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url) as r, open(dest, "wb") as f:
        f.write(r.read())
    return dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shots")
    ap.add_argument("--video-model", default="veo3.1_fast", choices=VIDEO_MODELS)
    ap.add_argument("--only", nargs="*", help="shot ids to generate")
    ap.add_argument("--images-only", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out", default="out")
    a = ap.parse_args()

    spec = json.loads(pathlib.Path(a.shots).read_text())
    shots = [s for s in spec["shots"] if not a.only or s["id"] in a.only]
    ratio, durations, cps = VIDEO_MODELS[a.video_model]
    outdir = pathlib.Path(a.out) / spec.get("title", "untitled")

    total = 0
    plan = []
    for s in shots:
        prompt, refs = image_prompt(s, spec.get("characters", {}))
        dur = snap_duration(s.get("seconds", 4), durations)
        cost = IMAGE_CREDITS + (0 if a.images_only else dur * cps)
        total += cost
        if len(prompt) > 1000:
            sys.exit(f"[{s['id']}] image prompt is {len(prompt)} chars (max 1000); shorten scene/pose.")
        plan.append((s, prompt, refs, dur))
        print(f"[{s['id']}] image {IMAGE_MODEL} {IMAGE_RATIO}"
              + ("" if a.images_only else f" -> video {a.video_model} {ratio} {dur}s")
              + f"  ~{cost} credits")
        if a.dry_run:
            print("   image prompt:", prompt)
            print("   motion prompt:", MOTION_TMPL.format(camera=s.get("camera", "static camera")))
    print(f"Estimated total: {total} credits (~${total / 100:.2f})")
    if a.dry_run:
        return

    if not os.environ.get("RUNWAYML_API_SECRET"):
        sys.exit("RUNWAYML_API_SECRET is not set. Add it to your environment (never commit it).")

    from runwayml import RunwayML, TaskFailedError
    client = RunwayML()
    manifest = []
    for s, prompt, refs, dur in plan:
        try:
            img = client.text_to_image.create(
                model=IMAGE_MODEL, ratio=IMAGE_RATIO, prompt_text=prompt,
                **({"reference_images": refs} if refs else {}),
            ).wait_for_task_output()
            img_url = img.output[0]
            png = download(img_url, outdir / f"{s['id']}.png")
            entry = {"id": s["id"], "image": str(png)}
            print(f"[{s['id']}] keyframe -> {png}")
            if not a.images_only:
                kwargs = dict(model=a.video_model, prompt_image=img_url, ratio=ratio, duration=dur,
                              prompt_text=MOTION_TMPL.format(camera=s.get("camera", "static camera"))[:1000])
                if a.video_model.startswith("veo"):
                    kwargs["audio"] = False  # voiceover is added in the edit
                vid = client.image_to_video.create(**kwargs).wait_for_task_output()
                mp4 = download(vid.output[0], outdir / f"{s['id']}.mp4")
                entry["video"] = str(mp4)
                print(f"[{s['id']}] clip -> {mp4}")
            manifest.append(entry)
        except TaskFailedError as e:
            print(f"[{s['id']}] FAILED: {e.task_details}", file=sys.stderr)
            manifest.append({"id": s["id"], "error": str(e.task_details)})
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print("Manifest:", outdir / "manifest.json")


if __name__ == "__main__":
    main()
