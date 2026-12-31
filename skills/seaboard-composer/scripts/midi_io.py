"""Standard MIDI files, one virtual output port per independent instrument."""

import time
from collections import defaultdict

import mido
import numpy as np
from surface import MODELS, PPQ, check, read
from surface import model as resolve_model


def data(x):
    return min(127, max(0, round(float(x) * 127)))


def stream(panel, port):
    events = []

    def send(tick, priority, kind, channel, **kw):
        events.append((tick, priority, mido.Message(kind, channel=channel, **kw)))

    def cc(ch, num, v, tick=0, priority=0):
        send(tick, priority, "control_change", ch, control=num, value=v)

    def rpn(ch, param, value):
        for num, v in [
            (101, 0),
            (100, param),
            (6, value),
            (38, 0),
            (101, 127),
            (100, 127),
        ]:
            cc(ch, num, v)

    manager = panel.master
    if panel.mode == "mpe":
        rpn(manager, 6, len(panel.pool))
        rpn(manager, 0, 2)
    for ch in panel.pool:
        rpn(ch, 0, panel.bend)
    dest = panel.pool if panel.mode == "multi" else [manager]
    for beat, bank, program in panel.programs:
        tick = round(beat * PPQ)
        for ch in dest:
            cc(ch, 0, bank // 128, tick, 2)
            cc(ch, 32, bank % 128, tick, 2)
            send(tick, 2, "program_change", ch, program=program)
    for num, lane in panel.moves.items():
        t = lane[0]
        samples = (
            t
            if num in (64, 66, 67)
            else np.unique(
                np.r_[t, panel.clock.beat(np.arange(0, panel.clock.at(t[-1]), 0.01))]
            )
        )
        prev = None
        for b, v in zip(samples, read(lane, samples, num in (64, 66, 67))):
            value = data(v)
            if value != prev:
                for ch in dest:
                    cc(ch, num, value, round(b * PPQ), 0.5)
                prev = value
    for n in panel.notes:
        ticks = np.rint(panel.clock.beat(n.t) * PPQ).astype(int)
        ch = n.channel
        send(ticks[-1], 1, "note_off", ch, note=n.pitch, velocity=data(n.lift))
        send(ticks[0], 4, "note_on", ch, note=n.pitch, velocity=max(1, data(n.strike)))
        if panel.mode == "piano":
            continue
        old = {}
        for t, g, s, p in zip(ticks, n.glide, n.slide, n.press):
            if t >= ticks[-1]:
                continue
            values = {
                "glide": int(np.clip(round(g / panel.bend * 8192), -8192, 8191)),
                "press": data(p),
                "slide": data(s),
            }
            if (
                old.get("glide") != values["glide"]
                and panel.c.get("glideTracking") != "off"
            ):
                send(t, 3, "pitchwheel", ch, pitch=values["glide"])
            if (
                not panel.grand
                and old.get("slide") != values["slide"]
                and panel.c.get("slideTracking", panel.c.get("glideTracking")) != "off"
            ):
                cc(ch, panel.c.get("slideCC", 74), values["slide"], t, 3)
            if old.get("press") != values["press"]:
                if panel.poly:
                    send(t, 5, "polytouch", ch, note=n.pitch, value=values["press"])
                elif panel.c.get("pressTracking") != "off":
                    send(t, 3, "aftertouch", ch, value=values["press"])
            old = values
    track = mido.MidiTrack()
    track.append(mido.MetaMessage("track_name", name=panel.id))
    track.append(mido.MetaMessage("midi_port", port=port))
    last = 0
    for tick, priority, msg in sorted(events, key=lambda e: e[:2]):
        track.append(msg.copy(time=int(tick - last)))
        last = tick
    return track


def export(panels, path):
    file = mido.MidiFile(type=1, ticks_per_beat=PPQ)
    meta = file.add_track()
    last = 0
    for pos, bpm in zip(panels[0].clock.pos, panels[0].clock.bpm):
        tick = round(pos * PPQ)
        meta.append(
            mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=tick - last)
        )
        last = tick
    for port, panel in enumerate(panels):
        file.tracks.append(stream(panel, port))
    file.save(path)
    if len(panels) > 1:
        for i, track in enumerate(file.tracks[1:], 1):
            mido.MidiFile(type=1, ticks_per_beat=PPQ, tracks=[meta, track]).save(
                path.with_name(path.stem + f"-{i:02d}.mid")
            )


def play(path, name):
    file = mido.MidiFile(path)
    check(len(file.tracks) <= 2, "Send one port at a time using the numbered file")
    with mido.open_output(name, autoreset=True) as device:
        for msg in file.play():
            device.send(msg)


def record(name, seconds, path):
    file = mido.MidiFile(type=0, ticks_per_beat=PPQ)
    track = file.add_track()
    active = set()
    last = 0
    with mido.open_input(name) as port:
        start = time.monotonic()
        while time.monotonic() - start < seconds:
            for msg in port.iter_pending():
                if msg.is_realtime:
                    continue
                tick = round((time.monotonic() - start) * 2 * PPQ)
                track.append(msg.copy(time=tick - last))
                last = tick
                if msg.type in ("note_on", "note_off"):
                    (
                        active.add
                        if msg.type == "note_on" and msg.velocity
                        else active.discard
                    )((msg.channel, msg.note))
            time.sleep(0.001)
    for ch, key in active:
        track.append(mido.Message("note_off", channel=ch, note=key))
    file.save(path)


def import_mpe(path, model, bend=48):
    """Decode one MPE zone, preserving the performance in editable note curves."""
    file = mido.MidiFile(path)
    check(
        len({m.port for tr in file.tracks for m in tr if m.type == "midi_port"}) <= 1,
        "Import one numbered port at a time",
    )
    state = defaultdict(lambda: {"glide": 0, "press": 0.5, "slide": 0.5})
    ranges = defaultdict(lambda: bend)
    rpn = defaultdict(lambda: [127, 127])
    active = {}
    bank = defaultdict(lambda: [0, 0])
    programs = []
    notes = []
    controls = defaultdict(dict)
    tempos = {0: 120}
    beat = 0
    for msg in mido.merge_tracks(file.tracks):
        beat += msg.time / file.ticks_per_beat
        if msg.type == "set_tempo":
            tempos[beat] = mido.tempo2bpm(msg.tempo)
        if not hasattr(msg, "channel"):
            continue
        ch = msg.channel
        axis = None
        if msg.type == "control_change":
            num = msg.control
            if num in (0, 32):
                bank[ch][int(num == 32)] = msg.value
            elif num == 101:
                rpn[ch][0] = msg.value
            elif num == 100:
                rpn[ch][1] = msg.value
            elif num == 6 and rpn[ch] == [0, 0]:
                ranges[ch] = msg.value
            elif num == 74:
                axis, value = "slide", msg.value / 127
            elif 21 <= num <= 31 or num in (7, 11, 64, 66, 67, 107, 109, 111, 113, 114):
                controls[f"cc{num}"][beat] = msg.value / 127
        elif msg.type == "program_change":
            programs.append([beat, bank[ch][0] * 128 + bank[ch][1], msg.program])
        elif msg.type == "pitchwheel":
            axis, value = "glide", msg.pitch * ranges[ch] / 8192
        elif msg.type == "aftertouch":
            axis, value = "press", msg.value / 127
        elif msg.type == "note_on" and msg.velocity:
            check(ch not in active, "MPE import expects one active finger per channel")
            active[ch] = dict(
                at=beat,
                note=msg.note,
                strike=msg.velocity / 127,
                **{k: {beat: v} for k, v in state[ch].items()},
            )
        elif msg.type in ("note_on", "note_off") and ch in active:
            e = active.pop(ch)
            check(e["note"] == msg.note and beat > e["at"], "Inconsistent MPE note-off")
            e.update(dur=beat - e["at"], lift=msg.velocity / 127)
            for k in state[ch]:
                e[k] = [[(t - e["at"]) / e["dur"], v] for t, v in e[k].items()]
            if "grand" in model.lower():
                del e["slide"]
            notes.append(e)
        if axis:
            state[ch][axis] = value
            if ch in active:
                active[ch][axis][beat] = value
    check(notes and not active, "Empty file or dangling notes")
    _, size, default, family = MODELS[resolve_model(model)]
    low = min(e["note"] for e in notes)
    high = max(e["note"] for e in notes)
    units = 1
    for e in notes:
        for _, d in e["glide"]:
            low = min(low, round(e["note"] + d))
            high = max(high, round(e["note"] + d))
    if family == "block":
        units = max(1, (high - low) // size + 1)
        size *= units
    check(
        high - low < size and units <= 4,
        "Recording spans multiple octave shifts. Split the MIDI take.",
    )
    left = max(0, min(128 - size, low, max(default, high - size + 1)))
    from gear import AIR

    air = {
        k: list(controls.pop("cc" + str(num)).items())
        for k, num in AIR.items()
        if "cc" + str(num) in controls and family != "grand"
    }
    return {
        "air": air,
        "programs": programs,
        "units": units,
        "left": left,
        "tempoMap": list(tempos.items()),
        "model": model,
        "bend": max(
            (v for v in ranges.values() if v > 2),
            default=max(ranges.values(), default=bend),
        ),
        "semitoneLegato": False,
        "controls": {k: list(v.items()) for k, v in controls.items()},
        "notes": sorted(notes, key=lambda e: e["at"]),
    }
