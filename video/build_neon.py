# -*- coding: utf-8 -*-
"""台本(JSON) から、ネオン縦型(1080x1920)のシナリオ解説動画を作る。

- 各シーンの「動くHTML」を Playwright で録画 → edge-tts 音声 → 字幕(SRT)焼き込み → 連結。
- シーンは diagram(フロー図) / log(Burp風の生ログ＋値の変更) / chars(任意) を自由に組める。
- 主人公(被害者)はユーザー画像、ハッカーはオリジナルSVG。必要なシーンだけ登場。
- 画面全体ズームはかけない(動きは図のアニメと光の流れ)。

使い方:
  python3 build_neon.py --json narration/<date>_portswigger_neon.json --out out/ps.mp4
  python3 build_neon.py ... --silent   # 無音(組み立て確認用)
依存: ffmpeg(libass), edge-tts, playwright+chromium, fonts-noto-cjk
"""
import argparse, json, os, subprocess, tempfile, shutil, html as H

HERE = os.path.dirname(os.path.abspath(__file__))
AVATAR = os.path.join(HERE, "assets", "avatar.jpg")
W, Hh, FPS = 1080, 1920, 30

BASE_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden}
body{background:radial-gradient(120% 70% at 50% 14%,#141033 0%,#0a0a1a 46%,#05060d 100%);
  font-family:"Noto Sans CJK JP","Noto Sans JP",sans-serif;color:#e9e9ff;
  display:flex;flex-direction:column;padding:70px 60px 300px}
.stars{position:absolute;inset:0;background-image:
  radial-gradient(1.5px 1.5px at 20% 12%,#8f8fff88,transparent),
  radial-gradient(1.5px 1.5px at 70% 20%,#9f7fff66,transparent),
  radial-gradient(1.5px 1.5px at 40% 30%,#ffffff55,transparent),
  radial-gradient(2px 2px at 85% 38%,#7fe0ff55,transparent),
  radial-gradient(1.5px 1.5px at 15% 52%,#ffffff44,transparent);z-index:-1}
.kick{font-size:28px;letter-spacing:.32em;color:#b58bff;font-weight:700}
.kick .sq{display:inline-block;width:20px;height:20px;background:#7a4bff;border-radius:5px;margin-right:14px;vertical-align:-2px;box-shadow:0 0 16px #7a4bff}
.chips{margin-top:18px;display:flex;gap:14px;flex-wrap:wrap}
.chip{font-size:24px;color:#c7bfff;border:1px solid #4b3f7a;border-radius:9px;padding:5px 16px;background:#1a1636aa}
.eyebrow{margin-top:26px;text-align:center;font-size:28px;letter-spacing:.28em;color:#9a7bff;font-weight:700}
.title{text-align:center;font-size:72px;font-weight:900;margin-top:8px;text-shadow:0 0 24px #8a5bff,0 0 56px #5a3bff99;line-height:1.14}
.main{flex:1;display:flex;flex-direction:column;justify-content:center;gap:34px;min-height:0}
/* 図 */
svg.scene{width:100%;height:auto;max-height:560px}
.box{fill:#15132e;stroke:#6f5bff;stroke-width:2.5;filter:drop-shadow(0 0 12px #6f5bff66)}
.boxr{fill:#241320;stroke:#ff6b6b;stroke-width:2.5;filter:drop-shadow(0 0 14px #ff6b6b88)}
.dlabel{font-size:30px;fill:#dfe6ff;font-weight:700}
.tag{fill:#1b1740;stroke:#7a66ff;stroke-width:2}
.pulse{fill:#7fe0ff;filter:drop-shadow(0 0 14px #7fe0ff)}
.atkpulse{fill:#ff6b6b;filter:drop-shadow(0 0 16px #ff6b6b)}
.draw{stroke-dasharray:1400;stroke-dashoffset:1400;animation:draw 1.4s ease-out .2s forwards}
@keyframes draw{to{stroke-dashoffset:0}}
.atkgrp{opacity:0;animation:fadein .7s linear 2.2s forwards}
@keyframes fadein{to{opacity:1}}
/* Burp風ログ */
.logpanel{border:2px solid #6f5bff;border-radius:16px;overflow:hidden;background:#0c0a1c;box-shadow:0 0 26px #6f5bff33;font-family:"Noto Sans Mono CJK JP","DejaVu Sans Mono",monospace}
.loghead{background:#1a1636;padding:16px 24px;font-size:28px;color:#c7bfff;font-weight:700;display:flex;align-items:center;gap:14px}
.loghead .d{width:14px;height:14px;border-radius:50%;background:#ff5f56;box-shadow:22px 0 0 #ffbd2e,44px 0 0 #27c93f;margin-right:44px}
.logbody{padding:22px 28px;font-size:32px;line-height:1.7;color:#cfe0ff;word-break:break-all;overflow-wrap:anywhere}
.logbody .hl{background:#2a2012;border-left:6px solid #f0b24a;margin:6px -10px;padding:4px 10px;border-radius:6px}
.editbox{border-top:1px dashed #4b3f7a;padding:22px 28px;font-size:32px;line-height:1.6;word-break:break-all;overflow-wrap:anywhere;font-family:"Noto Sans Mono CJK JP","DejaVu Sans Mono",monospace}
.editbox .b{color:#ff8a8a;text-decoration:line-through}
.editbox .a{color:#8df0b0;margin-top:8px}
.editbox .inj{color:#39f0a0;font-weight:800;text-shadow:0 0 12px #39f0a0}
.editbox .etag{color:#b58bff;font-size:26px;font-weight:800;margin:14px 0 4px}
.editbox .etag:first-child{margin-top:0}
.cap-note{font-size:34px;line-height:1.5;color:#dfe6ff;background:#1a1636aa;border-left:6px solid #8fb0ff;border-radius:12px;padding:22px 28px;word-break:break-word}
.cap-note b{color:#8fb0ff}
.cap-note .tlist{display:flex;flex-direction:column;gap:16px;margin-top:16px;font-size:31px;line-height:1.4}
.cap-note .tlist .n{color:#b58bff;font-weight:800;margin-right:8px}
.cap-note code{font-family:"Noto Sans Mono CJK JP","DejaVu Sans Mono",monospace;background:#0c0a1c;border:1px solid #4b3f7a;border-radius:6px;padding:2px 10px;color:#8df0b0;font-size:.92em;word-break:break-all}
.cap-note .chk{margin-top:8px;color:#ffd9a0;font-size:31px}
.cap-note .chk b{color:#ffcf87}
.cap-note .cmp{display:flex;gap:18px}
.cap-note .col{flex:1;border-radius:14px;padding:18px 20px;font-size:28px;line-height:1.45;background:#0d0a1a}
.cap-note .col.ok{border:2px solid #39f0a0}
.cap-note .col.ng{border:2px solid #ff6b6b}
.cap-note .col .h{font-weight:900;font-size:30px;margin-bottom:12px}
.cap-note .col.ok .h{color:#8df0b0}
.cap-note .col.ng .h{color:#ff8a8a}
.cap-note .col .it{margin-top:10px;color:#dfe6ff}
.cap-note .col.ok .it::before{content:"○ ";color:#39f0a0}
.cap-note .col.ng .it::before{content:"× ";color:#ff6b6b}
/* キャラ(任意) */
.charsrow{display:flex;justify-content:space-between;align-items:flex-end;gap:20px}
.charsrow.one{justify-content:center}
.cwrap{width:230px;text-align:center}
.cname{font-size:30px;font-weight:900;margin-bottom:12px}
.vname{color:#7fe0ff}.hname{color:#ff8a8a}
.av{width:210px;height:210px;border-radius:50%;object-fit:cover;object-position:50% 34%;
  box-shadow:0 0 0 5px #7fe0ff,0 0 30px #7fe0ffaa;animation:bob 2.4s ease-in-out infinite}
.hk{animation:bob 2.7s ease-in-out infinite}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-12px)}}
"""

def esc(s): return H.escape(str(s))

HACKER_SVG = """<svg viewBox="0 0 120 120" width="210" height="210" class="hk">
 <circle cx="60" cy="60" r="58" fill="#160f2b"/>
 <path d="M22 100 Q22 38 60 34 Q98 38 98 100 Z" fill="#2a2350" stroke="#6f5bff" stroke-width="2.5"/>
 <path d="M30 60 Q30 34 60 34 Q90 34 90 60 Q78 50 60 52 Q42 50 30 60Z" fill="#241d47"/>
 <ellipse cx="60" cy="66" rx="25" ry="27" fill="#0b0918"/>
 <path d="M44 62 l12 -4 l0 8 Z" fill="#39f0a0"/><path d="M76 62 l-12 -4 l0 8 Z" fill="#39f0a0"/>
 <rect x="42" y="74" width="36" height="9" rx="4" fill="#3b2f63"/></svg>"""

def head_html(sc):
    chips = "".join(f'<span class="chip">{esc(c)}</span>' for c in sc.get("chips", []))
    eb = f'<div class="eyebrow">{esc(sc["eyebrow"])}</div>' if sc.get("eyebrow") else ""
    return (f'<div class="kick"><span class="sq"></span>{esc(sc.get("series","OAUTH 2.0"))}</div>'
            f'<div class="chips">{chips}</div>{eb}'
            f'<div class="title">{esc(sc.get("title",""))}</div>')

def diagram_svg(sc):
    d = sc["diagram"]
    left = esc(d.get("left_label", "ブラウザ")); right = esc(d.get("right_label", "プロバイダー"))
    cable = esc(d.get("cable_label", "認可リクエスト")); branch = d.get("branch", False)
    atkbox = esc(d.get("attacker_label", "attacker.test")); blabel = esc(d.get("branch_label", "redirect_uri を改ざん"))
    atk = ""
    if branch:
        atk = (f'<g class="atkgrp">'
               f'<path id="atk" d="M540 248 C560 330, 610 400, 700 430" fill="none" stroke="#ff6b6b" stroke-width="5" stroke-dasharray="10 10" stroke-linecap="round"></path>'
               f'<rect class="boxr" x="640" y="420" rx="16" width="330" height="104"></rect>'
               f'<text class="dlabel" x="805" y="480" text-anchor="middle" fill="#ffd6d6">{atkbox}</text>'
               f'<circle class="atkpulse" r="11"><animateMotion dur="1.8s" begin="3s" repeatCount="indefinite"><mpath href="#atk"/></animateMotion></circle>'
               f'<text class="dlabel" x="470" y="372" fill="#ff9d9d" font-size="26">{blabel}</text></g>')
    return (f'<svg class="scene" viewBox="0 0 1080 560" preserveAspectRatio="xMidYMid meet">'
            f'<rect class="box" x="60" y="230" rx="16" width="236" height="104"></rect>'
            f'<text class="dlabel" x="178" y="290" text-anchor="middle">{left}</text>'
            f'<rect class="box" x="784" y="140" rx="16" width="250" height="104"></rect>'
            f'<text class="dlabel" x="909" y="200" text-anchor="middle">{right}</text>'
            f'<path id="cable" class="draw" d="M296 282 C470 258, 620 230, 784 192" fill="none" stroke="#5bc8ff" stroke-width="5" stroke-linecap="round"></path>'
            f'<rect class="tag" x="388" y="96" rx="14" width="320" height="52"></rect>'
            f'<text class="dlabel" x="548" y="132" text-anchor="middle" fill="#bfe6ff">{cable}</text>'
            f'<circle class="pulse" r="11"><animateMotion dur="2.2s" begin="1.4s" repeatCount="indefinite"><mpath href="#cable"/></animateMotion></circle>'
            f'{atk}</svg>')

def delivery_svg(sc):
    return ('<svg class="scene" viewBox="0 0 1080 560" preserveAspectRatio="xMidYMid meet">'
            '<rect class="boxr" x="56" y="110" rx="16" width="220" height="100"></rect>'
            '<text class="dlabel" x="166" y="168" text-anchor="middle" fill="#ffd6d6">ハッカー</text>'
            '<rect class="box" x="804" y="110" rx="16" width="220" height="100"></rect>'
            '<text class="dlabel" x="914" y="168" text-anchor="middle">被害者</text>'
            '<rect class="boxr" x="388" y="430" rx="16" width="304" height="100"></rect>'
            '<text class="dlabel" x="540" y="488" text-anchor="middle" fill="#ffd6d6">attacker.test</text>'
            '<path id="L" class="draw" d="M276 150 C470 96 620 96 804 150" fill="none" stroke="#8fb0ff" stroke-width="4" stroke-dasharray="2 10" stroke-linecap="round"></path>'
            '<path id="T" d="M900 210 C840 330 700 420 640 440" fill="none" stroke="#ff6b6b" stroke-width="4" stroke-dasharray="2 10" stroke-linecap="round" opacity="0.5"></path>'
            '<text class="dlabel" x="540" y="84" text-anchor="middle" fill="#bfe6ff" font-size="26">① 細工リンクを送る</text>'
            '<text class="dlabel" x="804" y="332" fill="#ff9d9d" font-size="26">② トークンが届く</text>'
            '<g><rect x="-30" y="-20" width="60" height="40" rx="5" fill="#15132e" stroke="#8fb0ff" stroke-width="2.5"/>'
            '<path d="M-30 -16 L0 6 L30 -16" fill="none" stroke="#8fb0ff" stroke-width="2.5"/>'
            '<animateMotion dur="2.6s" begin="0.3s" repeatCount="indefinite"><mpath href="#L"/></animateMotion></g>'
            '<g><rect x="-62" y="-22" width="124" height="44" rx="22" fill="#241320" stroke="#ff6b6b" stroke-width="2.5"/>'
            '<text x="0" y="9" text-anchor="middle" fill="#ff9d9d" font-size="24" font-family="monospace">#token</text>'
            '<animateMotion dur="2.3s" begin="1.8s" repeatCount="indefinite"><mpath href="#T"/></animateMotion></g>'
            '</svg>')

def log_html(sc):
    lg = sc["log"]
    rows = ""
    for r in lg.get("rows", []):
        if isinstance(r, dict):
            rows += f'<div class="{"hl" if r.get("hl") else ""}">{esc(r["t"])}</div>'
        else:
            rows += f'<div>{esc(r)}</div>'
    edits = lg.get("edits") or ([lg["edit"]] if lg.get("edit") else [])
    edit = ""
    if edits:
        blocks = ""
        for e in edits:
            inj = f'<span class="inj">{esc(e["inject"])}</span>' if e.get("inject") else ""
            tag = f'<div class="etag">{esc(e["tag"])}</div>' if e.get("tag") else ""
            bef = f'<div class="b">− {esc(e["before"])}</div>' if e.get("before") else ""
            blocks += f'{tag}{bef}<div class="a">＋ {esc(e["after"])}{inj}</div>'
        edit = f'<div class="editbox">{blocks}</div>'
    return (f'<div class="logpanel"><div class="loghead"><span class="d"></span>{esc(lg.get("head","Burp Repeater"))}</div>'
            f'<div class="logbody">{rows}</div>{edit}</div>')

def chars_html(sc):
    which = sc.get("chars")
    if not which:
        return ""
    v = (f'<div class="cwrap"><div class="cname vname">{esc(sc.get("victim_name","被害者（あなた）"))}</div>'
         f'<img class="av" src="file://{AVATAR}"></div>')
    h = (f'<div class="cwrap"><div class="cname hname">{esc(sc.get("hacker_name","ハッカー"))}</div>{HACKER_SVG}</div>')
    if which == "victim": return f'<div class="charsrow one">{v}</div>'
    if which == "hacker": return f'<div class="charsrow one">{h}</div>'
    return f'<div class="charsrow">{v}{h}</div>'

def note_html(sc):
    return f'<div class="cap-note">{sc["note"]}</div>' if sc.get("note") else ""

def scene_html(sc):
    main = ""
    if sc.get("diagram"): main += diagram_svg(sc)
    if sc.get("delivery"): main += delivery_svg(sc)
    if sc.get("log"): main += log_html(sc)
    if sc.get("note"): main += note_html(sc)
    main += chars_html(sc)
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}</style></head>'
            f'<body><div class="stars"></div>{head_html(sc)}<div class="main">{main}</div></body></html>')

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
    if not captions: captions = [""]
    total = sum(max(4, len(c)) for c in captions); t, lines = 0.0, []
    for i, c in enumerate(captions):
        d = dur * (max(4, len(c)) / total)
        end = dur if i == len(captions) - 1 else t + d
        lines.append(f"{i+1}\n{srt_time(t)} --> {srt_time(end)}\n{c}\n"); t = end
    open(path, "w", encoding="utf-8").write("\n".join(lines))

def record(html, work, idx, dur):
    from playwright.sync_api import sync_playwright
    vdir = os.path.join(work, f"vid{idx}"); os.makedirs(vdir, exist_ok=True)
    hp = os.path.join(work, f"s{idx}.html"); open(hp, "w", encoding="utf-8").write(html)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb"])
        ctx = b.new_context(viewport={"width": W, "height": Hh}, record_video_dir=vdir,
                            record_video_size={"width": W, "height": Hh})
        pg = ctx.new_page(); pg.goto("file://" + hp); pg.wait_for_timeout(int(dur * 1000) + 600)
        ctx.close(); b.close()
    return [os.path.join(vdir, f) for f in os.listdir(vdir) if f.endswith(".webm")][0]

def mux(webm, mp3, srt, out):
    style = ("FontName=Noto Sans CJK JP,Fontsize=15,Bold=1,PrimaryColour=&H00FFFFFF,"
             "BorderStyle=3,Outline=8,Shadow=0,BackColour=&H99000000,Alignment=2,MarginV=26")
    srt_esc = srt.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    vf = f"scale={W}:{Hh},fps={FPS},subtitles='{srt_esc}':force_style='{style}',format=yuv420p"
    r = subprocess.run(["ffmpeg", "-y", "-i", webm, "-i", mp3, "-filter_complex", f"[0:v]{vf}[v]",
                        "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
                        "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-shortest", out],
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode: raise SystemExit(r.stderr.decode()[-1800:])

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
            mp3 = os.path.join(work, f"a{i}.mp3"); dur = tts(sc["narration"], voice, mp3, a.silent)
            webm = record(scene_html(sc), work, i, dur)
            srt = os.path.join(work, f"s{i}.srt"); build_srt(sc.get("captions", []), dur, srt)
            clip = os.path.join(work, f"c{i}.mp4"); mux(webm, mp3, srt, clip)
            clips.append(clip); print(f"  scene {i+1}/{len(scenes)} {dur:.1f}s")
        listf = os.path.join(work, "list.txt"); open(listf, "w").write("".join(f"file '{c}'\n" for c in clips))
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        tmp = a.out + ".tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listf, "-c", "copy",
                        "-movflags", "+faststart", tmp], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        os.replace(tmp, a.out); print("OK:", a.out, f"({probe_dur(a.out):.1f}s)")
    finally:
        shutil.rmtree(work, ignore_errors=True)

if __name__ == "__main__":
    main()
