# Vitrine para Nautilus
# Copyright (c) 2026 Vinícius de Souza Bispo
# Licensed under the MIT License with Attribution Requirement - see LICENSE file
# SPDX-License-Identifier: LicenseRef-MIT-Attribution

"""Cenas das capturas. Carregado pelo nautilus-python só na sessão de teste criada por
tools/screenshots.py (que copia este arquivo para lá); nunca é instalado."""

import os

from gi.repository import Adw, Gio, GLib, Gtk

from vitrine import main, native, util

OUT = os.environ.get("VITRINE_SHOTS_OUT", "")
HOME = os.path.expanduser("~")


def uri(*parts):
    return Gio.File.new_for_path(os.path.join(HOME, *parts)).get_uri()


def scenes(ctl):
    """Gerador: cada `yield ms` espera a interface assentar."""
    ext, cfg = ctl.ext, ctl.cfg
    trip = ("Imagens", "Viagem")
    course = ("Documentos", "02_Estudos", "01_Cursos_LIVRES", "Programação para iniciantes")

    def shot(name):
        ok = util.snapshot_png(ctl.win, os.path.join(OUT, name + ".png"))
        util.log(f"captura {name}: {ok}")

    def select(target):
        native.select_uris(native.find_model(ctl.active_slot()), [target])

    Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
    ctl.win.unmaximize()
    ctl.win.set_default_size(1400, 860)
    ctl.set_preview_visible(False)
    cfg.set("remember_per_folder", False)
    for name, tag in (("Amanhecer na serra.png", "Vermelho"), ("Praia do norte.png", "Azul"),
                      ("Vale verde.png", "Verde"), ("Fim de tarde.png", "Laranja"),
                      ("Lago azul.png", "Azul"), ("Campos de lavanda.png", "Roxo")):
        ext.tags.add([uri(*trip, name)], tag)
    ctl.navigate(uri(*trip))
    yield 1500
    ctl.user_set_mode("list")   # a grade recriada já nasce com o zoom novo
    yield 1500
    ctl.user_set_mode("grid", "extra-large")
    yield 1500
    ctl.user_set_mode("list")
    yield 1500
    ctl.user_set_mode("grid", "extra-large")
    yield 9000   # miniaturas
    select(uri(*trip, "Praia do norte.png"))
    yield 1200
    shot("01-finder-icons-tags")

    ctl.set_preview_visible(True)
    ctl.navigate(uri(*course))
    yield 1500
    ctl.user_set_mode("columns")
    yield 2500
    select(uri(*course, "Cronograma de estudos do semestre.txt"))
    yield 2500
    shot("02-columns-preview")

    ctl.navigate(uri(*trip))
    yield 1500
    ctl.user_set_mode("gallery")
    yield 3000
    item = next((i for i in ctl.gallery.items if i.name == "Amanhecer na serra.png"), None)
    if item is not None:
        ctl.gallery.select(item)
    yield 3500
    shot("03-gallery")

    ctl.set_preview_visible(False)
    ctl.user_set_mode("grid", "large")
    yield 2500
    ctl.open_settings("customize")
    yield 2500
    shot("04-preferences")
    yield 300


def start():
    ext = main._ACTIVE_INSTANCE
    ctl = next(iter(ext.windows.values()), None) if ext is not None else None
    if ctl is None:
        return GLib.SOURCE_CONTINUE
    gen = scenes(ctl)

    def step():
        try:
            GLib.timeout_add(next(gen), step)
        except StopIteration:
            Gtk.Application.get_default().quit()
        except Exception as err:  # noqa: BLE001
            util.log(f"ERRO nas capturas: {err!r}")
            Gtk.Application.get_default().quit()
        return GLib.SOURCE_REMOVE

    GLib.timeout_add(1500, step)
    return GLib.SOURCE_REMOVE


if OUT:
    GLib.timeout_add(300, start)
