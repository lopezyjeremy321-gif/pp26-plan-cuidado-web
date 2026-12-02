"""Capturas del panel multi-sitio y del informe mensual (para la página y el video), y video de 75 s con subtítulos EN/ES.
Uso: python scripts/capturas.py (después de scripts/ciclo.py; necesita ffmpeg)"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CAP = ROOT / "docs" / "capturas"
FONT, FONT_B = "C\\:/Windows/Fonts/segoeui.ttf", "C\\:/Windows/Fonts/segoeuib.ttf"
PLANOS = [  # (imagen o None, EN, ES, segundos)
    (None, "Backups that restore. Updates that roll back.", "Copias que se restauran. Actualizaciones que vuelven atrás.", 8),
    ("sitio", "A real WordPress demo, in production and staging.", "Un WordPress de demostración, en producción y staging.", 12),
    ("informe", "Every month: backup, restore test, updates, checks, report.", "Cada mes: copia, prueba de restauración, actualizaciones, revisiones e informe.", 15),
    ("informe2", "An update that breaks production is rolled back automatically.", "Si una actualización rompe producción, vuelve atrás sola.", 15),
    ("panel", "One dashboard for every client site.", "Un panel para todos los sitios de los clientes.", 15),
    (None, "Website care plan · N9", "Plan de cuidado web · Jeremy López", 10),
]


def capturas():
    CAP.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 420})
        pg.goto((ROOT / "panel" / "index.html").resolve().as_uri())
        pg.screenshot(path=str(CAP / "panel.png"), full_page=True)
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        pg.goto("http://localhost:8081/")
        pg.screenshot(path=str(CAP / "sitio.png"))
        pg = b.new_page(viewport={"width": 900, "height": 1270})
        pg.goto((ROOT / "informes" / "informe-demo-es.html").resolve().as_uri())
        pg.screenshot(path=str(CAP / "informe.png"))
        pg.evaluate("window.scrollTo(0, 420)")
        pg.screenshot(path=str(CAP / "informe2.png"))
        b.close()


def plano(tmp: Path, n: int, img: Path | None, en: str, es: str, dur: float) -> Path:
    (tmp / f"a{n}.txt").write_text(en, encoding="utf-8")
    (tmp / f"b{n}.txt").write_text(es, encoding="utf-8")
    out = tmp / f"p{n}.mp4"
    txt = (f"drawtext=fontfile='{FONT_B}':textfile=a{n}.txt:fontcolor=0x8fe3c3:fontsize=32:x=(w-tw)/2:y=h-104,"
           f"drawtext=fontfile='{FONT}':textfile=b{n}.txt:fontcolor=0xeef6f2:fontsize=27:x=(w-tw)/2:y=h-56")
    fade = f"fade=in:0:12,fade=out:st={dur - 0.5}:d=0.5"
    if img:
        cmd = ["-loop", "1", "-t", f"{dur}", "-i", str(img), "-vf", f"scale=1280:580:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:16:color=0x0f2a22,{txt},{fade}"]
    else:
        cmd = ["-f", "lavfi", "-i", f"color=c=0x0f2a22:s=1280x720:r=25:d={dur}", "-vf",
               f"drawtext=fontfile='{FONT_B}':textfile=a{n}.txt:fontcolor=0x8fe3c3:fontsize=40:x=(w-tw)/2:y=h/2-50,drawtext=fontfile='{FONT}':textfile=b{n}.txt:fontcolor=0xeef6f2:fontsize=30:x=(w-tw)/2:y=h/2+16,{fade}"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *cmd, "-r", "25", "-c:v", "libx264", "-pix_fmt", "yuv420p", out.name], cwd=tmp, check=True)
    return out


def vtt(idx: int) -> str:
    ts = lambda s: f"00:{int(s // 60):02d}:{s % 60:06.3f}"
    t, partes = 0.0, ["WEBVTT", ""]
    for i, pl in enumerate(PLANOS):
        partes += [str(i + 1), f"{ts(t)} --> {ts(t + pl[3] - 0.3)}", pl[idx], ""]
        t += pl[3]
    return "\n".join(partes)


def video():
    tmp = ROOT / "verificacion" / "_video"
    tmp.mkdir(parents=True, exist_ok=True)
    hechos = [plano(tmp, i, CAP / f"{img}.png" if img else None, en, es, d) for i, (img, en, es, d) in enumerate(PLANOS)]
    (tmp / "lista.txt").write_text("".join(f"file '{x.name}'\n" for x in hechos), encoding="utf-8")
    dest = ROOT / "web" / "demo.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "lista.txt", "-c:v", "libx264", "-crf", "27", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(dest)], cwd=tmp, check=True)
    (ROOT / "web" / "demo-en.vtt").write_text(vtt(1), encoding="utf-8")
    (ROOT / "web" / "demo-es.vtt").write_text(vtt(2), encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    print(dest, f"{dest.stat().st_size / 1e6:.1f} MB", sum(pl[3] for pl in PLANOS), "s")


if __name__ == "__main__":
    capturas()
    video()
