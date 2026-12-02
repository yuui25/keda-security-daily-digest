# -*- coding: utf-8 -*-
"""台本(JSON) から、ネオン縦型(1080x1920)のアニメ解説動画を作る。

- 各シーンの「動くHTML(SVGアニメ)」を Playwright で録画し、
  edge-tts のナレーションを乗せ、字幕(SRT)を焼き込んで連結する。
- 主人公(被害者)はユーザー画像、ハッカーはオリジナルSVG。
- 画面全体のズームはかけない(動きは図のアニメと光の流れ)。

使い方:
  python3 build_neon.py --json narration/2026-12-02_portswigger_neon.json --out out/ps.mp4
  python3 build_neon.py ... --silent   # 音声合成せず無音(組み立て確認用)
依存: ffmpeg(libass), edge-tts, playwright+chromium, fonts-noto-cjk
"""
import argparse, json, os, subprocess, tempfile, shutil, html as H

HERE = os.path.dirname(os.path.abspath(__file__))
AVATAR = os.path.join(HERE, "assets", "avatar.jpg")
W, Hh, FPS = 1080, 1920, 30

BASE_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden}
body{background:radial-gradient(120% 80% at 50% 16%,#141033 0%,#0a0a1a 45%,#05060d 100%);
  font-family:"Noto Sans CJK JP","Noto Sans JP",sans-serif;color:#e9e9ff;position:relative}
.stars{position:absolute;inset:0;background-image:
  radial-gradient(1.5px 1.5px at 20% 12%,#8f8fff88,transparent),
  radial-gradient(1.5px 1.5px at 70% 22%,#9f7fff66,transparent),
  radial-gradient(1.5px 1.5px at 40% 30%,#ffffff55,transparent),
  radial-gradient(2px 2px at 85% 40%,#7fe0ff55,transparent),
  radial-gradient(1.5px 1.5px at 15% 55%,#ffffff44,transparent);}
.top{position:absolute;top:70px;left:60px;right:60px}
.kick{font-size:30px;letter-spacing:.35em;color:#b58bff;font-weight:700}
.kick .sq{display:inline-block;width:22px;height:22px;background:#7a4bff;border-radius:5px;margin-right:16px;vertical-align:-2px;box-shadow:0 0 18px #7a4bff}
.chips{margin-top:22px;display:flex;gap:16px;flex-wrap:wrap}
.chip{font-size:26px;color:#c7bfff;border:1px solid #4b3f7a;border-radius:10px;padding:6px 18px;background:#1a1636aa}
.eyebrow{margin-top:36px;text-align:center;font-size:30px;letter-spacing:.3em;color:#9a7bff;font-weight:700}
.title{text-align:center;font-size:82px;font-weight:900;margin-top:10px;text-shadow:0 0 26px #8a5bff,0 0 60px #5a3bff99;line-height:1.15}
svg.scene{position:absolute;top:500px;left:0;width:1080px;height:650px}
.box{fill:#15132e;stroke:#6f5bff;stroke-width:2.5;filter:drop-shadow(0 0 12px #6f5bff66)}
.boxr{fill:#241320;stroke:#ff6b6b;stroke-width:2.5;filter:drop-shadow(0 0 14px #ff6b6b88)}
.label{font-size:30px;fill:#dfe6ff;font-weight:700}
.tag{fill:#1b1740;stroke:#7a66ff;stroke-width:2}
.pulse{fill:#7fe0ff;filter:drop-shadow(0 0 14px #7fe0ff)}
.atkpulse{fill:#ff6b6b;filter:drop-shadow(0 0 16px #ff6b6b)}
.draw{stroke-dasharray:1400;stroke-dashoffset:1400;animation:draw 1.5s ease-out .2s forwards}
@keyframes draw{to{stroke-dashoffset:0}}
.atkgrp{opacity:0;animation:fadein .8s linear 2.6s forwards}
@keyframes fadein{to{opacity:1}}
.char{position:absolute;width:250px;height:250px;top:1200px}
.victim{left:46px}.hacker{right:46px}
.av{width:250px;height:250px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 5px #7fe0ff,0 0 34px #7fe0ffaa;animation:bob 2.4s ease-in-out infinite}
.hacker svg{animation:bob 2.7s ease-in-out infinite}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}
.cname{position:absolute;width:250px;text-align:center;top:1150px;font-size:32px;font-weight:900}
.vname{left:46px;color:#7fe0ff}.hname{right:46px;color:#ff8a8a}
.points{position:absolute;top:720px;left:80px;right:80px;display:flex;flex-direction:column;gap:46px}
.pt{font-size:52px;font-weight:800;line-height:1.35;padding-left:54px;position:relative}
.pt:before{content:"";position:absolute;left:0;top:18px;width:26px;height:26px;border-radius:7px;background:#7a4bff;box-shadow:0 0 16px #7a4bff}
.pt.c:before{background:#ff6b6b;box-shadow:0 0 16px #ff6b6b}
.pt small{display:block;font-size:34px;color:#b9b2e0;font-weight:500;margin-top:8px}
"""

def esc(s): return H.escape(str(s))

HACKER_SVG = """<svg viewBox="0 0 120 120" width="250" height="250">
 <circle cx="60" cy="60" r="58" fill="#160f2b"/>
 <path d="M22 100 Q22 38 60 34 Q98 38 98 100 Z" fill="#2a2350" stroke="#6f5bff" stroke-width="2.5"/>
 <path d="M30 60 Q30 34 60 34 Q90 34 90 60 Q78 50 60 52 Q42 50 30 60Z" fill="#241d47"/>
 <ellipse cx="60" cy="66" rx="25" ry="27" fill="#0b0918"/>
 <path d="M44 62 l12 -4 l0 8 Z" fill="#39f0a0"/><path d="M76 62 l-12 -4 l0 8 Z" fill="#39f0a0"/>
 <rect x="42" y="74" width="36" height="9" rx="4" fill="#3b2f63"/></svg>"""

def chars_html(which, vname, hname):
    out = ""
    if which in ("both", "victim"):
        out += f'<div class="cname vname">{esc(vname)}</div>' \
               f'<div class="char victim"><img class="av" src="file://{AVATAR}"></div>'
    if which in ("both", "hacker"):
        out += f'<div class="cname hname">{esc(hname)}</div>' \
               f'<div class="char hacker">{HACKER_SVG}</div>'
    return out

def head_html(sc):
    chips = "".join(f'<span class="chip">{esc(c)}</span>' for c in sc.get("chips", []))
    return f'<div class="top"><div class="kick"><span class="sq"></span>{esc(sc.get("series","OAUTH 2.0"))}</div>' \
           f'<div class="chips">{chips}</div>' \
           f'<div class="eyebrow">{esc(sc.get("eyebrow","WEB SECURITY ACADEMY"))}</div>' \
           f'<div class="title">{esc(sc.get("title",""))}</div></div>'

def diagram_svg(sc):
    left = esc(sc.get("left_label", "ブラウザ"))
    right = esc(sc.get("right_label", "プロバイダー"))
    cable_label = esc(sc.get("cable_label", "認可リクエスト"))
    branch = sc.get("branch", False)
    atkbox = esc(sc.get("attacker_label", "attacker.com"))
    blabel = esc(sc.get("branch_label", "redirect_uri を改ざん"))
    atk = ""
    if branch:
        atk = f'''<g class="atkgrp">
 <path id="atk" d="M540 268 C560 360, 610 440, 700 470" fill="none" stroke="#ff6b6b" stroke-width="5" stroke-dasharray="10 10" stroke-linecap="round"></path>
 <rect class="boxr" x="640" y="460" rx="16" width="320" height="110"></rect>
 <text class="label" x="800" y="525" text-anchor="middle" fill="#ffd6d6">{atkbox}</text>
 <circle class="atkpulse" r="11"><animateMotion dur="1.8s" begin="3.2s" repeatCount="indefinite"><mpath href="#atk"/></animateMotion></circle>
 <text class="label" x="470" y="400" fill="#ff9d9d" font-size="26">{blabel}</text></g>'''
    return f'''<svg class="scene" viewBox="0 0 1080 700">
 <rect class="box" x="70" y="250" rx="16" width="230" height="110"></rect>
 <text class="label" x="185" y="315" text-anchor="middle">{left}</text>
 <rect class="box" x="780" y="150" rx="16" width="250" height="110"></rect>
 <text class="label" x="905" y="215" text-anchor="middle">{right}</text>
 <path id="cable" class="draw" d="M300 305 C470 280, 620 250, 780 205" fill="none" stroke="#5bc8ff" stroke-width="5" stroke-linecap="round"></path>
 <rect class="tag" x="390" y="110" rx="14" width="320" height="54"></rect>
 <text class="label" x="550" y="147" text-anchor="middle" fill="#bfe6ff">{cable_label}</text>
 <circle class="pulse" r="11"><animateMotion dur="2.2s" begin="1.5s" repeatCount="indefinite"><mpath href="#cable"/></animateMotion></circle>
 {atk}</svg>'''

def scene_html(sc):
    body = '<div class="stars"></div>' + head_html(sc)
    t = sc.get("type")
    if t == "attack":
        body += diagram_svg(sc) + chars_html(sc.get("chars", "both"),
                                             sc.get("victim_name", "被害者（あなた）"),
                                             sc.get("hacker_name", "ハッカー"))
    elif t == "summary":
        pts = ""
        for p in sc.get("points", []):
            c = " c" if p.get("crit") else ""
            s = f'<small>{esc(p["sub"])}</small>' if p.get("sub") else ""
            pts += f'<div class="pt{c}">{esc(p["main"])}{s}</div>'
        body += f'<div class="points">{pts}</div>'
    # title型は head だけ(中央寄せ風)。必要なら後で装飾。
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>{body}</body></html>'

def tts(text, voice, out_mp3, silent):
    if silent:
        dur = max(4.0, round(len(text) * 0.16, 2))
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                        "-t", f"{dur}", "-q:a", "9", out_mp3], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return dur
    subprocess.run(["edge-tts", "--voice", voice, "--text", text, "--write-media", out_mp3], check=True)
    return probe_dur(out_mp3)

def probe_dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "default=nk=1:nw=1", p], capture_output=True, text=True).stdout.strip())

def srt_time(s):
    ms = int(round(s * 1000)); h = ms // 3600000; ms %= 3600000; m = ms // 60000; ms %= 60000; se = ms // 1000; ms %= 1000
    return f"{h:02d}:{m:02d}:{se:02d},{ms:03d}"

def build_srt(captions, dur, path):
    if not captions:
        captions = [""]
    total = sum(max(4, len(c)) for c in captions)
    t, lines = 0.0, []
    for i, c in enumerate(captions):
        share = max(4, len(c)) / total
        d = dur * share
        end = dur if i == len(captions) - 1 else t + d
        lines.append(f"{i+1}\n{srt_time(t)} --> {srt_time(end)}\n{c}\n")
        t = end
    open(path, "w", encoding="utf-8").write("\n".join(lines))

def record(html, work, idx, dur):
    from playwright.sync_api import sync_playwright
    vdir = os.path.join(work, f"vid{idx}")
    os.makedirs(vdir, exist_ok=True)
    hp = os.path.join(work, f"s{idx}.html"); open(hp, "w", encoding="utf-8").write(html)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb"])
        ctx = b.new_context(viewport={"width": W, "height": Hh},
                            record_video_dir=vdir, record_video_size={"width": W, "height": Hh})
        pg = ctx.new_page(); pg.goto("file://" + hp)
        pg.wait_for_timeout(int(dur * 1000) + 600)
        ctx.close(); b.close()
    return [os.path.join(vdir, f) for f in os.listdir(vdir) if f.endswith(".webm")][0]

def mux(webm, mp3, srt, out):
    style = ("FontName=Noto Sans CJK JP,Fontsize=15,Bold=1,PrimaryColour=&H00FFFFFF,"
             "BorderStyle=3,Outline=8,Shadow=0,BackColour=&H99000000,Alignment=2,MarginV=26")
    srt_esc = srt.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    vf = f"scale={W}:{Hh},fps={FPS},subtitles='{srt_esc}':force_style='{style}',format=yuv420p"
    r = subprocess.run(["ffmpeg", "-y", "-i", webm, "-i", mp3,
                        "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "1:a",
                        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-r", str(FPS),
                        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-shortest", out],
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode:
        raise SystemExit(r.stderr.decode()[-1800:])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--silent", action="store_true"); ap.add_argument("--scenes", type=int, default=0)
    a = ap.parse_args()
    data = json.load(open(a.json, encoding="utf-8"))
    voice = data.get("voice", "ja-JP-NanamiNeural")
    scenes = data["scenes"][:a.scenes] if a.scenes else data["scenes"]
    work = tempfile.mkdtemp(prefix="kedaneon_")
    try:
        clips = []
        for i, sc in enumerate(scenes):
            mp3 = os.path.join(work, f"a{i}.mp3")
            dur = tts(sc["narration"], voice, mp3, a.silent)
            webm = record(scene_html(sc), work, i, dur)
            srt = os.path.join(work, f"s{i}.srt"); build_srt(sc.get("captions", []), dur, srt)
            clip = os.path.join(work, f"c{i}.mp4"); mux(webm, mp3, srt, clip)
            clips.append(clip); print(f"  scene {i+1}/{len(scenes)} {dur:.1f}s")
        listf = os.path.join(work, "list.txt")
        open(listf, "w").write("".join(f"file '{c}'\n" for c in clips))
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
