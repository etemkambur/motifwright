"""Bağımlılıksız minimal MIDI okuyucu/yazıcı (SMF type 0/1). UTF-8, pathlib."""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import struct
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Note:
    track: int
    channel: int
    pitch: int
    start: int      # tick
    end: int        # tick
    velocity: int


@dataclass
class MidiFile:
    ppq: int = 480
    track_names: list = field(default_factory=list)
    tempos: list = field(default_factory=list)      # (tick, usec_per_quarter)
    time_sigs: list = field(default_factory=list)   # (tick, num, den)
    cc_events: list = field(default_factory=list)   # (track, tick, channel, cc, value)
    notes: list = field(default_factory=list)
    programs: dict = field(default_factory=dict)    # track -> ilk program numarası

    def tempo_at(self, tick: int) -> int:
        cur = 500000
        for t, us in sorted(self.tempos):
            if t <= tick:
                cur = us
        return cur

    def ticks_to_ms(self, ticks: int, at_tick: int = 0) -> float:
        return ticks * self.tempo_at(at_tick) / self.ppq / 1000.0


def _read_vlq(data: bytes, pos: int):
    val = 0
    while True:
        b = data[pos]
        pos += 1
        val = (val << 7) | (b & 0x7F)
        if not b & 0x80:
            return val, pos


def read_midi(path) -> MidiFile:
    data = Path(path).read_bytes()
    if data[:4] != b"MThd":
        raise ValueError("Geçerli bir MIDI dosyası değil (MThd yok)")
    _, ntracks, division = struct.unpack(">HHH", data[8:14])
    if division & 0x8000:
        raise ValueError("SMPTE zaman tabanı desteklenmiyor")
    mf = MidiFile(ppq=division)
    pos = 14
    for ti in range(ntracks):
        if data[pos:pos + 4] != b"MTrk":
            raise ValueError(f"Track {ti}: MTrk bulunamadı")
        length = struct.unpack(">I", data[pos + 4:pos + 8])[0]
        pos += 8
        end = pos + length
        tick, running = 0, None
        name = f"track{ti}"
        active = {}
        while pos < end:
            delta, pos = _read_vlq(data, pos)
            tick += delta
            status = data[pos]
            if status == 0xFF:
                mtype = data[pos + 1]
                ln, p2 = _read_vlq(data, pos + 2)
                payload = data[p2:p2 + ln]
                pos = p2 + ln
                if mtype == 0x03:
                    name = payload.decode("utf-8", "replace")
                elif mtype == 0x51 and ln == 3:
                    mf.tempos.append((tick, int.from_bytes(payload, "big")))
                elif mtype == 0x58 and ln >= 2:
                    mf.time_sigs.append((tick, payload[0], 2 ** payload[1]))
                continue
            if status in (0xF0, 0xF7):
                ln, p2 = _read_vlq(data, pos + 1)
                pos = p2 + ln
                continue
            if status & 0x80:
                running = status
                pos += 1
            kind, ch = running & 0xF0, running & 0x0F
            if kind in (0xC0, 0xD0):
                if kind == 0xC0:
                    mf.programs.setdefault(ti, data[pos])
                pos += 1
                continue
            d1, d2 = data[pos], data[pos + 1]
            pos += 2
            if kind == 0x90 and d2 > 0:
                active.setdefault((ch, d1), []).append((tick, d2))
            elif kind == 0x80 or (kind == 0x90 and d2 == 0):
                stack = active.get((ch, d1))
                if stack:
                    s, v = stack.pop(0)
                    mf.notes.append(Note(ti, ch, d1, s, tick, v))
            elif kind == 0xB0:
                mf.cc_events.append((ti, tick, ch, d1, d2))
        pos = end
        mf.track_names.append(name)
    mf.notes.sort(key=lambda n: (n.start, n.pitch))
    return mf


def _vlq(n: int) -> bytes:
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def write_midi(path, tracks, ppq=480, tempo_bpm=120.0, time_sig=(4, 4), tempo_changes=None, time_sig_changes=None):
    """tracks: [{'name': str, 'channel': int,
                 'notes': [(start_tick, dur_tick, pitch, vel)],
                 'cc': [(tick, cc_no, value)],
                 'program': 0-127 (isteğe bağlı)}]
    Track 0 tempo ve ölçü bilgisini taşır; tempo_changes=[(tick, bpm), ...] (Kural 31) ve
    time_sig_changes=[(tick, num, den), ...] (Kural 29) desteklenir."""
    chunks = []
    dd_map = {1: 0, 2: 1, 4: 2, 8: 3, 16: 4}
    ts_list = list(time_sig_changes) if time_sig_changes else [(0, time_sig[0], time_sig[1])]
    if not any(t == 0 for t, _, _ in ts_list):
        ts_list.insert(0, (0, time_sig[0], time_sig[1]))
    meta_ev = []
    for t_tick, num, den in sorted(ts_list, key=lambda x: x[0]):
        meta_ev.append((int(t_tick), 0, b"\xff\x58\x04" + bytes([int(num), dd_map[int(den)], 24, 8])))
    changes = list(tempo_changes) if tempo_changes else [(0, tempo_bpm)]
    if not any(t == 0 for t, _ in changes):
        changes.insert(0, (0, tempo_bpm))
    for t_tick, bpm in sorted(changes, key=lambda x: x[0]):
        us = int(round(60_000_000 / float(bpm)))
        meta_ev.append((int(t_tick), 1, b"\xff\x51\x03" + us.to_bytes(3, "big")))
    meta_ev.sort(key=lambda e: (e[0], e[1]))
    t0 = bytearray()
    last = 0
    for t_tick, _, raw in meta_ev:
        t0 += _vlq(max(0, t_tick - last)) + raw
        last = t_tick
    t0 += b"\x00\xff\x2f\x00"
    chunks.append(b"MTrk" + struct.pack(">I", len(t0)) + bytes(t0))
    for tr in tracks:
        ch = tr.get("channel", 0)
        ev = []
        if tr.get("program") is not None:
            ev.append((0, -1, bytes([0xC0 | ch, int(tr["program"])])))
        for s, d, p, v in tr.get("notes", []):
            ev.append((s, 1, bytes([0x90 | ch, p, v])))
            ev.append((s + d, 0, bytes([0x80 | ch, p, 0])))
        for t, cc, val in tr.get("cc", []):
            ev.append((t, 2, bytes([0xB0 | ch, cc, val])))
        ev.sort(key=lambda e: (e[0], e[1]))
        nm = tr.get("name", "").encode("utf-8")
        body = b"\x00\xff\x03" + _vlq(len(nm)) + nm
        last = 0
        for t, _, raw in ev:
            body += _vlq(t - last) + raw
            last = t
        body += b"\x00\xff\x2f\x00"
        chunks.append(b"MTrk" + struct.pack(">I", len(body)) + body)
    hdr = b"MThd" + struct.pack(">IHHH", 6, 1, len(chunks), ppq)
    Path(path).write_bytes(hdr + b"".join(chunks))
