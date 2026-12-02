# -*- coding: utf-8 -*-
"""台本(JSON) から、ナレーション音声つきの「動く」解説動画(MP4)を作る。

各シーン: スライド(HTML→PNG) + 音声(edge-tts) を作り、
ゆっくりズーム(Ken Burns)で音声の長さぶんの動画クリップにして連結する。

使い方:
  python3 build_videos.py --json narration/2026-12-02_news.json --out out/news.mp4
  python3 build_videos.py --json ... --out ... --silent      # 音声合成せず無音(組み立て確認用)
  python3 build_videos.py --json ... --out ... --scenes 3     # 先頭3シーンだけ(確認用)

依存: ffmpeg, (音声)edge-tts, (スライド)playwright+chromium。
"""
import argparse, json, os, subprocess, sys, tempfile, html as htmllib, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1920, 1080, 30

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden}
body{background:#10151d;color:#e6ebf2;font-family:"Noto Sans CJK JP","Noto Sans JP","Noto Sans CJK SC",sans-serif;
  padding:84px 104px;display:flex;flex-direction:column}
.kick{font-size:30px;color:#8fb0ff;letter-spacing:.06em;font-weight:700}
h1{font-size:92px;line-height:1.18;font-weight:900;margin-top:8px}
h1 .sub{display:block;font-size:40px;color:#98a5b6;font-weight:700;margin-top:24px}
h2{font-size:60px;line-height:1.3;font-weight:900;margin:6px 0 44px}
ul{list-style:none;display:flex;flex-direction:column;gap:34px;margin-top:4px}
li{font-size:42px;line-height:1.45;padding-left:46px;position:relative;font-weight:700}
li:before{content:"";position:absolute;left:0;top:16px;width:22px;height:22px;border-radius:6px;background:#8fb0ff}
li.c:before{background:#ff806b}
li small{display:block;font-size:30px;color:#9fb0c4;margin-top:8px;font-weight:400}
.foot{margin-top:auto;font-size:28px;color:#6b7a8d;display:flex;justify-content:space-between;border-top:1px solid #2c3746;padding-top:22px}
.bar{height:10px;background:#8fb0ff;border-radius:6px;width:160px;margin-bottom:40px}
.center{justify-content:center}
.diagram{flex:1;display:flex;flex-direction:column;min-height:0;gap:22px}
.diagram h2{font-size:50px;margin:2px 0 6px}
.canvas{flex:1;display:flex;align-items:center;justify-content:center;min-height:0}
.canvas img{max-width:100%;max-height:100%;object-fit:contain}
.note{background:#1f2c49;border-radius:14px;padding:20px 30px;display:flex;flex-direction:column;gap:12px}
.note .row{font-size:33px;line-height:1.4;display:flex;gap:16px;align-items:baseline}
.note .row b{flex:none;color:#10151d;background:#8fb0ff;border-radius:8px;padding:2px 14px;font-size:26px}
.note .row.when b{background:#f0b24a}
"""

def esc(s): return htmllib.escape(str(s))

def scene_html(sc, foot_date):
    if sc.get("title_slide"):
        sub = f'<span class="sub">{esc(sc.get("sub", foot_date))}</span>' if True else ""
        body = f'<div class="bar"></div><div class="kick">{esc(sc.get("kicker",""))}</div>' \
               f'<h1>{esc(sc.get("heading",""))}<span class="sub">{esc(foot_date)}</span></h1>'
        cls = "center"
    elif sc.get("_img_abs"):
        note = sc.get("note") or {}
        rows = ""
        if note.get("use"):
            rows += f'<div class="row"><b>使い所</b><span>{esc(note["use"])}</span></div>'
        if note.get("when"):
            rows += f'<div class="row when"><b>いつ試す</b><span>{esc(note["when"])}</span></div>'
        noteh = f'<div class="note">{rows}</div>' if rows else ""
        body = f'<div class="diagram"><div class="kick">{esc(sc.get("kicker",""))}</div>' \
               f'<h2>{esc(sc.get("heading",""))}</h2>' \
               f'<div class="canvas"><img src="file://{sc["_img_abs"]}"></div>{noteh}</div>'
        cls = ""
    else:
        lis = []
        for b in sc.get("bullets", []):
            c = " class=c" if b.get("crit") else ""
            sub = f'<small>{esc(b["sub"])}</small>' if b.get("sub") else ""
            lis.append(f'<li{c}>{esc(b["main"])}{sub}</li>')
        ul = "<ul>" + "".join(lis) + "</ul>" if lis else ""
        body = f'<div class="kick">{esc(sc.get("kicker",""))}</div>' \
               f'<h2>{esc(sc.get("heading",""))}</h2>{ul}'
        cls = ""
    foot = f'<div class="foot"><span>KEDA Daily Digest</span><span>{esc(foot_date)}</span></div>'
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>' \
           f'<body class="{cls}">{body}{foot}</body></html>'

def render_slides(htmls, outdir):
    from playwright.sync_api import sync_playwright
    paths = []
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        for i, h in enumerate(htmls):
            hp = os.path.join(outdir, f"s{i:02d}.html")
            open(hp, "w", encoding="utf-8").write(h)
            pg.goto("file://" + hp)
            pg.wait_for_timeout(200)
            pp = os.path.join(outdir, f"s{i:02d}.png")
            pg.screenshot(path=pp, clip={"x": 0, "y": 0, "width": W, "height": H})
            paths.append(pp)
        br.close()
    return paths

def tts(text, voice, out_mp3, silent):
    if silent:
        dur = max(4.0, round(len(text) * 0.16, 2))
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i",
                        f"anullsrc=r=24000:cl=mono", "-t", f"{dur}",
                        "-q:a", "9", out_mp3], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return dur
    subprocess.run(["edge-tts", "--voice", voice, "--text", text, "--write-media", out_mp3],
                   check=True)
    return probe_dur(out_mp3)

def probe_dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nk=1:nw=1", path], capture_output=True, text=True).stdout.strip()
    return float(out)

def scene_clip(png, mp3, out_mp4, dur, idx):
    vdur = round(dur + 0.45, 2)
    frames = int(vdur * FPS)
    # Ken Burns: ゆっくりズーム。偶数シーンは拡大、奇数は縮小方向で単調さを避ける。
    if idx % 2 == 0:
        z = "min(zoom+0.00018,1.10)"
    else:
        z = "if(lte(zoom,1.0),1.10,max(zoom-0.00018,1.0))"
    vf = (f"scale={W*2}:{H*2},zoompan=z='{z}':d={frames}:"
          f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS},"
          f"fade=t=in:st=0:d=0.3,fade=t=out:st={vdur-0.3:.2f}:d=0.3,format=yuv420p")
    subprocess.run(["ffmpeg", "-y", "-loop", "1", "-t", f"{vdur}", "-i", png,
                    "-i", mp3, "-filter_complex", f"[0:v]{vf}[v]",
                    "-map", "[v]", "-map", "1:a",
                    "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
                    "-shortest", out_mp4], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--silent", action="store_true")
    ap.add_argument("--scenes", type=int, default=0, help="先頭N件だけ(0=全部)")
    a = ap.parse_args()

    data = json.load(open(a.json, encoding="utf-8"))
    voice = data.get("voice", "ja-JP-NanamiNeural")
    fdate = data.get("date", "")
    scenes = data["scenes"]
    if a.scenes:
        scenes = scenes[:a.scenes]

    jdir = os.path.dirname(os.path.abspath(a.json))
    for sc in scenes:
        if sc.get("image"):
            sc["_img_abs"] = os.path.abspath(os.path.join(jdir, sc["image"]))

    work = tempfile.mkdtemp(prefix="kedavid_")
    try:
        htmls = [scene_html(sc, fdate) for sc in scenes]
        pngs = render_slides(htmls, work)
        clips = []
        for i, sc in enumerate(scenes):
            mp3 = os.path.join(work, f"a{i:02d}.mp3")
            d = tts(sc["narration"], voice, mp3, a.silent)
            clip = os.path.join(work, f"c{i:02d}.mp4")
            scene_clip(pngs[i], mp3, clip, d, i)
            clips.append(clip)
            print(f"  scene {i+1}/{len(scenes)}  {d:.1f}s")
        listf = os.path.join(work, "list.txt")
        with open(listf, "w") as f:
            for c in clips:
                f.write(f"file '{c}'\n")
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        tmp = a.out + ".tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listf,
                        "-c", "copy", "-movflags", "+faststart", tmp], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        os.replace(tmp, a.out)
        print("OK:", a.out, f"({probe_dur(a.out):.1f}s)")
    finally:
        shutil.rmtree(work, ignore_errors=True)

if __name__ == "__main__":
    main()
