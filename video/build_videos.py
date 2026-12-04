# -*- coding: utf-8 -*-
"""台本(JSON) から、ナレーション音声つきの解説動画(MP4)を作る。

各シーン: スライド(HTML→PNG) + 音声(edge-tts)。
- 図解シーンは "stages"(段階ごとの図) を指定でき、ナレーション中に図が
  「正規の流れ → 攻撃経路が現れる」の順で切り替わる(アニメ)。
- 画面全体のズームはかけない(静止＋段階表示の切り替えのみ)。

使い方:
  python3 build_videos.py --json narration/2026-12-02_news.json --out out/news.mp4
  python3 build_videos.py --json ... --out ... --silent   # 音声合成せず無音(確認用)
依存: ffmpeg, (音声)edge-tts, (スライド)playwright+chromium。
"""
import argparse, json, os, subprocess, tempfile, html as htmllib, shutil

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
.diagram{flex:1;display:flex;flex-direction:column;min-height:0;gap:20px}
.diagram h2{font-size:48px;margin:2px 0 4px}
.canvas{flex:1;display:flex;align-items:center;justify-content:center;min-height:0}
.canvas img{max-width:100%;max-height:100%;object-fit:contain}
.note{background:#1f2c49;border-radius:14px;padding:18px 28px;display:flex;flex-direction:column;gap:10px}
.note .row{font-size:32px;line-height:1.4;display:flex;gap:16px;align-items:baseline}
.note .row b{flex:none;color:#10151d;background:#8fb0ff;border-radius:8px;padding:2px 14px;font-size:25px}
.note .row.when b{background:#f0b24a}
"""

def esc(s): return htmllib.escape(str(s))

def scene_html(sc, foot_date, img_abs=None):
    foot = f'<div class="foot"><span>KEDA Daily Digest</span><span>{esc(foot_date)}</span></div>'
    if img_abs:
        note = sc.get("note") or {}
        rows = ""
        if note.get("use"):
            rows += f'<div class="row"><b>使い所</b><span>{esc(note["use"])}</span></div>'
        if note.get("when"):
            rows += f'<div class="row when"><b>いつ試す</b><span>{esc(note["when"])}</span></div>'
        noteh = f'<div class="note">{rows}</div>' if rows else ""
        body = f'<div class="diagram"><div class="kick">{esc(sc.get("kicker",""))}</div>' \
               f'<h2>{esc(sc.get("heading",""))}</h2>' \
               f'<div class="canvas"><img src="file://{img_abs}"></div>{noteh}</div>'
        cls = ""
    elif sc.get("title_slide"):
        body = f'<div class="bar"></div><div class="kick">{esc(sc.get("kicker",""))}</div>' \
               f'<h1>{esc(sc.get("heading",""))}<span class="sub">{esc(foot_date)}</span></h1>'
        cls = "center"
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
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>' \
           f'<body class="{cls}">{body}{foot}</body></html>'

def scene_frames(sc, foot_date, jdir):
    """シーンを 1 枚以上の HTML フレームにする(stages があれば複数)。"""
    if sc.get("stages"):
        return [scene_html(sc, foot_date, os.path.abspath(os.path.join(jdir, s))) for s in sc["stages"]]
    if sc.get("image"):
        return [scene_html(sc, foot_date, os.path.abspath(os.path.join(jdir, sc["image"])))]
    return [scene_html(sc, foot_date)]

def render_pngs(htmls, outdir):
    from playwright.sync_api import sync_playwright
    paths = []
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        for i, h in enumerate(htmls):
            hp = os.path.join(outdir, f"f{i:03d}.html")
            open(hp, "w", encoding="utf-8").write(h)
            pg.goto("file://" + hp)
            pg.wait_for_timeout(180)
            pp = os.path.join(outdir, f"f{i:03d}.png")
            pg.screenshot(path=pp, clip={"x": 0, "y": 0, "width": W, "height": H})
            paths.append(pp)
        br.close()
    return paths

def tts(text, voice, out_mp3, silent, rate="+0%"):
    if silent:
        dur = max(4.0, round(len(text) * 0.16, 2))
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                        "-t", f"{dur}", "-q:a", "9", out_mp3], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return dur
    cmd = ["edge-tts", "--voice", voice, "--text", text, "--write-media", out_mp3]
    if rate and rate != "+0%":
        cmd += ["--rate", rate]
    subprocess.run(cmd, check=True)
    return probe_dur(out_mp3)

def probe_dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nk=1:nw=1", path], capture_output=True, text=True).stdout.strip()
    return float(out)

def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise SystemExit(r.stderr.decode()[-1500:])

def scene_clip(pngs, mp3, out, dur):
    """1シーン分のクリップ。pngs が複数なら段階表示(クロスフェードで切り替え)。"""
    vdur = round(dur + 0.4, 2)
    foi = f"fade=t=in:st=0:d=0.3,fade=t=out:st={max(0.0, vdur-0.3):.2f}:d=0.3"
    if len(pngs) == 1:
        vf = f"scale={W}:{H},fps={FPS},{foi},format=yuv420p,setsar=1"
        run(["ffmpeg", "-y", "-loop", "1", "-t", f"{vdur}", "-i", pngs[0], "-i", mp3,
             "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "1:a",
             "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-r", str(FPS),
             "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-shortest", out])
        return
    n = len(pngs)
    t = 0.6
    seg = round((vdur + t * (n - 1)) / n, 3)   # xfade 後の総尺が vdur になるよう各段の長さを決める
    inputs = []
    for p in pngs:
        inputs += ["-loop", "1", "-t", f"{seg}", "-i", p]
    chains = [f"[{i}:v]scale={W}:{H},fps={FPS},format=yuv420p,setsar=1[v{i}]" for i in range(n)]
    prev, off, xf = "v0", seg - t, []
    for i in range(1, n):
        o = f"x{i}"
        xf.append(f"[{prev}][v{i}]xfade=transition=fade:duration={t}:offset={off:.3f}[{o}]")
        prev, off = o, off + seg - t
    graph = ";".join(chains + xf) + f";[{prev}]{foi},setsar=1[v]"
    run(["ffmpeg", "-y", *inputs, "-i", mp3, "-filter_complex", graph,
         "-map", "[v]", "-map", f"{n}:a",
         "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-shortest", out])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--silent", action="store_true")
    ap.add_argument("--scenes", type=int, default=0)
    a = ap.parse_args()

    data = json.load(open(a.json, encoding="utf-8"))
    voice = data.get("voice", "ja-JP-NanamiNeural")
    rate = data.get("rate", "+15%")   # ニュースは少しテンポ早め。JSON の "rate" で上書き可
    fdate = data.get("date", "")
    scenes = data["scenes"][:a.scenes] if a.scenes else data["scenes"]
    jdir = os.path.dirname(os.path.abspath(a.json))

    work = tempfile.mkdtemp(prefix="kedavid_")
    try:
        frames, counts = [], []
        for sc in scenes:
            fl = scene_frames(sc, fdate, jdir)
            counts.append(len(fl)); frames.extend(fl)
        pngs = render_pngs(frames, work)
        # per-scene に分配
        clips, idx = [], 0
        for i, sc in enumerate(scenes):
            group = pngs[idx:idx + counts[i]]; idx += counts[i]
            mp3 = os.path.join(work, f"a{i:02d}.mp3")
            d = tts(sc["narration"], voice, mp3, a.silent, rate)
            clip = os.path.join(work, f"c{i:02d}.mp4")
            scene_clip(group, mp3, clip, d)
            clips.append(clip)
            print(f"  scene {i+1}/{len(scenes)}  {d:.1f}s  frames={counts[i]}")
        listf = os.path.join(work, "list.txt")
        with open(listf, "w") as f:
            for c in clips:
                f.write(f"file '{c}'\n")
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        tmp = a.out + ".tmp.mp4"
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listf,
             "-c", "copy", "-movflags", "+faststart", tmp])
        os.replace(tmp, a.out)
        print("OK:", a.out, f"({probe_dur(a.out):.1f}s)")
    finally:
        shutil.rmtree(work, ignore_errors=True)

if __name__ == "__main__":
    main()
