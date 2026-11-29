# Vitrine para Nautilus
# Copyright (c) 2026 Vinícius de Souza Bispo
# Licensed under the MIT License with Attribution Requirement - see LICENSE file
# SPDX-License-Identifier: LicenseRef-MIT-Attribution

"""Refaz a ficha de publicação: capturas (store/screenshots) e ícones (store/icon-*.png).

    python3 tools/screenshots.py

O Nautilus roda num compositor sem tela (mutter --headless) e numa sessão D-Bus própria,
com pasta pessoal, preferências e cache temporários e arquivos de exemplo: nada seu
aparece nas capturas, e o seu Nautilus aberto não é tocado.
"""

import colorsys
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time

import cairo

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "store", "screenshots")
SCENES = ("01-finder-icons-tags", "02-columns-preview", "03-gallery", "04-preferences")
DAY = 86400


def landscape(path: str, w: int, h: int, seed: int, hue: float) -> None:
    """Paisagem abstrata (céu em degradê, sol e montanhas), desenhada aqui mesmo."""
    rnd = random.Random(seed)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    c = cairo.Context(surf)
    sky = cairo.LinearGradient(0, 0, 0, h)
    sky.add_color_stop_rgb(0, *colorsys.hsv_to_rgb(hue, 0.65, 0.55))
    sky.add_color_stop_rgb(1, *colorsys.hsv_to_rgb((hue + 0.12) % 1, 0.45, 1.0))
    c.set_source(sky)
    c.paint()
    c.set_source_rgba(1, 0.95, 0.8, 0.9)
    c.arc(w * rnd.uniform(0.25, 0.75), h * rnd.uniform(0.25, 0.45), min(w, h) * 0.09, 0, 2 * math.pi)
    c.fill()
    for i in range(4):
        base, p1, p2 = h * (0.5 + 0.12 * i), rnd.uniform(0, 6), rnd.uniform(0, 6)
        c.set_source_rgb(*colorsys.hsv_to_rgb((hue + 0.03 * i) % 1, 0.6, 0.6 - 0.12 * i))
        c.move_to(0, h)
        for x in range(0, w + 8, 8):
            t = x / w
            c.line_to(x, base + h * 0.06 * math.sin(5 * t + p1) + h * 0.03 * math.sin(13 * t + p2))
        c.line_to(w, h)
        c.close_path()
        c.fill()
    surf.write_to_png(path)


def seed_home(home: str) -> None:
    def add(path, days, make):
        full = os.path.join(home, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        make(full)
        when = time.time() - days * DAY
        os.utime(full, (when, when))

    def text(content):
        return lambda p: open(p, "w", encoding="utf-8").write(content)

    sizes = ((1600, 1066), (1066, 1600), (1920, 1080), (1400, 1400))
    for i, (name, days, hue) in enumerate((
            ("Amanhecer na serra.png", 0, 0.0), ("Praia do norte.png", 0, 0.5),
            ("Vale verde.png", 0, 0.28), ("Fim de tarde.png", 1, 0.88), ("Dunas.png", 1, 0.03),
            ("Lago azul.png", 4, 0.57), ("Trilha da montanha.png", 5, 0.4),
            ("Noite clara.png", 18, 0.64), ("Campos de lavanda.png", 20, 0.74),
            ("Horizonte.png", 25, 0.46))):
        w, h = sizes[i % 4]
        add(f"Imagens/Viagem/{name}", days, lambda p, w=w, h=h, i=i, u=hue: landscape(p, w, h, i + 3, u))
    base = "Documentos/02_Estudos/01_Cursos_LIVRES/Programação para iniciantes"
    for name, days in (("Aula 01 - Introdução.txt", 6), ("Aula 02 - Variáveis e tipos.txt", 5),
                       ("Aula 03 - Funções.txt", 3), ("Cronograma de estudos do semestre.txt", 1)):
        add(f"{base}/{name}", days, text(
            f"{name[:-4]}\n\nObjetivos\n  - Entender os conceitos principais\n"
            "  - Praticar com exercícios curtos\n  - Revisar ao final da semana\n\n"
            "def saudacao(nome):\n    return f\"Olá, {nome}!\"\n\nprint(saudacao(\"mundo\"))\n"))
    for d in ("Documentos/01_Pessoal", "Documentos/03_Trabalho", "Documentos/02_Estudos/02_Concursos",
              "Documentos/02_Estudos/03_Faculdade", "Documentos/02_Estudos/01_Cursos_LIVRES/Design gráfico",
              "Documentos/02_Estudos/01_Cursos_LIVRES/Inglês", "Área de trabalho", "Downloads",
              "Músicas", "Vídeos", "Modelos", "Público"):
        os.makedirs(os.path.join(home, d), exist_ok=True)


def capture() -> int:
    work = tempfile.mkdtemp(prefix="vitrine-")
    home = os.path.join(work, "home")
    shots = os.path.join(work, "shots")
    dirs = {k: os.path.join(work, k) for k in ("config", "data", "cache", "state", "run")}
    for d in (home, shots, *dirs.values()):
        os.makedirs(d)
    os.chmod(dirs["run"], 0o700)
    seed_home(home)
    ext = os.path.join(dirs["data"], "nautilus-python", "extensions")
    os.makedirs(ext)
    pkg = os.path.join(ext, "vitrine")
    shutil.copytree(os.path.join(ROOT, "vitrine"), pkg, ignore=shutil.ignore_patterns("__pycache__"))
    subprocess.run(["glib-compile-schemas", "--strict", os.path.join(pkg, "schemas")], check=True)
    shutil.copy(os.path.join(ROOT, "nautilus-vitrine.py"), ext)
    shutil.copy(os.path.join(ROOT, "tools", "shots_driver.py"), os.path.join(ext, "zz-vitrine-shots.py"))
    with open(os.path.join(dirs["config"], "user-dirs.dirs"), "w", encoding="utf-8") as fh:
        for key, name in (("DESKTOP", "Área de trabalho"), ("DOCUMENTS", "Documentos"),
                          ("DOWNLOAD", "Downloads"), ("PICTURES", "Imagens"), ("MUSIC", "Músicas"),
                          ("VIDEOS", "Vídeos"), ("TEMPLATES", "Modelos"), ("PUBLICSHARE", "Público")):
            fh.write(f'XDG_{key}_DIR="$HOME/{name}"\n')
    os.makedirs(os.path.join(dirs["config"], "gtk-3.0"))
    with open(os.path.join(dirs["config"], "gtk-3.0", "bookmarks"), "w", encoding="utf-8") as fh:
        from urllib.parse import quote
        for name in ("Documentos", "Downloads", "Imagens", "Músicas", "Vídeos"):
            fh.write(f"file://{quote(os.path.join(home, name))}\n")
    env = {k: v for k, v in os.environ.items()
           if k not in ("DISPLAY", "WAYLAND_DISPLAY", "DBUS_SESSION_BUS_ADDRESS")
           and not k.startswith("VITRINE_")}
    env.update(HOME=home, XDG_CONFIG_HOME=dirs["config"], XDG_DATA_HOME=dirs["data"],
               XDG_CACHE_HOME=dirs["cache"], XDG_STATE_HOME=dirs["state"],
               XDG_RUNTIME_DIR=dirs["run"], LANG="pt_BR.UTF-8", LANGUAGE="pt_BR",
               GVFS_DISABLE_FUSE="1", GTK_A11Y="none", XDG_CURRENT_DESKTOP="GNOME",
               VITRINE_SHOTS_OUT=shots)
    log_path = os.path.join(work, "session.log")
    try:
        with open(log_path, "w", encoding="utf-8") as log:
            subprocess.run(["dbus-run-session", "--", "timeout", "150", "mutter", "--headless", "--wayland",
                            "--no-x11", "--virtual-monitor", "1600x1000", "--",
                            "nautilus", "--new-window", home],
                           env=env, cwd=home, stdout=log, stderr=log, stdin=subprocess.DEVNULL)
        missing = [s for s in SCENES if not os.path.exists(os.path.join(shots, s + ".png"))]
        if missing:
            print("faltaram:", missing)
            for path in (log_path, os.path.join(dirs["cache"], "nautilus-vitrine", "vitrine.log")):
                if os.path.exists(path):
                    print("---", os.path.basename(path))
                    print("".join(open(path, encoding="utf-8", errors="replace").readlines()[-30:]))
            return 1
        os.makedirs(OUT, exist_ok=True)
        for s in SCENES:
            shutil.copy(os.path.join(shots, s + ".png"), OUT)
        print("capturas:", ", ".join(SCENES))
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


def icons() -> None:
    import gi
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import GdkPixbuf
    svg = os.path.join(ROOT, "vitrine", "assets", "nautilus-vitrine-logo.svg")
    shutil.copy(svg, os.path.join(ROOT, "store", "icon.svg"))
    for size in (256, 512):
        pix = GdkPixbuf.Pixbuf.new_from_file_at_size(svg, size, size)
        pix.savev(os.path.join(ROOT, "store", f"icon-{size}.png"), "png", [], [])
    print("ícones: 256 e 512 px")


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "store"), exist_ok=True)
    icons()
    sys.exit(capture())
