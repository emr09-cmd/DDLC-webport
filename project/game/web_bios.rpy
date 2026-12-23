# Game BIOS: a 5 second "press Enter" prompt at boot that opens a setup screen.
# Part of the web port layer; the original game scripts are not modified.

default persistent.bios_fps = False
default persistent.bios_hidden_pause = False
default persistent.bios_delay = 5
default persistent.bios_credit = True

init 14 python:
    try:
        import emscripten as _em
    except ImportError:
        class _Stub(object):
            @staticmethod
            def run_script(code):
                pass
            @staticmethod
            def run_script_string(code):
                return None
        _em = _Stub

    def _js(code):
        try:
            rv = _em.run_script_string(code)
        except Exception:
            rv = None
        return rv if rv is not None else u"n/a"

    def _esc(s):
        return unicode(s).replace(u"{", u"{{")

    def bios_apply():
        _em.run_script("window.ddlcFps && window.ddlcFps(%s);" % ("true" if persistent.bios_fps else "false"))
        _em.run_script("window.ddlcHiddenPause && window.ddlcHiddenPause(%s);" % ("true" if persistent.bios_hidden_pause else "false"))

    def _pick(vals, cur, d):
        best = 0
        for i, v in enumerate(vals):
            if abs(v - cur) < abs(vals[best] - cur):
                best = i
        return vals[(best + d) % len(vals)]

    def _onoff(v):
        return u"[ On ]" if v else u"[ Off ]"

    _CPS = [ 0, 15, 30, 45, 60, 90 ]
    _AFM = [ 0, 5, 10, 15, 20, 30 ]
    _DELAYS = [ 5, 3, 1 ]
    bios_message = [ u"" ]

    def _bios_getvol(name):
        try:
            raw = renpy.game.preferences.get_volume(name)
        except Exception:
            return None, None, u"err"
        v = raw
        while isinstance(v, (tuple, list)) and len(v):
            v = v[0]
        try:
            return float(v), raw, u""
        except Exception:
            return None, raw, type(raw).__name__

    def _bios_vol(name):
        def get():
            v, raw, why = _bios_getvol(name)
            return u"%d%%" % int(v * 100 + 0.5) if v is not None else u"n/a (%s %s)" % (why, repr(raw))
        def chg(d):
            v, raw, why = _bios_getvol(name)
            if v is None:
                return
            nv = max(0, min(10, int(v * 10 + 0.5) + d)) / 10.0
            if isinstance(raw, tuple):
                nv = (nv,) + tuple(raw[1:])
            renpy.game.preferences.set_volume(name, nv)
        return get, chg

    def _flag(obj, attr):
        def get():
            return _onoff(getattr(obj, attr))
        def chg(d):
            setattr(obj, attr, not getattr(obj, attr))
        return get, chg

    def _fps_chg(d):
        persistent.bios_fps = not persistent.bios_fps
        bios_apply()

    def _hid_chg(d):
        persistent.bios_hidden_pause = not persistent.bios_hidden_pause
        bios_apply()

    def _fs_get():
        return _onoff(preferences.fullscreen)

    def _fs_chg(d):
        Preference("display", "window" if preferences.fullscreen else "fullscreen")()

    def _cps_get():
        return u"Instant" if preferences.text_cps == 0 else u"%d cps" % preferences.text_cps

    def _cps_chg(d):
        preferences.text_cps = _pick(_CPS, preferences.text_cps, d)

    def _afm_get():
        return u"Off" if preferences.afm_time == 0 else u"%d" % preferences.afm_time

    def _afm_chg(d):
        preferences.afm_time = _pick(_AFM, preferences.afm_time, d)

    def _tr_get():
        return [ u"None", u"Some", u"All" ][int(preferences.transitions)]

    def _tr_chg(d):
        preferences.transitions = (int(preferences.transitions) + d) % 3

    def _delay_get():
        return u"%d sec" % persistent.bios_delay

    def _delay_chg(d):
        persistent.bios_delay = _pick(_DELAYS, persistent.bios_delay, d)

    def _credit_get():
        return _onoff(persistent.bios_credit)

    def _credit_chg(d):
        persistent.bios_credit = not persistent.bios_credit

    def _persist_chg(d):
        _em.run_script("navigator.storage && navigator.storage.persist && navigator.storage.persist();")
        bios_message[0] = u"Asked the browser to keep saves from being cleared automatically."

    def _folder_chg(d):
        _em.run_script("document.getElementById('ddlcBtn') && document.getElementById('ddlcBtn').click();")

    def _defaults_chg(d):
        persistent.bios_fps = False
        persistent.bios_hidden_pause = False
        persistent.bios_delay = 5
        persistent.bios_credit = True
        preferences.text_cps = 0
        preferences.afm_time = 15
        preferences.skip_unseen = False
        preferences.transitions = 2
        preferences.set_volume("music", 0.75)
        preferences.set_volume("sfx", 0.75)
        bios_apply()
        bios_message[0] = u"Defaults restored."

    def _exit_chg(d):
        return True

    _mget, _mchg = _bios_vol("music")
    _sget, _schg = _bios_vol("sfx")
    _kget, _kchg = _flag(preferences, "skip_unseen")

    BIOS_ROWS = [
        (u"Browser FPS counter", lambda: _onoff(persistent.bios_fps), _fps_chg),
        (u"Pause audio when tab is hidden", lambda: _onoff(persistent.bios_hidden_pause), _hid_chg),
        (u"Fullscreen", _fs_get, _fs_chg),
        (u"Text speed", _cps_get, _cps_chg),
        (u"Auto-forward delay", _afm_get, _afm_chg),
        (u"Skip unseen text", _kget, _kchg),
        (u"Transitions", _tr_get, _tr_chg),
        (u"Music volume", _mget, _mchg),
        (u"Sound effects volume", _sget, _schg),
        (u"Boot prompt length", _delay_get, _delay_chg),
        (u"Show port credit at boot", _credit_get, _credit_chg),
        (u"Keep saves from being auto-cleared", lambda: u"[ Request ]", _persist_chg),
        (u"Open game folder", lambda: u"[ Open ]", _folder_chg),
        (u"Restore BIOS defaults", lambda: u"[ Reset ]", _defaults_chg),
        (u"Save settings and continue boot", lambda: u"[ Boot ]", _exit_chg),
    ]

    def bios_change(i, d):
        bios_message[0] = u""
        return BIOS_ROWS[i][2](d)

    def bios_value(i):
        return _esc(BIOS_ROWS[i][1]())

    def bios_info():
        ri = {}
        try:
            ri = renpy.get_renderer_info()
        except Exception:
            pass
        lines = [
            (u"Ren'Py", unicode(renpy.version_only)),
            (u"Renderer", unicode(ri.get("renderer", "n/a")) + u" " + unicode(ri.get("version", ""))[:18]),
            (u"Game size", u"%dx%d" % (config.screen_width, config.screen_height)),
            (u"Window", _js("window.innerWidth + 'x' + window.innerHeight + ' @' + window.devicePixelRatio + 'x'")),
            (u"CPU threads", _js("String(navigator.hardwareConcurrency || 'n/a')")),
            (u"JS heap", _js("performance.memory ? Math.round(performance.memory.usedJSHeapSize/1048576) + ' MB' : 'n/a'")),
            (u"Audio", _js("(window.renpyAudio && renpyAudio.context) ? renpyAudio.context.state : 'n/a'")),
            (u"Online", _js("navigator.onLine ? 'yes' : 'no'")),
            (u"Language", _js("navigator.language")),
            (u"Saves", u"browser storage"),
        ]
        return [ (a, _esc(b)) for a, b in lines ]

    bios_ran = [ False ]

screen bios_prompt(delay):
    zorder 300
    modal True
    default left = delay
    add Solid("#000000")
    vbox:
        xpos 48
        ypos 48
        spacing 10
        text "DDLC Web Port BIOS v1.0" font "DejaVuSans.ttf" size 26 color "#c0c0c0"
        text "Port by emr09" font "DejaVuSans.ttf" size 20 color "#808080"
        null height 24
        text "Press ENTER to enter setup  ([left])" font "DejaVuSans.ttf" size 24 color "#ffffff"
    textbutton "Enter setup":
        xalign 0.5
        yalign 0.9
        text_font "DejaVuSans.ttf"
        text_size 24
        text_color "#ffffff"
        text_hover_color "#ffff55"
        action Return(True)
    key "K_RETURN" action Return(True)
    key "K_KP_ENTER" action Return(True)
    timer 1.0 repeat True action If(left <= 1, Return(False), SetScreenVariable("left", left - 1))

screen bios_setup():
    zorder 300
    modal True
    default sel = 0
    default info = bios_info()
    $ n = len(BIOS_ROWS)
    add Solid("#0000aa")

    # title bar
    frame:
        background Solid("#c0c0c0")
        xfill True
        ysize 40
        text "DDLC WEB PORT BIOS SETUP UTILITY" font "DejaVuSans.ttf" size 24 color "#000000" align (0.5, 0.5)

    # settings panel
    frame:
        background Solid("#0000aa")
        xpos 24
        ypos 64
        xsize 800
        ysize 560
        padding (0, 0)
        add Frame(Solid("#ffffff"), 0, 0) xysize (800, 2)
        vbox:
            ypos 8
            spacing 1
            for i in range(n):
                button:
                    xsize 796
                    ysize 34
                    xpadding 12
                    background (Solid("#c0c0c0") if i == sel else None)
                    hovered SetScreenVariable("sel", i)
                    action Function(bios_change, i, 1)
                    alternate Function(bios_change, i, -1)
                    text BIOS_ROWS[i][0] font "DejaVuSans.ttf" size 21 yalign 0.5 substitute False color ("#000000" if i == sel else "#ffffff")
                    text bios_value(i) font "DejaVuSans.ttf" size 21 yalign 0.5 xalign 1.0 substitute False color ("#000000" if i == sel else "#ffff55")

    # info panel
    frame:
        background Solid("#000080")
        xpos 848
        ypos 64
        xsize 408
        ysize 560
        padding (16, 14)
        vbox:
            spacing 6
            text "System information" font "DejaVuSans.ttf" size 21 color "#ffffff"
            null height 6
            for a, b in info:
                hbox:
                    xsize 376
                    text a font "DejaVuSans.ttf" size 18 color "#a0a0ff"
                    text b font "DejaVuSans.ttf" size 18 color "#ffffff" xalign 1.0 substitute False
            null height 12
            text "FPS counter shows the browser's frame rate, frame time and memory in the top right corner." font "DejaVuSans.ttf" size 16 color "#a0a0ff"

    text bios_message[0] xpos 24 ypos 632 font "DejaVuSans.ttf" size 18 color "#ffff55" substitute False
    text "Up/Down  Select      Left/Right  Change      Enter  Apply      Esc  Save and boot" xpos 24 ypos 676 font "DejaVuSans.ttf" size 19 color "#c0c0c0"

    key "K_UP" action SetScreenVariable("sel", (sel - 1) % n)
    key "K_DOWN" action SetScreenVariable("sel", (sel + 1) % n)
    key "K_LEFT" action Function(bios_change, sel, -1)
    key "K_RIGHT" action Function(bios_change, sel, 1)
    key "K_RETURN" action Function(bios_change, sel, 1)
    key "K_KP_ENTER" action Function(bios_change, sel, 1)
    key "K_ESCAPE" action Return(True)
