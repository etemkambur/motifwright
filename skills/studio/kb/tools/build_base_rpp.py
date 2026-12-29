#!/usr/bin/env python3
"""Sabit proje şablonu üreticisi (Faz 0.8): kb/templates/base_project.RPP.

Özellikler (templates/README.md şartları):
  - Bus yapısı: Drums/Perc, Bass (Sub Bass + Mid Bass ayrı), Piano Bus (4 kHz sertlik hedefi ayrı),
    Strings/Orch, Synth/Pad, FX/EarCandy, Melody Bus
  - Send/Return: Reverb A (kısa), Reverb B (uzun, pre-delay notlu), Parallel Tape (CHOWTapeModel),
    NY Compression (ReaComp)
  - Master zinciri (REAPER 7.86'da doğrulanmış):
    JS: KanakaMSEncoder1 -> ReaEQ (yalnızca ch2 Side 2x180 Hz HPF, Kural 38) -> JS: KanakaMS5
    -> ReaComp (hafif glue) -> ReaLimit (tavan -1.0 dBTP)
  - İz adları lint_midi.py aralık eşlemesiyle uyumlu
  - Gain staging (-18 dBFS RMS hedefi), PDC/oversampling/dither notları, tempo haritası alanı, bölüm marker'ları
  - Kullanıcının mevcut ProjectTemplates dosyalarına DOKUNMAZ; yalnızca kb/templates/base_project.RPP yazar.

Kullanım:
  python tools/build_base_rpp.py [--out templates/base_project.RPP] [--bpm 92]
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import base64
import struct
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB = HERE.parent
DEFAULT_OUT = KB / "templates" / "base_project.RPP"

# REAPER 7.86'da ölçülmüş ReaEQ 32-bayt kuyruk sabiti (master_gain=1.0, show_tabs/flags)
REAEQ_TAIL = bytes.fromhex(
    "0100000001000000000000000000f03f00000000000000000000000002000100"
)

# REAPER 7.86'da doğrulanmış eklenti durum blokları
REACOMP_GLUE_VST = """      <VST "VST: ReaComp (Cockos)" reacomp.dll 0 "" 1919247213<5653547265636D726561636F6D700000> ""
      bWNlcu9e7f4EAAAAAQAAAAAAAAACAAAAAAAAAAQAAAAAAAAACAAAAAAAAAACAAAAAQAAAAAAAAACAAAAAAAAAFwAAAAAAAAAAAAQAA==
      776t3g3wrd7sUTg+pptEPI/CdT0pXA89AAAAAAAAAAAAAIA/AAAAAAAAAAAAAAAAnNEHMwAAgD8AAAAAzcxMPQAAAAAAAAAAAAAAAAAAgD4AAAAAAAAAAAAAAAA=
      AAAQAAAA
      >"""

REALIMIT_M1DB_VST = """      <VST "VST: ReaLimit (Cockos)" realimit.dll 0 "" 1919708532<565354726C6D747265616C696D697400> ""
      dG1scu5e7f4CAAAAAQAAAAAAAAACAAAAAAAAAAIAAAABAAAAAAAAAAIAAAAAAAAAMAAAAAEAAAAAABAA
      AwAAAAAAAAAAAACg//8RQAAAAIAAAPC/AgAAAAACAAAAAAAAAAAAAD+fduMQw8Y/
      AAAQAAAA
      >"""

REAVERBATE_SHORT_VST = """      <VST "VST: ReaVerbate (Cockos)" reaverbate.dll 0 "" 1920361016<56535472766238726561766572626174> ""
      OGJ2cu9e7f4CAAAAAQAAAAAAAAACAAAAAAAAAAIAAAABAAAAAAAAAAIAAAAAAAAAKAAAAAAAAAAAABAA
      776t3g3wrd4AAIA/AAAAABSuRz9SuB4/mplZP4/CdT0AAIA/AAAAAA==
      AAAQAAAA
      >"""

CHOWTAPE_VST_HEADER = (
    '      <VST "VST3: CHOWTapeModel (chowdsp)" CHOWTapeModel.vst3 0 "" '
    '184800821{ABCDEF019182FAEB43686F774A646F78} ""'
)


def deterministic_guid(name: str) -> str:
    return "{" + str(uuid.uuid5(uuid.NAMESPACE_DNS, f"besteci.base_rpp.{name}")).upper() + "}"


def rgb_to_reaper_col(r: int, g: int, b: int) -> int:
    """Windows REAPER native color integer (0x01000000 | BGR)."""
    return 0x01000000 | (b << 16) | (g << 8) | r


def build_reaeq_vst(bands: list[tuple[int, int, float, float, float]], in_pins=(1, 2), out_pins=(1, 2), indent="      ") -> str:
    """ReaEQ binary VST chunk üretir.

    bands: [(bandtype, enabled, freq_hz, gain_lin, bw_oct), ...]
      ReaEQ binary bandtype kodları (REAPER 7.86'da ölçüldü):
        0 = Low Shelf, 1 = High Shelf, 4 = High Pass, 8 = Band
    in_pins / out_pins:
      Stereo normal: (1, 2) / (1, 2)
      Yalnızca Side (ch2): (0, 2) / (0, 2)  -> ch1 (Mid) dokunulmadan geçer
    """
    raw = bytearray(struct.pack("<II", 33, len(bands)))
    for btype, en, freq, gain, bw in bands:
        raw += struct.pack("<IIdddB", int(btype), int(en), float(freq), float(gain), float(bw), 1)
    raw += REAEQ_TAIL
    hdr = (
        bytes.fromhex("71656572ee5eedfe")
        + struct.pack("<IQQIQQI", 2, in_pins[0], in_pins[1], 2, out_pins[0], out_pins[1], len(raw))
        + bytes.fromhex("0100000000001000")
    )
    hdr_b64 = base64.b64encode(hdr).decode("ascii")
    raw_b64 = base64.b64encode(bytes(raw)).decode("ascii")
    return (
        f'{indent}<VST "VST: ReaEQ (Cockos)" reaeq.dll 0 "" 1919247729<56535472656571726561657100000000> ""\n'
        f"{indent}{hdr_b64}\n"
        f"{indent}{raw_b64}\n"
        f"{indent}AAAQAAAA\n"
        f"{indent}>"
    )


def build_chowtape_parallel_vst(indent="      ") -> str:
    """CHOWTapeModel VST3 (paralel bant return: drywet=100.0, drive=0.35, sat=0.28, 15 ips, os=1).
    REAPER 7.86 JUCE VST3 VC2! + JUCEPrivateData ikili paket formatı ile doğrulanmıştır."""
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?> '
        '<state version="2.11.4"><Parameters>'
        '<PARAM id="chew_depth" value="0.0"/><PARAM id="chew_freq" value="0.0"/><PARAM id="chew_var" value="0.0"/>'
        '<PARAM id="deg_amt" value="0.0"/><PARAM id="deg_depth" value="0.0"/><PARAM id="deg_var" value="0.0"/>'
        '<PARAM id="depth" value="0.0"/><PARAM id="drive" value="0.350"/><PARAM id="drywet" value="100.0"/>'
        '<PARAM id="gap" value="1.0"/><PARAM id="h_bass" value="0.0"/><PARAM id="h_treble" value="0.0"/>'
        '<PARAM id="ingain" value="0.0"/><PARAM id="mode" value="2"/><PARAM id="os" value="1"/>'
        '<PARAM id="outgain" value="0.0"/><PARAM id="rate" value="0.3"/><PARAM id="sat" value="0.280"/>'
        '<PARAM id="spacing" value="0.1"/><PARAM id="speed" value="15.0"/><PARAM id="thick" value="0.1"/>'
        '<PARAM id="width" value="0.5"/><PARAM id="wow_depth" value="0.0"/><PARAM id="wow_rate" value="0.25"/>'
        '<PARAM id="preset" value="0"/><PARAM id="os_factor" value="1.0"/><PARAM id="os_mode" value="0.0"/>'
        '<PARAM id="os_render_factor" value="1.0"/><PARAM id="os_render_mode" value="0.0"/>'
        '<PARAM id="os_render_like_realtime" value="1.0"/><PARAM id="mix_group" value="0.0"/>'
        '<properties><plugin is_stereo="1"/></properties></Parameters></state>'
    ).encode("utf-8")
    juce_tail = (
        b"\x00" * 9
        + b"JUCEPrivateData\x00\x01\x01Bypass\x00\x01\x01\x03\x00\x1d\x00\x00\x00\x00\x00\x00\x00JUCEPrivateData\x00"
    )
    body_payload = b"VC2!" + struct.pack("<I", len(xml) + 1) + xml + juce_tail
    raw = struct.pack("<II", len(body_payload), 1) + body_payload + b"\x00" * 8
    hdr = (
        bytes.fromhex("35d6030bee5eedfe02000000010000000000000002000000000000000200000001000000000000000200000000000000")
        + struct.pack("<I", len(raw))
        + bytes.fromhex("01000000ffff0000")
    )
    hdr_b64 = base64.b64encode(hdr).decode("ascii")
    raw_b64 = base64.b64encode(raw).decode("ascii")
    lines = [raw_b64[i : i + 128] for i in range(0, len(raw_b64), 128)]
    body = f"\n{indent}".join([hdr_b64, *lines, "AAAAAAAA"])
    return f"{CHOWTAPE_VST_HEADER}\n{indent}{body}\n{indent}>"


def build_track(
    name: str,
    color: int,
    isbus: tuple[int, int] = (0, 0),
    vol: float = 1.0,
    fx_blocks: list[str] | None = None,
    aux_recvs: list[tuple[int, float, int]] | None = None,
) -> str:
    """REAPER <TRACK> bloğu üretir.
    isbus: (0,0)=normal iz, (1,1)=klasör başlangıcı, (2,-1)=klasör sonu
    aux_recvs: [(src_track_idx, gain_lin, muted_flag), ...]
    """
    tid = deterministic_guid(name)
    parts = [
        "  <TRACK",
        f'    NAME "{name}"',
        f"    PEAKCOL {color}",
        f"    VOLPAN {vol:.6f} 0.0000 -1 -1 1",
        "    MUTESOLO 0 0 0",
        "    IPHASE 0",
        f"    ISBUS {isbus[0]} {isbus[1]}",
        "    BUSCOMP 0 0 0 0 0",
        "    SHOWINMIX 1 0.6667 0.5 1 0.5 -1 -1 -1",
        "    SEL 0",
        "    REC 0 0 1 0 0 0 0 0",
        "    NCHAN 2",
        f"    FX {1 if fx_blocks else 0}",
        f"    TRACKID {tid}",
    ]
    for src_idx, gain, muted in aux_recvs or []:
        # AUXRECV src_idx mode(0=post-fader) vol pan mute mono phase src_ch dst_ch ...
        parts.append(f"    AUXRECV {src_idx} 0 {gain:.6f} 0.000000 {muted} 0 0 0 0 -1:U 0 -1 ''")
    if fx_blocks:
        parts.append("    <FXCHAIN")
        parts.append("      WNDRECT 0 0 0 0")
        parts.append("      SHOW 0")
        parts.append("      LASTSEL 0")
        parts.append("      DOCKED 0")
        parts.append("      BYPASS 0 0 0")
        for fb in fx_blocks:
            parts.append(fb)
            parts.append("      WAK 0 0")
        parts.append("    >")
    parts.append("  >")
    return "\n".join(parts)


def build_base_rpp(bpm: float = 92.0, time_sig: tuple[int, int] = (4, 4), sr: int = 44100) -> str:
    """Sabit stüdyo şablonu RPP metnini üretir."""
    c_drum = rgb_to_reaper_col(210, 80, 70)
    c_bass = rgb_to_reaper_col(75, 115, 210)
    c_piano = rgb_to_reaper_col(225, 180, 70)
    c_orch = rgb_to_reaper_col(90, 175, 115)
    c_synth = rgb_to_reaper_col(165, 100, 210)
    c_fx = rgb_to_reaper_col(90, 185, 200)
    c_mel = rgb_to_reaper_col(235, 130, 65)
    c_ret = rgb_to_reaper_col(130, 135, 150)

    # Master zinciri: KanakaMSEncoder1 -> ReaEQ (Side ch2 2x180 Hz HPF, Kural 38) -> KanakaMS5 -> ReaComp -> ReaLimit (-1 dBTP)
    master_ms_eq = build_reaeq_vst([(4, 1, 180.0, 1.0, 1.414), (4, 1, 180.0, 1.0, 1.414)], in_pins=(0, 2), out_pins=(0, 2), indent="    ")

    # Piano bus: 3.6 kHz hafif keçe yumuşatma rafı / kontrol EQ (Cilt 4 & TARGETS piano_bus 4kHz <= %0.05)
    piano_bus_eq = build_reaeq_vst([(4, 1, 70.0, 1.0, 1.414), (1, 1, 3600.0, 0.7079, 0.9)], in_pins=(1, 2), out_pins=(1, 2))
    # Reverb return HPF (220-250 Hz altı reverb çamurunu temizler)
    rev_a_eq = build_reaeq_vst([(4, 1, 220.0, 1.0, 1.414)], in_pins=(1, 2), out_pins=(1, 2))
    rev_b_eq = build_reaeq_vst([(4, 1, 250.0, 1.0, 1.414)], in_pins=(1, 2), out_pins=(1, 2))

    # İz listesi (0-tabanlı indeksler AUXRECV için sabitlenir)
    #  0: Drums/Perc (folder)   1: Drums   2: Percussion (end)
    #  3: Bass (folder)         4: Sub Bass   5: Mid Bass (end)
    #  6: Piano Bus (folder)    7: Piano (end)
    #  8: Strings/Orch (folder) 9: Violin  10: Viola  11: Cello  12: Contrabass  13: Flute  14: Oboe  15: Clarinet  16: Harp  17: Marimba (end)
    # 18: Synth/Pad (folder)   19: Analog Pad (end)
    # 20: FX/EarCandy (folder) 21: FX (end)
    # 22: Melody Bus (folder)  23: Melody (end)
    # 24: Return: Reverb A (Short)
    # 25: Return: Reverb B (Long Pre-Delay)
    # 26: Return: Parallel Tape
    # 27: Return: NY Compression
    tracks = [
        build_track("Drums/Perc", c_drum, isbus=(1, 1)),
        build_track("Drums", c_drum),
        build_track("Percussion", c_drum, isbus=(2, -1)),
        build_track("Bass", c_bass, isbus=(1, 1)),
        build_track("Sub Bass", c_bass),
        build_track("Mid Bass", c_bass, isbus=(2, -1)),
        build_track("Piano Bus", c_piano, isbus=(1, 1), fx_blocks=[piano_bus_eq]),
        build_track("Piano", c_piano, isbus=(2, -1)),
        build_track("Strings/Orch", c_orch, isbus=(1, 1)),
        build_track("Violin", c_orch),
        build_track("Viola", c_orch),
        build_track("Cello", c_orch),
        build_track("Contrabass", c_orch),
        build_track("Flute", c_orch),
        build_track("Oboe", c_orch),
        build_track("Clarinet", c_orch),
        build_track("Harp", c_orch),
        build_track("Marimba", c_orch, isbus=(2, -1)),
        build_track("Synth/Pad", c_synth, isbus=(1, 1)),
        build_track("Analog Pad", c_synth, isbus=(2, -1)),
        build_track("FX/EarCandy", c_fx, isbus=(1, 1)),
        build_track("FX", c_fx, isbus=(2, -1)),
        build_track("Melody Bus", c_mel, isbus=(1, 1)),
        build_track("Melody", c_mel, isbus=(2, -1)),
        # Send/Return izleri (varsayılan post-fader -18 dB send, mute=1: reçete ihtiyacına göre açılır)
        build_track(
            "Return: Reverb A (Short)",
            c_ret,
            fx_blocks=[rev_a_eq, REAVERBATE_SHORT_VST],
            aux_recvs=[(6, 0.125893, 1), (8, 0.125893, 1), (22, 0.125893, 1)],
        ),
        build_track(
            "Return: Reverb B (Long Pre-Delay)",
            c_ret,
            fx_blocks=[rev_b_eq, REAVERBATE_SHORT_VST],
            aux_recvs=[(6, 0.100000, 1), (8, 0.125893, 1), (18, 0.125893, 1), (22, 0.100000, 1)],
        ),
        build_track(
            "Return: Parallel Tape",
            c_ret,
            fx_blocks=[build_chowtape_parallel_vst()],
            aux_recvs=[(0, 0.158489, 1), (6, 0.158489, 1), (8, 0.125893, 1)],
        ),
        build_track(
            "Return: NY Compression",
            c_ret,
            fx_blocks=[REACOMP_GLUE_VST],
            aux_recvs=[(0, 0.251189, 1), (3, 0.199526, 1)],
        ),
    ]

    # Bölüm marker'ları (16 ölçülük A/B/C/D iskeleti)
    bar_s = 60.0 / bpm * (4.0 * time_sig[0] / time_sig[1])
    markers = [
        f'  MARKER 1 {0 * bar_s:.6f} "A_Intro" 0 0 1 R',
        f'  MARKER 2 {16 * bar_s:.6f} "B_Gelisme" 0 0 1 R',
        f'  MARKER 3 {32 * bar_s:.6f} "C_Doruk" 0 0 1 R',
        f'  MARKER 4 {48 * bar_s:.6f} "D_Cozulme" 0 0 1 R',
    ]

    notes = "\n".join(
        [
            "    |Motifwright Sabit Proje Şablonu (REAPER 7.86)",
            "    |GAIN STAGING: Tüm enstrüman kaynakları -18 dBFS RMS civarı giriş hedefler; bus başı >= 6 dB headroom bırak.",
            "    |MASTER ZİNCİRİ: KanakaMSEncoder1 -> ReaEQ (Yalnızca ch2 Side 2x180 Hz HPF, Kural 38) -> KanakaMS5 -> ReaComp -> ReaLimit (-1.0 dBTP).",
            "    |PIANO BUS: 4 kHz üstü enerji <= %0.05 hedefi için ayrı bus (measure.py --bus piano_bus).",
            "    |PDC / OVERSAMPLING / DITHER: CHOWTapeModel render oversampling (os_render_like_realtime=1) açık; REAPER PDC otomatik telafi eder.",
            "    |DITHER: 24-bit/32-bit float ara masterlarda dither KAPALI (RENDER_DITHER 0); son 16-bit dağıtım render'ında TPDF dither açılır.",
            "    |TEMPO HARİTASI: <TEMPOENVEX> alanı Kural 31 ivme/rubato eğrileri için hazırdır.",
        ]
    )

    rpp = f'''<REAPER_PROJECT 0.1 "7.86/win64" 1732510000
  <NOTES 0 2
{notes}
  >
  RIPPLE 0
  GROUPOVERRIDE 0 0 0
  AUTOXFADE 129
  ENVATTACH 3
  MIXERUIFLAGS 11 48
  PEAKGAIN 1
  FEEDBACK 0
  PANLAW 1
  PROJOFFS 0 0 0
  MAXPROJLEN 0 600
  GRID 3199 8 1 8 1 0 0 0
  TIMEMODE 1 5 -1 30 0 0 -1
  PANMODE 3
  CURSOR 0
  ZOOM 100 0 0
  VZOOMEX 6 0
  LOOP 0
  RECORD_PATH "" ""
  RENDER_FILE ""
  RENDER_PATTERN "$project"
  RENDER_FMT 0 2 {sr}
  RENDER_1X 0
  RENDER_RANGE 1 0 0 18 1000
  RENDER_RESAMPLE 3 0 1
  RENDER_ADDTOPROJ 0
  RENDER_STEMS 0
  RENDER_DITHER 0
  TIMELOCKMODE 1
  TEMPOENVLOCKMODE 1
  ITEMMIX 1
  SAMPLERATE {sr} 0 0
  <RENDER_CFG
    ZXZhdwAQAAAA
  >
  TEMPO {bpm:.4f} {time_sig[0]} {time_sig[1]}
  PLAYRATE 1 0 0.25 4
  MASTERAUTOMODE 0
  MASTER_NCH 2 2
  MASTER_VOLUME 1.000000 0 -1 -1 1
  MASTER_PANMODE 3
  MASTER_FX 1
  MASTER_SEL 0
  <MASTERFXLIST
    WNDRECT 0 0 0 0
    SHOW 0
    LASTSEL 0
    DOCKED 0
    BYPASS 0 0 0
    <JS utility/KanakaMSEncoder1 ""
      - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    >
    WAK 0 0
{master_ms_eq}
    WAK 0 0
    <JS utility/KanakaMS5 ""
      0 0 0 - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    >
    WAK 0 0
{REACOMP_GLUE_VST.replace("      ", "    ")}
    WAK 0 0
{REALIMIT_M1DB_VST.replace("      ", "    ")}
    WAK 0 0
  >
{chr(10).join(markers)}
  <TEMPOENVEX
    EGUID {deterministic_guid("TEMPOENVEX")}
    ACT 1 -1
    VIS 1 0 1
    LANEHEIGHT 0 0
    ARM 0
    DEFSHAPE 1 -1 -1
    PT 0.000000 {bpm:.6f} 1
  >
{chr(10).join(tracks)}
>
'''
    return rpp


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--bpm", type=float, default=92.0)
    ap.add_argument("--sr", type=int, default=44100)
    a = ap.parse_args()
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    text = build_base_rpp(bpm=a.bpm, sr=a.sr)
    out.write_text(text, encoding="utf-8")
    print(f"Sabit RPP şablonu yazıldı: {out} ({len(text)} bayt, BPM={a.bpm}, SR={a.sr})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
