# Browser compatibility layer. The original game archives are not modified.
init -999 python:
    import os, shutil

    if renpy.emscripten:
        import emscripten

        _web_base = os.path.abspath(config.basedir)
        # /home/web_user/.renpy is IndexedDB-backed, so it survives refreshes.
        _web_store = "/home/web_user/.renpy/ddlc_folder"
        _web_extras = [
            "game/firstrun",
            "have a nice weekend!",
            "hxppy thxughts.png",
            "CAN YOU HEAR ME.txt",
            "traceback.txt",
            "i" * 48 + ".txt",
        ]

        def _web_saved(name):
            return os.path.join(_web_store, name.replace("/", "__"))

        def _web_setup():
            if not os.path.isdir(_web_store):
                os.makedirs(_web_store)

            # The characters folder becomes a link into persistent storage, so
            # deletions made by the game or the player are remembered.
            live = os.path.join(_web_base, "characters")
            kept = os.path.join(_web_store, "characters")
            if not os.path.isdir(kept):
                shutil.copytree(live, kept)
            if not os.path.islink(live):
                shutil.rmtree(live)
                os.symlink(kept, live)

            for name in _web_extras:
                if os.path.exists(_web_saved(name)):
                    shutil.copyfile(_web_saved(name), os.path.join(_web_base, name))

        _web_setup()

        _web_seen = {}

        def _web_read(path):
            try:
                with open(path, "rb") as f:
                    return f.read()
            except IOError:
                return None

        def _web_mirror():
            changed = False
            for name in _web_extras:
                data = _web_read(os.path.join(_web_base, name))
                if name in _web_seen and _web_seen[name] == data:
                    continue
                _web_seen[name] = data
                saved = _web_saved(name)
                if data is None:
                    if os.path.exists(saved):
                        os.remove(saved)
                        changed = True
                elif _web_read(saved) != data:
                    with open(saved, "wb") as f:
                        f.write(data)
                    changed = True
            if changed:
                emscripten.run_script("window.ddlcSync && window.ddlcSync();")

        _web_ticks = [ 0 ]

        def _web_periodic():
            _web_ticks[0] += 1
            if _web_ticks[0] % 20 == 0:
                _web_mirror()

        config.periodic_callbacks.append(_web_periodic)

        # Newer Ren'Py refuses "../" names; the game uses them to look for files.
        _web_original_file = renpy.exports.file

        def _web_file(fn):
            if fn.startswith("../"):
                return open(os.path.join(config.gamedir, fn), "rb")
            if fn.startswith(config.basedir + "/"):
                return open(fn, "rb")
            return _web_original_file(fn)

        renpy.exports.file = _web_file

        _web_original_quit = renpy.exports.quit

        def _web_quit(relaunch=False, status=0, save=False):
            if save and config.autosave_on_quit:
                renpy.loadsave.force_autosave()
            _web_mirror()
            renpy.save_persistent()
            emscripten.run_script("window.ddlcClosed && window.ddlcClosed();")
            _web_original_quit(relaunch=False, status=status)

        renpy.exports.quit = _web_quit

# The newer engine's capture call takes one argument; the screen-tear and
# invert effects still use the old two-argument form.
init 10 python:
    def screenshot_srf():
        srf = renpy.display.draw.screenshot(renpy.display.interface.surftree)
        size = (config.screen_width, config.screen_height)
        if srf.get_size() != size:
            srf = renpy.display.scale.smoothscale(srf, size)
        return srf

# Audio: the browser's audio layer reads plain files from the virtual file system,
# but the game keeps its sound in audio.rpa. Extract each file on first use.
init 12 python:
    if renpy.emscripten:
        import hashlib, sys

        _audio_dir = "/tmp/ddlc_audio"
        if not os.path.isdir(_audio_dir):
            os.makedirs(_audio_dir)

        _audio_hooked = [ False ]

        def _audio_path(file, name):
            if isinstance(file, basestring):
                return file
            data = None
            try:
                try:
                    file.seek(0)
                except Exception:
                    pass
                data = file.read()
            except Exception:
                return file
            ext = os.path.splitext(unicode(name))[1] if isinstance(name, basestring) else ""
            key = hashlib.md5(data).hexdigest() + (ext or ".ogg")
            path = os.path.join(_audio_dir, key)
            if not os.path.exists(path):
                with open(path, "wb") as f:
                    f.write(data)
            return path

        def _audio_hook():
            if _audio_hooked[0] or "renpy.audio.webaudio" not in sys.modules:
                return
            rs = renpy.audio.renpysound
            if not getattr(rs, "is_webaudio", False):
                return
            _audio_hooked[0] = True
            _orig_play = rs.play
            _orig_queue = rs.queue

            def play(channel, file, name, *args, **kwargs):
                return _orig_play(channel, _audio_path(file, name), name, *args, **kwargs)

            def queue(channel, file, name, *args, **kwargs):
                return _orig_queue(channel, _audio_path(file, name), name, *args, **kwargs)

            rs.play = play
            rs.queue = queue

        config.periodic_callbacks.append(_audio_hook)

# Port credit shown once at startup, before the game's own opening.
transform port_credit_fade:
    alpha 0.0
    linear 0.8 alpha 1.0
    pause 1.6
    linear 0.8 alpha 0.0

screen port_credit():
    zorder 200
    add Solid("#000")
    text "Port by emr09":
        xalign 0.5
        yalign 0.5
        size 40
        color "#ffffff"
        at port_credit_fade

init 13 python:
    _port_credit_done = [ False ]
    _port_prev_label_cb = config.label_callback

    def _port_label_cb(name, abnormal):
        if _port_prev_label_cb is not None:
            _port_prev_label_cb(name, abnormal)
        if name == "splashscreen" and not _port_credit_done[0]:
            _port_credit_done[0] = True
            renpy.show_screen("port_credit")
            renpy.pause(3.4)
            renpy.hide_screen("port_credit")

    config.label_callback = _port_label_cb
