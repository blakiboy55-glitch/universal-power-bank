#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Universal Smart Power Bank Module — KiCad 8 schematic source generator.

Single source of the KiCad-native schematic.  It writes

    Universal-Power-Bank/03-Editable-Source/KiCad/
        UPB-PowerBank.kicad_pro      project (sheet list, ERC settings)
        UPB-PowerBank.kicad_sch      root sheet with the 9 hierarchical sheets
        UPB-SCH-101.kicad_sch        input power path
        UPB-SCH-201..203.kicad_sch    USB-C channels 1..3
        UPB-SCH-301..303.kicad_sch    USB-A channels 1..3
        UPB-SCH-401.kicad_sch         MCU / OLED / USB data
        UPB-SCH-501.kicad_sch         battery-pack BMS interface
        UPB-PowerBank.kicad_sym       symbol library
        sym-lib-table

Pin numbers and pin names come from the official datasheets collected in
Universal-Power-Bank/05-Datasheets and tabulated in
docs/10-kicad-pin-tables.md.  HUSB382 pin numbers are not published by
Hynetek, so the pin *names* are used as pin numbers and marked provisional.

Run:  python3 tools/kicad/gen.py
"""

from __future__ import annotations

import json
import math
import os
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUTDIR = os.path.join(ROOT, "Universal-Power-Bank", "03-Editable-Source", "KiCad")

PROJECT = "UPB-PowerBank"
REV = "1.0"
DATE = "2026-12-22"
NS = uuid.UUID("3f6a0f57-2a7a-4d3e-9c02-6a1f4d2b8e11")
ROOT_UUID = str(uuid.uuid5(NS, "root"))

GRID = 2.54
PIN_LEN = 2.54
STUB = 2.54
MARGIN = 17.78
BOTTOM = 43.18

DIRS = {0: (1, 0), 180: (-1, 0), 90: (0, -1), 270: (0, 1)}
# label rotation for an un-rotated symbol pin whose angle is the key
LABEL_ROT = {0: 180, 180: 0, 270: 90, 90: 270}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def uid(*parts):
    return str(uuid.uuid5(NS, "|".join(str(p) for p in parts)))


def num(v):
    v = round(float(v), 4)
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return ("%.4f" % v).rstrip("0").rstrip(".")


def esc(text):
    return str(text).replace("\\", "\\\\").replace('"', '\\"')


def P(n, name, x, y, a, l=PIN_LEN, t="passive"):
    return {"n": str(n), "name": name, "x": x, "y": y, "a": a, "l": l, "t": t}


# --------------------------------------------------------------------------
# symbol library
# --------------------------------------------------------------------------
class Library:
    def __init__(self):
        self.symbols = {}

    def add(self, spec):
        self.symbols[spec["name"]] = spec
        return spec


def add_box(lib, name, left, right, ref="U", desc="", ds="", power=False):
    """Add a rectangular box symbol with pins on the left and right sides."""
    nrows = max(len(left), len(right), 1)
    h = (nrows - 1) * GRID + 2 * GRID
    names = [p[1] for p in list(left) + list(right)] or ["1"]
    w = max(4 * GRID, 2 * (max(len(n) for n in names) * 1.1 + 1.6))
    w = GRID * math.ceil(w / GRID)
    pins = []
    top = (nrows - 1) * GRID / 2.0
    for i, (pn, nm) in enumerate(left):
        pins.append(P(pn, nm, -w / 2 - PIN_LEN, top - i * GRID, 0))
    for i, (pn, nm) in enumerate(right):
        pins.append(P(pn, nm, w / 2 + PIN_LEN, top - i * GRID, 180))
    gfx = [
        "(rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type default)) (fill (type background)))"
        % (num(-w / 2), num(h / 2), num(w / 2), num(-h / 2))
    ]
    lib.add({
        "name": name, "ref": ref, "w": w, "h": h, "pins": pins, "gfx": gfx,
        "hide_numbers": False, "hide_names": False, "offset": 0.508,
        "desc": desc, "ds": ds, "power": power, "mech": "box",
    })


def std_symbols(lib):
    """Two-pin passive symbols (vertical geometry, rotated 90 deg in schematic)."""
    two_v = [P("1", "~", 0, 3.81, 270, 1.27), P("2", "~", 0, -3.81, 90, 1.27)]
    std = lambda n: ("(polyline (pts (xy %s %s) (xy %s %s)) (stroke (width 0.254) (type default)) (fill (type none)))" % n)

    lib.add({"name": "R", "ref": "R", "w": 2.032, "h": 5.08, "pins": two_v,
             "gfx": ["(rectangle (start -1.016 -2.54) (end 1.016 2.54) (stroke (width 0.254) (type default)) (fill (type none)))"],
             "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "Resistor", "ds": "~", "power": False, "mech": "v"})
    lib.add({"name": "C", "ref": "C", "w": 4.064, "h": 3.048, "pins": two_v,
             "gfx": [
                 "(polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none)))",
                 "(polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))",
             ],
             "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "Capacitor", "ds": "~", "power": False, "mech": "v"})
    lib.add({"name": "CP", "ref": "C", "w": 4.064, "h": 3.048, "pins": two_v,
             "gfx": [
                 "(polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none)))",
                 "(polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))",
                 "(polyline (pts (xy -1.778 1.778) (xy -0.762 1.778)) (stroke (width 0.2032) (type default)) (fill (type none)))",
                 "(polyline (pts (xy -1.27 2.286) (xy -1.27 1.27)) (stroke (width 0.2032) (type default)) (fill (type none)))",
             ],
             "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "Polarised capacitor", "ds": "~", "power": False, "mech": "v"})
    lib.add({"name": "L", "ref": "L", "w": 2.032, "h": 5.08, "pins": two_v,
             "gfx": [
                 "(arc (start 0 -2.54) (mid 0.6323 -1.905) (end 0 -1.27) (stroke (width 0.254) (type default)) (fill (type none)))",
                 "(arc (start 0 -1.27) (mid 0.6323 -0.635) (end 0 0) (stroke (width 0.254) (type default)) (fill (type none)))",
                 "(arc (start 0 0) (mid 0.6323 0.635) (end 0 1.27) (stroke (width 0.254) (type default)) (fill (type none)))",
                 "(arc (start 0 1.27) (mid 0.6323 1.905) (end 0 2.54) (stroke (width 0.254) (type default)) (fill (type none)))",
             ],
             "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "Inductor", "ds": "~", "power": False, "mech": "v"})

    dio = [
        "(polyline (pts (xy -1.27 -0.762) (xy 1.27 -0.762) (xy 0 0.762) (xy -1.27 -0.762)) (stroke (width 0.254) (type default)) (fill (type none)))",
        "(polyline (pts (xy -1.27 0.762) (xy 1.27 0.762)) (stroke (width 0.254) (type default)) (fill (type none)))",
    ]
    lib.add({"name": "D", "ref": "D", "w": 2.032, "h": 5.08, "pins": two_v,
             "gfx": dio, "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "Diode", "ds": "~", "power": False, "mech": "v"})
    lib.add({"name": "DZ", "ref": "D", "w": 2.032, "h": 5.08, "pins": two_v,
             "gfx": [
                 "(polyline (pts (xy -1.27 -0.762) (xy 1.27 -0.762) (xy 0 0.762) (xy -1.27 -0.762)) (stroke (width 0.254) (type default)) (fill (type none)))",
                 "(polyline (pts (xy -1.778 1.016) (xy -1.27 0.762) (xy 1.27 0.762) (xy 1.778 0.508)) (stroke (width 0.254) (type default)) (fill (type none)))",
             ],
             "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "Zener diode", "ds": "~", "power": False, "mech": "v"})
    lib.add({"name": "TVS_CLAMP", "ref": "D", "w": 2.032, "h": 5.08, "pins": two_v,
             "gfx": [
                 "(polyline (pts (xy -1.27 1.016) (xy 1.27 1.016) (xy 0 0) (xy -1.27 1.016)) (stroke (width 0.254) (type default)) (fill (type none)))",
                 "(polyline (pts (xy -1.27 -1.016) (xy 1.27 -1.016) (xy 0 0) (xy -1.27 -1.016)) (stroke (width 0.254) (type default)) (fill (type none)))",
                 "(polyline (pts (xy -1.27 0) (xy 1.27 0)) (stroke (width 0.254) (type default)) (fill (type none)))",
             ],
             "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "TVS diode", "ds": "~", "power": False, "mech": "v"})
    lib.add({"name": "LED", "ref": "D", "w": 3.048, "h": 5.08, "pins": two_v,
             "gfx": dio + [
                 "(polyline (pts (xy 0.762 -1.016) (xy 1.778 -2.032)) (stroke (width 0.2032) (type default)) (fill (type none)))",
                 "(polyline (pts (xy 1.778 -2.032) (xy 1.27 -1.905) (xy 1.651 -1.524) (xy 1.778 -2.032)) (stroke (width 0.2032) (type default)) (fill (type none)))",
             ],
             "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "LED", "ds": "~", "power": False, "mech": "v"})
    lib.add({"name": "FUSE", "ref": "F", "w": 2.032, "h": 5.08, "pins": two_v,
             "gfx": [
                 "(rectangle (start -1.016 -2.54) (end 1.016 2.54) (stroke (width 0.254) (type default)) (fill (type none)))",
                 "(polyline (pts (xy 0 2.54) (xy 0 -2.54)) (stroke (width 0.254) (type default)) (fill (type none)))",
             ],
             "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "Fuse", "ds": "~", "power": False, "mech": "v"})
    lib.add({"name": "NTC", "ref": "TH", "w": 2.032, "h": 5.08, "pins": two_v,
             "gfx": [
                 "(rectangle (start -1.016 -2.54) (end 1.016 2.54) (stroke (width 0.254) (type default)) (fill (type none)))",
                 "(polyline (pts (xy -1.27 1.778) (xy -0.254 1.27) (xy 0.254 0.762) (xy 1.27 0.254)) (stroke (width 0.2032) (type default)) (fill (type none)))",
                 "(polyline (pts (xy 0 2.54) (xy -1.27 1.778)) (stroke (width 0.2032) (type default)) (fill (type none)))",
                 "(polyline (pts (xy 0 -2.54) (xy 1.27 0.254)) (stroke (width 0.2032) (type default)) (fill (type none)))",
             ],
             "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "Thermistor (NTC)", "ds": "~", "power": False, "mech": "v"})
    lib.add({"name": "FB", "ref": "FB", "w": 2.032, "h": 5.08, "pins": two_v,
             "gfx": [
                 "(rectangle (start -1.016 -2.54) (end 1.016 2.54) (stroke (width 0.254) (type default)) (fill (type none)))",
                 "(polyline (pts (xy -1.016 -1.27) (xy 1.016 -0.635) (xy -1.016 0) (xy 1.016 0.635) (xy -1.016 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))",
             ],
             "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "Ferrite bead", "ds": "~", "power": False, "mech": "v"})
    lib.add({"name": "CRYSTAL", "ref": "Y", "w": 2.032, "h": 5.08, "pins": two_v,
             "gfx": [
                 "(rectangle (start -1.016 -2.032) (end 1.016 2.032) (stroke (width 0.254) (type default)) (fill (type none)))",
                 "(polyline (pts (xy -1.778 -1.524) (xy -1.778 1.524)) (stroke (width 0.254) (type default)) (fill (type none)))",
                 "(polyline (pts (xy 1.778 -1.524) (xy 1.778 1.524)) (stroke (width 0.254) (type default)) (fill (type none)))",
             ],
             "hide_numbers": True, "hide_names": True, "offset": 0.0,
             "desc": "Crystal", "ds": "~", "power": False, "mech": "v"})

    # N-channel MOSFET, G left / D top / S bottom
    lib.add({
        "name": "Q_NMOS", "ref": "Q", "w": 3.048, "h": 4.064,
        "pins": [P("1", "G", -5.08, 0, 0, 2.54),
                 P("2", "D", 2.54, 5.08, 270, 2.54),
                 P("3", "S", 2.54, -5.08, 90, 2.54)],
        "gfx": [
            "(polyline (pts (xy -2.54 -2.54) (xy -2.54 2.54)) (stroke (width 0.254) (type default)) (fill (type none)))",
            "(polyline (pts (xy -1.27 -3.048) (xy -1.27 3.048)) (stroke (width 0.508) (type default)) (fill (type none)))",
            "(polyline (pts (xy -1.27 2.032) (xy 2.54 2.032)) (stroke (width 0.254) (type default)) (fill (type none)))",
            "(polyline (pts (xy -1.27 -2.032) (xy 2.54 -2.032)) (stroke (width 0.254) (type default)) (fill (type none)))",
            "(polyline (pts (xy -1.27 0) (xy 2.54 0)) (stroke (width 0.254) (type default)) (fill (type none)))",
        ],
        "hide_numbers": False, "hide_names": True, "offset": 0.254,
        "desc": "N-channel MOSFET", "ds": "~", "power": False, "mech": "box",
    })


# --------------------------------------------------------------------------
# parts and sheets
# --------------------------------------------------------------------------
class Part:
    def __init__(self, sym, ref, value, nets, footprint="", datasheet="", desc="", dnp=False):
        self.sym = sym
        self.ref = ref
        self.value = value
        self.nets = dict(nets)
        self.footprint = footprint
        self.datasheet = datasheet
        self.desc = desc
        self.dnp = dnp


class Sheet:
    def __init__(self, number, title, paper="A3"):
        self.number = number
        self.file = "UPB-SCH-%s.kicad_sch" % number
        self.name = "UPB-SCH-%s" % number
        self.title = title
        self.paper = paper
        self.uuid = uid("sheet", number)
        self.parts = []
        self.notes = []

    def add(self, *parts):
        self.parts.extend(parts)
        return self

    def note(self, *lines):
        self.notes.extend(lines)
        return self


# --------------------------------------------------------------------------
# geometry
# --------------------------------------------------------------------------
def pin_xy(pin, px, py, rot):
    lx, ly = pin["x"], pin["y"]
    if rot == 90:
        lx, ly = -ly, lx
    return px + lx, py - ly


def geometry(part, symb, px, py):
    """Return (pins, wires, bbox) for a part anchored at (px, py)."""
    rot = 90 if symb.get("mech") == "v" else 0
    w, h = symb["w"], symb["h"]
    if rot == 90:
        bx0, bx1 = px - h / 2, px + h / 2
        by0, by1 = py - w / 2, py + w / 2
    else:
        bx0, bx1 = px - w / 2, px + w / 2
        by0, by1 = py - h / 2, py + h / 2
    xs = [bx0, bx1]
    ys = [by0, by1]
    out_pins = []
    wires = []
    for p in symb["pins"]:
        sx, sy = pin_xy(p, px, py, rot)
        xs.append(sx)
        ys.append(sy)
        net = part.nets.get(p["n"])
        item = {"n": p["n"], "x": sx, "y": sy, "net": net, "wire": None, "rot": None}
        if net is not None:
            lrot = (LABEL_ROT[p["a"]] + rot) % 360
            dx, dy = DIRS[lrot]
            ex, ey = sx + dx * STUB, sy + dy * STUB
            item["wire"] = ((sx, sy), (ex, ey))
            item["rot"] = lrot
            item["lx"], item["ly"] = ex, ey
            wires.append(item["wire"])
            ln = len(net) * 1.15 + 3.0
            if lrot == 0:
                xs.append(ex + ln)
            elif lrot == 180:
                xs.append(ex - ln)
            elif lrot == 90:
                ys.append(ey - ln)
            else:
                ys.append(ey + ln)
            xs.append(ex)
            ys.append(ey)
        out_pins.append(item)
    return out_pins, wires, (min(xs), min(ys), max(xs), max(ys))


def place(sheet, lib, page_w, page_h, top):
    """Sequential packer.  Symbol anchors are snapped to the 1.27 mm grid so
    every pin endpoint, wire end and label sits on the connection grid."""
    cx, cy = MARGIN, top
    row_bottom = top
    placed = []
    for part in sheet.parts:
        symb = lib.symbols[part.sym]
        _p, _w, bbox = geometry(part, symb, 0.0, 0.0)
        w = bbox[2] - bbox[0]
        if cx + w > page_w - MARGIN and cx > MARGIN + 0.01:
            cx = MARGIN
            cy = row_bottom + 10.16
            row_bottom = cy
        px = round((cx - bbox[0]) / 1.27) * 1.27
        py = round((cy - bbox[1]) / 1.27) * 1.27
        pins, wires, bb = geometry(part, symb, px, py)
        placed.append((part, px, py, pins, wires, bb))
        cx = bb[2] + 10.16
        row_bottom = max(row_bottom, bb[3])
    overflow = row_bottom > (page_h - BOTTOM)
    return placed, overflow, row_bottom


# --------------------------------------------------------------------------
# emitters
# --------------------------------------------------------------------------
def emit_lib_symbol(spec, prefix):
    nm = "%s:%s" % (prefix, spec["name"]) if prefix else spec["name"]
    u = spec["name"]
    s = ['(symbol "%s"' % esc(nm)]
    if spec.get("power"):
        s.append("  (power)")
    if spec.get("hide_numbers"):
        s.append("  (pin_numbers hide)")
    if spec.get("hide_names"):
        s.append("  (pin_names (offset %s) hide)" % num(spec.get("offset", 0.0)))
    else:
        s.append("  (pin_names (offset %s))" % num(spec.get("offset", 0.254)))
    s.append("  (exclude_from_sim no)")
    s.append("  (in_bom yes)")
    s.append("  (on_board yes)")
    s.append('  (property "Reference" "%s" (at 0 0 0) (effects (font (size 1.27 1.27))))' % esc(spec["ref"]))
    s.append('  (property "Value" "%s" (at 0 0 0) (effects (font (size 1.27 1.27))))' % esc(spec["name"]))
    s.append('  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    s.append('  (property "Datasheet" "%s" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))' % esc(spec.get("ds", "~")))
    s.append('  (property "Description" "%s" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))' % esc(spec.get("desc", "")))
    s.append('  (symbol "%s_0_1"' % esc(u))
    for g in spec["gfx"]:
        s.append("    " + g)
    s.append("  )")
    s.append('  (symbol "%s_1_1"' % esc(u))
    for p in spec["pins"]:
        s.append("    (pin %s line (at %s %s %s) (length %s) (name \"%s\" (effects (font (size 1.27 1.27)))) (number \"%s\" (effects (font (size 1.27 1.27)))))"
                 % (p["t"], num(p["x"]), num(p["y"]), p["a"], num(p["l"]), esc(p["name"]), esc(p["n"])))
    s.append("  )")
    s.append(")")
    return "\n".join(s)


def emit_kicad_sym(lib):
    s = ["(kicad_symbol_lib", "  (version 20231120)", '  (generator "upb_kicad_gen")',
         '  (generator_version "1.0")']
    for key in sorted(lib.symbols):
        s.append("\n".join("  " + ln for ln in emit_lib_symbol(lib.symbols[key], None).split("\n")))
    s.append(")")
    return "\n".join(s) + "\n"


def sheet_instances_block(page):
    return '(sheet_instances\n\t\t(path "/"\n\t\t\t(page "%s")\n\t\t)\n\t)' % page


EN_TITLES = {
    "101": "UPB-SCH-101 Input Power Path & Protection",
    "201": "UPB-SCH-201 USB-C Channel 1 (BQ25756 + TPS25751D + USB-C)",
    "202": "UPB-SCH-202 USB-C Channel 2 (BQ25756 + TPS25751D + USB-C)",
    "203": "UPB-SCH-203 USB-C Channel 3 (BQ25756 + TPS25751D + USB-C)",
    "301": "UPB-SCH-301 USB-A Channel 1 (TPS55288 + HUSB382 + USB-A 5A)",
    "302": "UPB-SCH-302 USB-A Channel 2 (TPS55288 + HUSB382 + USB-A 5A)",
    "303": "UPB-SCH-303 USB-A Channel 3 (TPS55288 + HUSB382 + USB-A 5A)",
    "401": "UPB-SCH-401 MCU / OLED / USB7206C Data",
    "501": "UPB-SCH-501 Battery-pack BMS Interface (BQ76952)",
}

FONT_FACE = "DejaVu Sans"

EN_NOTES = {
    "101": [
        "Battery pack: 1S-7S Li-ion/Li-Po, 1S-8S LiFePO4, 3.2-30 V (DEC-037).",
        "J101 XT90 -> F101 40 A fuse -> D101 SMBJ33A TVS -> Q101/Q102 back-to-back FETs (gate bias R101/R102/D102).",
        "Q101/Q102 = SiR880BDP-T1-RE3, 80 V / 70.6 A (Tc) - TI PMP41062 BOM item 40.",
        "R103/R104/D103: VBAT_PACK / 11 -> ADC_VBAT (2.73 V at 30 V).",
        "DEC-059: R101 top tied to VBAT_IN (drain side) so the gate stays off on reverse polarity.",
        "No charger on this sheet (DEC-044); future charging documented only (DEC-045).",
    ],
    "201": [
        "U210 BQ25756 (36-pin + pad 37, TI SLUSEN5A): Q211-Q214 SiR880BDP-T1-RE3; L2101 10 uH; R2101 2 mOhm; R2102 5 mOhm.",
        "U211 TPS25751D (38-pin, TI SLVSH93A Table 5-1): VBUS_IN/DRAIN -> VBUS_F; PPHV -> CH1_PPHV.",
        "U212 CAT24C512 EEPROM (0x50) on the TPS25751D I2Cc bus; BQ25756 on the same bus (CH1_I2C_SCL/SDA).",
        "Settings from TI PMP41062 BOM (docs/08): ICHG 2.49 kOhm, ILIM 5.23 kOhm, FSW 30.1 kOhm, FB 1.00 MOhm / 55 kOhm.",
        "CH1_SS_*_B nets = USB-C flip orientation (OPEN-026); the orientation mux is not selected yet.",
        "1S: one BQ25756 per USB-C channel; 20 A limit -> about 55-60 W at 3.2 V, derated (DEC-059).",
    ],
    "301": [
        "U310 TPS55288 (26-pin, TI SLVSF01B): buck-side HS/LS FETs Q311/Q312; boost leg integrated; SW2/BOOT2.",
        "U311 HUSB382: pin numbers are not published by Hynetek - pin names are used as pin numbers (provisional, docs/10).",
        "Output: VBUS -> R3101 10 mOhm sense -> J311 USB-A; ISP/ISN and CSPA/CSNA Kelvin across the same shunt.",
        "VIN (pin 3) = VBAT_PACK; EN/UVLO divider R3109/R3110; FSW, MODE, CDC, ILIM, COMP values per datasheet (OPEN-027).",
        "HUSB382 DPA/DMA -> CH1_A_DP/DN; USB 2.0 data (hub) shares the same lines - OPEN-022 still open.",
    ],
    "401": [
        "U401 ESP32-S3 (QFN56, 57 pins, Espressif v2.2): I2C control, ADC, GPIO, USB D+/D-; not the 10 Gbps data path.",
        "U402 USB7206C (100-pin VQFN, Microchip DS00003850A): UP -> CH1; DS1 -> CH2; DS2 -> CH3; DS3-DS5 and port 6 unused (DP -> 3.3 V, DM -> 10 kOhm pull-up).",
        "USB-C SS lanes: CHn_SS_TXDP/TXDM hub DS TX; CHn_SS_RXDP/RXDM hub DS RX; *_B nets OPEN-026 (mux).",
        "USB-C data topology OPEN-021: FlexConnect lets any USB-C port take the host role (DEC-061).",
        "OLED J401: 1.3-inch 128x64, SSD1306/SH1106, 3.3 V, I2C 0x3C/0x3D (DEC-042).",
        "VCORE rail drawn with capacitors only; VCORE source (internal regulator or external) to be confirmed from the datasheet (OPEN-028).",
        "SPI flash not selected yet - SPI strap resistors set (CFG_NON_REM 200 kOhm pull-down, CFG_BC_EN 10 kOhm pull-down).",
    ],
    "501": [
        "BQ76952 is inside the battery pack (DEC-049): U501 is drawn here as a reference, not on the module PCB.",
        "BQ76952 48-pin TQFP (TI SLUSE13B): VC0-VC16 per cell; SRP/SRN Kelvin; SCL/SDA/ALERT -> J501.",
        "J501: 1 GND, 2 BMS_SCL, 3 BMS_SDA, 4 BMS_ALERT, 5 BMS_REG3V3, 6 PACK_NTC.",
        "R502/R503 3.3 kOhm I2C pull-ups to BMS_REG3V3; R504 10 kOhm ALERT pull-up; C502 BMS_REG3V3 capacitor.",
        "Module-side NTC: TH501 103AT + R501 10 kOhm (+3V3) + C501; PACK_NTC net.",
        "BMS_REG18 (pin 24) capacitor 2.2 uF; CP1 (pin 46) capacitor 1 uF to BAT (pin 47).",
    ],
}


def emit_sheet(sheet, lib, page_index):
    page_w, page_h = {"A3": (420.0, 297.0), "A2": (594.0, 420.0)}[sheet.paper]
    top = 22.86 + 3.6 * len(sheet.notes) + 5.08
    placed, overflow, used_h = place(sheet, lib, page_w, page_h, top)
    used = []
    for part, _px, _py, _pins, _w, _bb in placed:
        if part.sym not in used:
            used.append(part.sym)

    t = []
    t.append("(kicad_sch")
    t.append("\t(version 20231120)")
    t.append('\t(generator "upb_kicad_gen")')
    t.append('\t(generator_version "1.0")')
    t.append('\t(uuid "%s")' % sheet.uuid)
    t.append('\t(paper "%s")' % sheet.paper)
    t.append("\t(title_block")
    t.append('\t\t(title "%s")' % esc(EN_TITLES.get(sheet.number, sheet.title)))
    t.append('\t\t(date "%s")' % DATE)
    t.append('\t\t(rev "%s")' % REV)
    t.append('\t\t(company "Universal Smart Power Bank Module")')
    t.append('\t\t(comment 1 "UPB-SCH-%s / %s")' % (sheet.number, esc(EN_TITLES.get(sheet.number, ""))))
    t.append("\t)")
    t.append("\t(lib_symbols")
    for sym in sorted(used):
        t.append("\n".join("\t\t" + ln for ln in emit_lib_symbol(lib.symbols[sym], "UPB").split("\n")))
    t.append("\t)")

    # title text and notes
    t.append('\t(text "%s"' % esc(EN_TITLES.get(sheet.number, sheet.title)))
    t.append("\t\t(exclude_from_sim no)")
    t.append("\t\t(at 20.32 14.0 0)")
    t.append('\t\t(effects (font (face "%s") (size 3.5 3.5) (thickness 0.6) bold) (justify left bottom))' % FONT_FACE)
    t.append('\t\t(uuid "%s")' % uid("txt", "title", sheet.number))
    t.append("\t)")
    y = 20.32
    lines = EN_NOTES.get(sheet.number, sheet.notes)
    if sheet.number in ("202", "203"):
        ck = "CH" + sheet.number[2]
        lines = [ln.replace("CH1", ck) for ln in lines]
    if sheet.number in ("302", "303"):
        ck = "CH" + sheet.number[2] + "_A"
        lines = [ln.replace("CH1_A", ck) for ln in lines]
    for i, line in enumerate(lines):
        t.append('\t(text "%s"' % esc(line))
        t.append("\t\t(exclude_from_sim no)")
        t.append("\t\t(at 20.32 %s 0)" % num(y))
        t.append('\t\t(effects (font (face "%s") (size 1.5 1.5)) (justify left bottom))' % FONT_FACE)
        t.append('\t\t(uuid "%s")' % uid("txt", sheet.number, i))
        t.append("\t)")
        y += 3.4

    n_wire = 0
    n_label = 0
    n_nc = 0
    for part, px, py, pins, _wires, _bb in placed:
        symb = lib.symbols[part.sym]
        rot = 90 if symb.get("mech") == "v" else 0
        t.append("\t(symbol")
        t.append('\t\t(lib_id "UPB:%s")' % esc(symb["name"]))
        t.append("\t\t(at %s %s %s)" % (num(px), num(py), rot))
        t.append("\t\t(unit 1)")
        t.append("\t\t(exclude_from_sim no)")
        t.append("\t\t(in_bom %s)" % ("no" if symb.get("in_bom") is False else "yes"))
        t.append("\t\t(on_board yes)")
        t.append("\t\t(dnp %s)" % ("yes" if part.dnp else "no"))
        t.append('\t\t(uuid "%s")' % uid("sym", sheet.number, part.ref))
        refy = py - (symb["h"] / 2 + 1.8) if rot != 90 else py - (symb["w"] / 2 + 1.8)
        t.append('\t\t(property "Reference" "%s"' % esc(part.ref))
        t.append("\t\t\t(at %s %s 0)" % (num(px), num(refy)))
        t.append("\t\t\t(effects (font (size 1.27 1.27)))")
        t.append("\t\t)")
        valy = py + (symb["h"] / 2 + 2.2) if rot != 90 else py + (symb["w"] / 2 + 2.2)
        t.append('\t\t(property "Value" "%s"' % esc(part.value))
        t.append("\t\t\t(at %s %s 0)" % (num(px), num(valy)))
        t.append("\t\t\t(effects (font (size 1.27 1.27)))")
        t.append("\t\t)")
        for key, val, hidden in (
            ("Footprint", part.footprint, True),
            ("Datasheet", part.datasheet, True),
            ("Description", part.desc, True),
        ):
            t.append('\t\t(property "%s" "%s"' % (key, esc(val)))
            t.append("\t\t\t(at %s %s 0)" % (num(px), num(valy + 2.54)))
            t.append("\t\t\t(effects (font (size 1.27 1.27))%s)" % (" (hide yes)" if hidden else ""))
            t.append("\t\t)")
        for p in symb["pins"]:
            t.append('\t\t(pin "%s"' % esc(p["n"]))
            t.append('\t\t\t(uuid "%s")' % uid("pin", sheet.number, part.ref, p["n"]))
            t.append("\t\t)")
        t.append("\t\t(instances")
        t.append('\t\t\t(project "%s"' % PROJECT)
        t.append('\t\t\t\t(path "/%s/%s"' % (ROOT_UUID, sheet.uuid))
        t.append('\t\t\t\t\t(reference "%s")' % esc(part.ref))
        t.append("\t\t\t\t\t(unit 1)")
        t.append("\t\t\t\t)")
        t.append("\t\t\t)")
        t.append("\t\t)")
        t.append("\t)")

    for part, px, py, pins, wires, _bb in placed:
        for (a, b) in wires:
            t.append("\t(wire")
            t.append("\t\t(pts (xy %s %s) (xy %s %s))" % (num(a[0]), num(a[1]), num(b[0]), num(b[1])))
            t.append("\t\t(stroke (width 0) (type default))")
            t.append('\t\t(uuid "%s")' % uid("wire", sheet.number, part.ref, a[0], a[1]))
            t.append("\t)")
            n_wire += 1
        for item in pins:
            if item["net"] is None:
                t.append("\t(no_connect (at %s %s) (uuid \"%s\"))"
                         % (num(item["x"]), num(item["y"]),
                            uid("nc", sheet.number, part.ref, item["n"])))
                n_nc += 1
            else:
                rot = item["rot"]
                just = "left" if rot in (0, 90) else "right"
                t.append('\t(global_label "%s" (shape passive)' % esc(item["net"]))
                t.append("\t\t(at %s %s %s)" % (num(item["lx"]), num(item["ly"]), rot))
                t.append("\t\t(effects (font (size 1.27 1.27)) (justify %s))" % just)
                t.append('\t\t(uuid "%s")' % uid("glabel", sheet.number, part.ref, item["n"]))
                t.append('\t\t(property "Intersheetrefs" "${INTERSHEET_REFS}"')
                t.append("\t\t\t(at %s %s 0)" % (num(item["lx"]), num(item["ly"])))
                t.append("\t\t\t(effects (font (size 1.27 1.27)) (justify %s) (hide yes))" % just)
                t.append("\t\t)")
                t.append("\t)")
                n_label += 1

    t.append(")")
    text = "\n".join(t) + "\n"
    stats = dict(parts=len(sheet.parts), wires=n_wire, labels=n_label, nc=n_nc,
                 height=round(used_h, 1), paper=sheet.paper, overflow=overflow)
    return text, stats


def emit_root(sheets):
    t = []
    t.append("(kicad_sch")
    t.append("\t(version 20231120)")
    t.append('\t(generator "upb_kicad_gen")')
    t.append('\t(generator_version "1.0")')
    t.append('\t(uuid "%s")' % ROOT_UUID)
    t.append('\t(paper "A2")')
    t.append("\t(title_block")
    t.append('\t\t(title "Universal Smart Power Bank Module — KiCad schematic set")')
    t.append('\t\t(date "%s")' % DATE)
    t.append('\t\t(rev "%s")' % REV)
    t.append('\t\t(company "Universal Smart Power Bank Module")')
    t.append('\t\t(comment 1 "Root sheet: 9 hierarchical sheets, global nets (see docs/10-kicad-pin-tables.md)")')
    t.append("\t)")
    t.append('\t(text "Universal Smart Power Bank Module"')
    t.append("\t\t(exclude_from_sim no)")
    t.append("\t\t(at 25.4 30.0 0)")
    t.append("\t\t(effects (font (size 5 5) (thickness 0.8) bold) (justify left bottom))")
    t.append('\t\t(uuid "%s")' % uid("txt", "root", "title"))
    t.append("\t)")
    notes = [
        "KiCad 8 schematic root — 9 sheets, global net labels (no hierarchical pins).",
        "Sheet 101 input power path; 201-203 USB-C channels; 301-303 USB-A channels;",
        "401 MCU / OLED / USB7206C data; 501 battery-pack BMS interface.",
        "Sources: docs/10-kicad-pin-tables.md, docs/08-verified-values.md, docs/07-final-selections-2.md.",
    ]
    y = 40.0
    for i, line in enumerate(notes):
        t.append('\t(text "%s"' % esc(line))
        t.append("\t\t(exclude_from_sim no)")
        t.append("\t\t(at 25.4 %s 0)" % num(y))
        t.append("\t\t(effects (font (size 2 2)) (justify left bottom))")
        t.append('\t\t(uuid "%s")' % uid("txt", "root", i))
        t.append("\t)")
        y += 4.2
    x, sy = 25.4, 70.0
    for i, sh in enumerate(sheets):
        t.append("\t(sheet")
        t.append("\t\t(at %s %s)" % (num(x), num(sy)))
        t.append("\t\t(size 76.2 30.48)")
        t.append("\t\t(fields_autoplaced yes)")
        t.append("\t\t(stroke (width 0.1524) (type solid))")
        t.append("\t\t(fill (color 0 0 0 0.0000))")
        t.append('\t\t(uuid "%s")' % sh.uuid)
        t.append('\t\t(property "Sheetname" "%s"' % esc(sh.name))
        t.append("\t\t\t(at %s %s 0)" % (num(x), num(sy - 0.6)))
        t.append("\t\t\t(effects (font (size 1.5 1.5)) (justify left bottom))")
        t.append("\t\t)")
        t.append('\t\t(property "Sheetfile" "%s"' % esc(sh.file))
        t.append("\t\t\t(at %s %s 0)" % (num(x), num(sy + 30.48 + 1.2)))
        t.append("\t\t\t(effects (font (size 1.27 1.27)) (justify left top))")
        t.append("\t\t)")
        t.append("\t\t(instances")
        t.append('\t\t\t(project "%s"' % PROJECT)
        t.append('\t\t\t\t(path "/%s"' % ROOT_UUID)
        t.append('\t\t\t\t\t(page "%s")' % (i + 2))
        t.append("\t\t\t\t)")
        t.append("\t\t\t)")
        t.append("\t\t)")
        t.append("\t)")
        x += 88.9
        if i == 4:
            x = 25.4
            sy += 45.0
    t.append('\t(sheet_instances (path "/" (page "1")))')
    t.append(")")
    return "\n".join(t) + "\n"


def emit_project(sheets):
    sev = {
        "bus_definition_conflict": "error", "bus_entry_needed": "error",
        "bus_label_syntax": "error", "bus_to_bus_conflict": "error",
        "bus_to_net_conflict": "error", "conflicting_netclasses": "error",
        "different_unit_footprint": "error", "different_unit_net": "error",
        "duplicate_reference": "error", "duplicate_sheet_names": "error",
        "endpoint_off_grid": "warning", "extra_units": "error",
        "global_label_dangling": "ignore", "hier_label_mismatch": "error",
        "label_dangling": "warning", "lib_symbol_issues": "warning",
        "missing_bidi_pin": "warning", "missing_input_pin": "warning",
        "missing_power_pin": "error", "missing_unit": "warning",
        "multiple_net_names": "ignore", "net_not_bus_member": "warning",
        "no_connect_connected": "warning", "no_connect_dangling": "warning",
        "pin_not_connected": "error", "pin_not_driven": "warning",
        "pin_to_pin": "warning", "power_pin_not_driven": "warning",
        "similar_labels": "warning", "simulation_model_issue": "ignore",
        "unannotated": "error", "unit_value_mismatch": "error",
        "unresolved_variable": "error", "wire_dangling": "warning",
    }
    pro = {
        "board": {"design_settings": {"rule_severities": {}}, "boards": []},
        "boards": [],
        "cvpcb": {"equivalence_files": []},
        "erc": {"erc_exclusions": [], "meta": {"version": 0}, "pin_map": [],
                "rule_severities": sev},
        "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
        "meta": {"filename": PROJECT + ".kicad_pro", "version": 1},
        "net_settings": {"classes": [], "meta": {"version": 0}},
        "pcbnew": {"last_paths": {}, "page_layout_descr_file": ""},
        "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
        "sheets": [[ROOT_UUID, "Root"]] + [[s.uuid, s.name] for s in sheets],
        "text_variables": {"UPB_REV": REV, "UPB_DATE": DATE},
    }
    return json.dumps(pro, indent=2, ensure_ascii=False) + "\n"


def emit_sym_lib_table():
    return ('(sym_lib_table\n'
            '  (version 7)\n'
            '  (lib (name "UPB")(type "KiCad")(uri "${KIPRJMOD}/UPB-PowerBank.kicad_sym")'
            '(options "")(descr "Universal Smart Power Bank Module symbols"))\n'
            ')\n')


# --------------------------------------------------------------------------
# schematic data — pin tables
# --------------------------------------------------------------------------
BQ25756_L = [("1", "SCL"), ("2", "SDA"), ("3", "INT"), ("4", "STAT1"), ("5", "STAT2"),
             ("6", "PG"), ("7", "CE"), ("8", "TS"), ("9", "ICHG"), ("10", "ILIM_HIZ"),
             ("11", "FBG"), ("12", "FB"), ("13", "SRN"), ("14", "SRP"), ("15", "NC"),
             ("16", "NC"), ("17", "PGND"), ("18", "SW2")]
BQ25756_R = [("19", "HIDRV2"), ("20", "BTST2"), ("21", "LODRV2"), ("22", "PGND"),
             ("23", "DRV_SUP"), ("24", "REGN"), ("25", "LODRV1"), ("26", "BTST1"),
             ("27", "HIDRV1"), ("28", "SW1"), ("29", "ACN"), ("30", "ACP"), ("31", "NC"),
             ("32", "VAC"), ("33", "VAC"), ("34", "ACUV"), ("35", "ACOV"),
             ("36", "FSW_SYNC"), ("37", "PAD")]

TPS25751D_L = [("1", "LDO_3V3"), ("2", "ADCIN1"), ("3", "ADCIN2"), ("4", "LDO_1V5"),
               ("5", "GPIO0"), ("6", "GPIO1"), ("7", "GPIO2"), ("8", "I2Ct_SDA"),
               ("9", "I2Ct_SCL"), ("10", "I2Ct_IRQ"), ("11", "GND"), ("12", "GND"),
               ("13", "GPIO11"), ("14", "GND"), ("15", "DRAIN"), ("16", "I2Cc_SDA"),
               ("17", "I2Cc_SCL"), ("18", "I2Cc_IRQ"), ("19", "GPIO3")]
TPS25751D_R = [("20", "PPHV"), ("21", "PPHV"), ("22", "PPHV"), ("23", "VBUS_IN"),
               ("24", "VBUS_IN"), ("25", "VBUS_IN"), ("26", "GPIO4/USB_P"),
               ("27", "GPIO5/USB_N"), ("28", "CC1"), ("29", "CC2"), ("30", "DRAIN"),
               ("31", "GND"), ("32", "VBUS"), ("33", "VBUS"), ("34", "PP5V"),
               ("35", "PP5V"), ("36", "GPIO7"), ("37", "GPIO6"), ("38", "VIN_3V3")]

TPS55288_L = [("1", "DR1L"), ("2", "DR1H"), ("3", "VIN"), ("4", "EN/UVLO"), ("5", "SCL"),
              ("6", "SDA"), ("7", "DITH/SYNC"), ("8", "FSW"), ("9", "PGND"),
              ("10", "AGND"), ("11", "VOUT"), ("12", "ISP"), ("13", "ISN")]
TPS55288_R = [("14", "FB/INT"), ("15", "MODE"), ("16", "CDC"), ("17", "ILIM"),
              ("18", "COMP"), ("19", "VCC"), ("20", "BOOT2"), ("21", "SW2"),
              ("22", "BOOT1"), ("23", "SW1"), ("24", "PGND"), ("25", "SW2"),
              ("26", "VOUT")]

BQ76952_L = [("1", "VC15"), ("2", "VC14"), ("3", "VC13"), ("4", "VC12"), ("5", "VC11"),
             ("6", "VC10"), ("7", "VC9"), ("8", "VC8"), ("9", "VC7"), ("10", "VC6"),
             ("11", "VC5"), ("12", "VC4"), ("13", "VC3"), ("14", "VC2"), ("15", "VC1"),
             ("16", "VC0"), ("17", "VSS"), ("18", "SRP"), ("19", "NC"), ("20", "SRN"),
             ("21", "TS1"), ("22", "TS2"), ("23", "TS3"), ("24", "REG18")]
BQ76952_R = [("25", "ALERT"), ("26", "SCL"), ("27", "SDA"), ("28", "HDQ"), ("29", "CFETOFF"),
             ("30", "DFETOFF"), ("31", "DCHG"), ("32", "DDSG"), ("33", "RST_SHUT"),
             ("34", "REG2"), ("35", "REG1"), ("36", "REGIN"), ("37", "BREG"), ("38", "FUSE"),
             ("39", "PDSG"), ("40", "PCHG"), ("41", "LD"), ("42", "PACK"), ("43", "DSG"),
             ("44", "NC"), ("45", "CHG"), ("46", "CP1"), ("47", "BAT"), ("48", "VC16")]

ESP32S3_L = [("1", "LNA_IN"), ("2", "VDD3P3"), ("3", "VDD3P3"), ("4", "CHIP_PU"),
             ("5", "GPIO0"), ("6", "GPIO1"), ("7", "GPIO2"), ("8", "GPIO3"), ("9", "GPIO4"),
             ("10", "GPIO5"), ("11", "GPIO6"), ("12", "GPIO7"), ("13", "GPIO8"),
             ("14", "GPIO9"), ("15", "GPIO10"), ("16", "GPIO11"), ("17", "GPIO12"),
             ("18", "GPIO13"), ("19", "GPIO14"), ("20", "VDD3P3_RTC"), ("21", "XTAL_32K_P"),
             ("22", "XTAL_32K_N"), ("23", "GPIO17"), ("24", "GPIO18"), ("25", "GPIO19"),
             ("26", "GPIO20"), ("27", "GPIO21"), ("28", "SPICS1"), ("29", "VDD_SPI")]
ESP32S3_R = [("30", "SPIHD"), ("31", "SPIWP"), ("32", "SPICS0"), ("33", "SPICLK"),
             ("34", "SPIQ"), ("35", "SPID"), ("36", "SPICLK_N"), ("37", "SPICLK_P"),
             ("38", "GPIO33"), ("39", "GPIO34"), ("40", "GPIO35"), ("41", "GPIO36"),
             ("42", "GPIO37"), ("43", "GPIO38"), ("44", "MTCK"), ("45", "MTDO"),
             ("46", "VDD3P3_CPU"), ("47", "MTDI"), ("48", "MTMS"), ("49", "U0TXD"),
             ("50", "U0RXD"), ("51", "GPIO45"), ("52", "GPIO46"), ("53", "XTAL_N"),
             ("54", "XTAL_P"), ("55", "VDDA"), ("56", "VDDA"), ("57", "GND")]

USB7206C_L = [
    ("1", "RESET_N"), ("2", "PF30/VBUS_MON_UP"), ("3", "PF31"), ("4", "NC"),
    ("5", "USB2DN_DP1/PRT_DIS_P1"), ("6", "USB2DN_DM1/PRT_DIS_M1"), ("7", "USB3DN_TXDP1"),
    ("8", "USB3DN_TXDM1"), ("9", "VCORE"), ("10", "USB3DN_RXDP1"), ("11", "USB3DN_RXDM1"),
    ("12", "NC"), ("13", "NC"), ("14", "USB2DN_DP2/PRT_DIS_P2"), ("15", "USB2DN_DM2/PRT_DIS_M2"),
    ("16", "USB3DN_TXDP2"), ("17", "USB3DN_TXDM2"), ("18", "VCORE"), ("19", "USB3DN_RXDP2"),
    ("20", "USB3DN_RXDM2"), ("21", "CFG_STRAP1"), ("22", "CFG_STRAP2"), ("23", "CFG_STRAP3"),
    ("24", "TESTEN"), ("25", "VCORE"), ("26", "VDD33"), ("27", "USB2DN_DP3/PRT_DIS_P3"),
    ("28", "USB2DN_DM3/PRT_DIS_M3"), ("29", "USB3DN_TXDP3"), ("30", "USB3DN_TXDM3"),
    ("31", "VCORE"), ("32", "USB3DN_RXDP3"), ("33", "USB3DN_RXDM3"),
    ("34", "USB2DN_DP4/PRT_DIS_P4"), ("35", "USB2DN_DM4/PRT_DIS_M4"), ("36", "USB3DN_TXDP4"),
    ("37", "USB3DN_TXDM4"), ("38", "VCORE"), ("39", "USB3DN_RXDP4"), ("40", "USB3DN_RXDM4"),
    ("41", "USB2DN_DM6/PRT_DIS_M6"), ("42", "USB2DN_DP6/PRT_DIS_P6"), ("43", "VDD33"),
    ("44", "PF3"), ("45", "PF4"), ("46", "PF5"), ("47", "PF6"), ("48", "PF7"), ("49", "PF8"),
    ("50", "PF9")]
USB7206C_R = [
    ("51", "PF10"), ("52", "PF11"), ("53", "VDD33"), ("54", "PF12"), ("55", "VCORE"),
    ("56", "PF13"), ("57", "PF14"), ("58", "PF15"), ("59", "PF16"), ("60", "PF17"),
    ("61", "PF18"), ("62", "VDD33"), ("63", "TEST1"), ("64", "TEST2"), ("65", "TEST3"),
    ("66", "PF19"), ("67", "VDD33"), ("68", "SPI_CLK/PF21"),
    ("69", "SPI_CE_N/CFG_NON_REM/PF20"), ("70", "SPI_D0/CFG_BC_EN/PF22"),
    ("71", "SPI_D1/PF23"), ("72", "SPI_D2/PF24"), ("73", "SPI_D3/PF25"), ("74", "PF29"),
    ("75", "PF26"), ("76", "PF27"), ("77", "PF28"), ("78", "VCORE"), ("79", "VDD33"),
    ("80", "NC"), ("81", "USB2DN_DP5/PRT_DIS_P5"), ("82", "USB2DN_DM5/PRT_DIS_M5"),
    ("83", "USB3DN_TXDP5"), ("84", "USB3DN_TXDM5"), ("85", "VCORE"), ("86", "USB3DN_RXDP5"),
    ("87", "USB3DN_RXDM5"), ("88", "VDD33"), ("89", "USB2UP_DP"), ("90", "USB2UP_DM"),
    ("91", "USB3UP_TXDP"), ("92", "USB3UP_TXDM"), ("93", "VCORE"), ("94", "USB3UP_RXDP"),
    ("95", "USB3UP_RXDM"), ("96", "ATEST"), ("97", "XTALO"), ("98", "XTALI/CLK_IN"),
    ("99", "VDD33"), ("100", "RBIAS"), ("101", "PAD")]

HUSB382_PINS = [
    ("VIN", "VIN"), ("VDD", "VDD"), ("GND", "GND"), ("GNDA", "GNDA"), ("GNDC", "GNDC"),
    ("OPTO", "OPTO"), ("VFB", "VFB"), ("IFB", "IFB"), ("DCV", "DCV"), ("FC", "FC"),
    ("NTC", "NTC"), ("BUSA", "BUSA"), ("BUSC", "BUSC"), ("CC1", "CC1"), ("CC2", "CC2"),
    ("DPA", "DPA"), ("DMA", "DMA"), ("DPC", "DPC"), ("DMC", "DMC"), ("CSPA", "CSPA"),
    ("CSNA", "CSNA"), ("CSPC", "CSPC"), ("CSNC", "CSNC"),
]

USB_C_PINS = [
    ("A1", "GND"), ("A2", "TX1+"), ("A3", "TX1-"), ("A4", "VBUS"), ("A5", "CC1"),
    ("A6", "D+"), ("A7", "D-"), ("A8", "SBU1"), ("A9", "VBUS"), ("A10", "RX2-"),
    ("A11", "RX2+"), ("A12", "GND"),
    ("B1", "GND"), ("B2", "TX2+"), ("B3", "TX2-"), ("B4", "VBUS"), ("B5", "CC2"),
    ("B6", "D+"), ("B7", "D-"), ("B8", "SBU2"), ("B9", "VBUS"), ("B10", "RX1-"),
    ("B11", "RX1+"), ("B12", "GND"),
]


# --------------------------------------------------------------------------
# schematic data — sheets
# --------------------------------------------------------------------------
def sheet_101():
    sh = Sheet("101", "ইনপুট পাওয়ার পাথ ও সুরক্ষা — XT90, ফিউজ, TVS, রিভার্স-পোলারিটি", "A3")
    sh.note(
        "ব্যাটারি প্যাক: ১S–৭S Li-ion/Li-Po, ১S–৮S LiFePO4, ৩.২–৩০ V (DEC-037)।",
        "J101 XT90 → F101 ৪০ A ফিউজ → D101 SMBJ33A TVS → Q101/Q102 ব্যাক-টু-ব্যাক FET (গেট বায়াস R101/R102/D102)।",
        "Q101/Q102 = SiR880BDP-T1-RE3 (৮০ V, ৭০.৬ A Tc) — TI PMP41062 BOM item 40।",
        "R103/R104/D103: VBAT_PACK ÷ ১১ → ADC_VBAT (৩০ V-এ ২.৭৩ V)।",
        "DEC-059: R101-এর উপরের প্রান্ত VBAT_IN-এ (drain দিক) — উল্টো প্যাকে গেট অফ থাকে।",
        "এই শিটে চার্জার নেই — DEC-044; ভবিষ্যৎ চার্জিং শুধু নথিতে (DEC-045)।",
    )
    sh.add(
        Part("XT90", "J101", "XT90", {"1": "BATT+", "2": "GND"},
             desc="Battery pack connector XT90 (AMASS)"),
        Part("FUSE", "F101", "40 A · 32 V", {"1": "BATT+", "2": "VBAT_IN"},
             desc="Input fuse, 40 A"),
        Part("TVS_CLAMP", "D101", "SMBJ33A", {"1": "VBAT_IN", "2": "GND"},
             desc="33 V TVS, reverse-polarity clamp path"),
        Part("Q_NMOS", "Q101", "SiR880BDP-T1-RE3", {"1": "G_DRV", "2": "VBAT_IN", "3": "MID_SRC"},
             desc="Reverse-polarity FET 1 (back-to-back, common source)"),
        Part("Q_NMOS", "Q102", "SiR880BDP-T1-RE3", {"1": "G_DRV", "2": "VBAT_PACK", "3": "MID_SRC"},
             desc="Reverse-polarity FET 2 (back-to-back, common source)"),
        Part("R", "R101", "10 kΩ", {"1": "VBAT_IN", "2": "G_DRV"}, desc="Gate bias resistor"),
        Part("DZ", "D102", "BZT52C15", {"1": "G_DRV", "2": "MID_SRC"}, desc="15 V gate clamp"),
        Part("R", "R102", "100 kΩ", {"1": "G_DRV", "2": "MID_SRC"}, desc="Gate bias resistor"),
        Part("CP", "C101", "100 µF / 50 V", {"1": "VBAT_PACK", "2": "GND"}, desc="Bulk capacitor"),
        Part("C", "C102", "10 µF / 50 V", {"1": "VBAT_PACK", "2": "GND"}, desc="Bulk capacitor"),
        Part("R", "R103", "100 kΩ", {"1": "VBAT_PACK", "2": "ADC_VBAT"}, desc="VBAT divider top"),
        Part("R", "R104", "10 kΩ", {"1": "ADC_VBAT", "2": "GND"}, desc="VBAT divider bottom"),
        Part("DZ", "D103", "BZT52C3V3", {"1": "ADC_VBAT", "2": "GND"}, desc="ADC clamp"),
        Part("R", "R105", "1 kΩ", {"1": "+3V3", "2": "PWR_LED"}, desc="PWR LED resistor"),
        Part("LED", "D104", "PWR LED", {"1": "GND", "2": "PWR_LED"}, desc="Power indicator LED"),
    )
    return sh


def bq_nets(ch):
    return {
        "1": ch + "_I2C_SCL", "2": ch + "_I2C_SDA", "3": ch + "_BQ_INT",
        "4": ch + "_STAT1", "5": ch + "_STAT2", "6": ch + "_PG", "7": ch + "_CE",
        "8": ch + "_TS", "9": ch + "_ICHG", "10": ch + "_ILIM", "11": "GND",
        "12": ch + "_FB", "13": "VBAT_PACK", "14": ch + "_VBAT_OUT", "15": None,
        "16": None, "17": "GND", "18": ch + "_SW2", "19": ch + "_HIDRV2",
        "20": ch + "_BTST2", "21": ch + "_LODRV2", "22": "GND", "23": ch + "_DRV_SUP",
        "24": ch + "_REGN", "25": ch + "_LODRV1", "26": ch + "_BTST1",
        "27": ch + "_HIDRV1", "28": ch + "_SW1", "29": ch + "_VAC", "30": ch + "_PPHV",
        "31": None, "32": ch + "_VAC", "33": ch + "_VAC", "34": ch + "_ACUV",
        "35": ch + "_ACOV", "36": ch + "_FSW", "37": "GND",
    }


def tps_nets(ch):
    return {
        "1": ch + "_LDO_3V3", "2": ch + "_ADCIN1", "3": ch + "_ADCIN2",
        "4": ch + "_LDO_1V5", "5": "GND", "6": "GND", "7": "GND",
        "8": "MCU_I2C_SDA", "9": "MCU_I2C_SCL", "10": ch + "_PD_IRQ", "11": "GND",
        "12": "GND", "13": "GND", "14": "GND", "15": ch + "_VBUS",
        "16": ch + "_I2C_SDA", "17": ch + "_I2C_SCL", "18": ch + "_BQ_INT",
        "19": "GND", "20": ch + "_PPHV", "21": ch + "_PPHV", "22": ch + "_PPHV",
        "23": ch + "_VBUS_F", "24": ch + "_VBUS_F", "25": ch + "_VBUS_F",
        "26": ch + "_USB_DP", "27": ch + "_USB_DN", "28": ch + "_CC1",
        "29": ch + "_CC2", "30": ch + "_VBUS", "31": "GND", "32": ch + "_VBUS_5V",
        "33": ch + "_VBUS_5V", "34": ch + "_PP5V", "35": ch + "_PP5V", "36": "GND",
        "37": "GND", "38": "+3V3",
    }


def usb_c_nets(ch):
    return {
        "A1": "GND", "A2": ch + "_SS_TXDP", "A3": ch + "_SS_TXDM", "A4": ch + "_VBUS",
        "A5": ch + "_CC1", "A6": ch + "_USB_DP", "A7": ch + "_USB_DN", "A8": None,
        "A9": ch + "_VBUS", "A10": ch + "_SS_RXDM_B", "A11": ch + "_SS_RXDP_B",
        "A12": "GND",
        "B1": "GND", "B2": ch + "_SS_TXDP_B", "B3": ch + "_SS_TXDM_B", "B4": ch + "_VBUS",
        "B5": ch + "_CC2", "B6": ch + "_USB_DP", "B7": ch + "_USB_DN", "B8": None,
        "B9": ch + "_VBUS", "B10": ch + "_SS_RXDM", "B11": ch + "_SS_RXDP",
        "B12": "GND",
    }


def usbc_channel(n):
    ch = "CH%d" % n
    k = str(n)
    sh = Sheet("20%s" % k, "USB-C চ্যানেল %s — BQ25756 + TPS25751D + USB-C কানেক্টর" % k, "A2")
    sh.note(
        "১× BQ25756 (U2%s0) — ৩৬ পিন + pad 37 (TI SLUSEN5A); Q2%s1–Q2%s4 SiR880BDP-T1-RE3; L2%s1 ১০ µH; R2%s01 ২ mΩ; R2%s02 ৫ mΩ।" % (k, k, k, k, k, k),
        "১× TPS25751D (U2%s1) — ৩৮ পিন (TI SLVSH93A Table 5-1); VBUS_IN/DRAIN → VBUS_F; PPHV → CH%s_PPHV।" % (k, k),
        "EEPROM U2%s2 CAT24C512 (0x50) TPS25751D-এর I2Cc বাসে; BQ25756 একই বাসে (CH%s_I2C_SCL/SDA)।" % (k, k),
        "সেটিং মান TI PMP41062 BOM (docs/08): ICHG 2.49 kΩ, ILIM 5.23 kΩ, FSW 30.1 kΩ, FB 1.00 MΩ / 55 kΩ।",
        "CH%s_SS_*_B নেট = USB-C ফ্লিপ অরিয়েন্টেশন (OPEN-026); সঠিক mux এখনো নির্বাচিত নয়।" % k,
        "১S-এ ১× BQ25756: ~২০ A সীমা, ৩.২ V-এ ~৫৫–৬০ W ডিরেটেড (DEC-059)।",
    )
    sh.add(
        Part("BQ25756", "U2%s0" % k, "BQ25756", bq_nets(ch),
             datasheet="https://www.ti.com/lit/ds/symlink/bq25756.pdf",
             desc="36-pin bidirectional buck-boost charger controller, 4.0–70 V"),
        Part("TPS25751D", "U2%s1" % k, "TPS25751D", tps_nets(ch),
             datasheet="https://www.ti.com/lit/ds/symlink/tps25751.pdf",
             desc="USB Type-C and USB PD controller with integrated 20 V/5 A load switch"),
        Part("CAT24C512", "U2%s2" % k, "CAT24C512",
             {"1": "GND", "2": "GND", "3": "GND", "4": "GND", "5": ch + "_I2C_SDA",
              "6": ch + "_I2C_SCL", "7": "GND", "8": ch + "_LDO_3V3"},
             desc="I2C EEPROM 512 kbit, address 0x50"),
        Part("TVS_CLAMP", "D2%s1" % k, "TVS2200", {"1": ch + "_VBUS", "2": "GND"},
             desc="22 V precision clamp on USB-C VBUS"),
        Part("Q_NMOS", "Q2%s1" % k, "SiR880BDP-T1-RE3",
             {"1": ch + "_G1", "2": ch + "_VAC", "3": ch + "_SW1"}, desc="Buck high-side FET"),
        Part("Q_NMOS", "Q2%s2" % k, "SiR880BDP-T1-RE3",
             {"1": ch + "_G2", "2": ch + "_SW1", "3": "GND"}, desc="Buck low-side FET"),
        Part("Q_NMOS", "Q2%s3" % k, "SiR880BDP-T1-RE3",
             {"1": ch + "_G3", "2": ch + "_SW2", "3": "GND"}, desc="Boost low-side FET"),
        Part("Q_NMOS", "Q2%s4" % k, "SiR880BDP-T1-RE3",
             {"1": ch + "_G4", "2": ch + "_VBAT_OUT", "3": ch + "_SW2"}, desc="Boost high-side FET"),
        Part("L", "L2%s1" % k, "10 µH · 9 A", {"1": ch + "_SW1", "2": ch + "_SW2"},
             desc="Buck-boost inductor (PMP41062: CMLB135T-100MS)"),
        Part("R", "R2%s01" % k, "2 mΩ", {"1": ch + "_PPHV", "2": ch + "_VAC"},
             desc="Input current sense resistor (Kelvin)"),
        Part("R", "R2%s02" % k, "5 mΩ", {"1": ch + "_VBAT_OUT", "2": "VBAT_PACK"},
             desc="Battery current sense resistor (fixed 5 mΩ)"),
        Part("R", "R2%s03" % k, "10 Ω", {"1": ch + "_HIDRV1", "2": ch + "_G1"}, desc="Q1 gate resistor"),
        Part("R", "R2%s04" % k, "10 Ω", {"1": ch + "_LODRV1", "2": ch + "_G2"}, desc="Q2 gate resistor"),
        Part("R", "R2%s05" % k, "10 Ω", {"1": ch + "_LODRV2", "2": ch + "_G3"}, desc="Q3 gate resistor"),
        Part("R", "R2%s06" % k, "10 Ω", {"1": ch + "_HIDRV2", "2": ch + "_G4"}, desc="Q4 gate resistor"),
        Part("C", "C2%s01" % k, "0.47 µF", {"1": ch + "_BTST1", "2": ch + "_SW1"}, desc="Bootstrap capacitor"),
        Part("C", "C2%s02" % k, "0.47 µF", {"1": ch + "_BTST2", "2": ch + "_SW2"}, desc="Bootstrap capacitor"),
        Part("R", "R2%s07" % k, "3.3 Ω", {"1": ch + "_SW1", "2": ch + "_SNUB1"}, desc="SW1 snubber resistor"),
        Part("C", "C2%s03" % k, "33 pF", {"1": ch + "_SNUB1", "2": "GND"}, desc="SW1 snubber capacitor"),
        Part("R", "R2%s08" % k, "3.3 Ω", {"1": ch + "_SW2", "2": ch + "_SNUB2"}, desc="SW2 snubber resistor"),
        Part("C", "C2%s04" % k, "33 pF", {"1": ch + "_SNUB2", "2": "GND"}, desc="SW2 snubber capacitor"),
        Part("C", "C2%s05" % k, "4.7 µF / 100 V", {"1": ch + "_VAC", "2": "GND"}, desc="VAC capacitor"),
        Part("C", "C2%s06" % k, "0.1 µF", {"1": ch + "_VAC", "2": "GND"}, desc="VAC capacitor"),
        Part("CP", "C2%s07" % k, "100 µF / 63 V", {"1": ch + "_VBAT_OUT", "2": "GND"}, desc="Battery bulk capacitor"),
        Part("C", "C2%s08" % k, "10 µF / 50 V", {"1": ch + "_VBAT_OUT", "2": "GND"}, desc="Battery capacitor"),
        Part("C", "C2%s09" % k, "4.7 µF", {"1": ch + "_REGN", "2": "GND"}, desc="REGN capacitor"),
        Part("R", "R2%s09" % k, "10 Ω", {"1": ch + "_REGN", "2": ch + "_DRV_SUP"}, desc="DRV_SUP filter resistor"),
        Part("C", "C2%s10" % k, "0.1 µF", {"1": ch + "_DRV_SUP", "2": "GND"}, desc="DRV_SUP capacitor"),
        Part("R", "R2%s10" % k, "2.49 kΩ", {"1": ch + "_ICHG", "2": "GND"}, desc="ICHG: K = 50 A·kΩ -> ~20 A"),
        Part("R", "R2%s11" % k, "5.23 kΩ", {"1": ch + "_ILIM", "2": "GND"}, desc="ILIM_HIZ: K_ILIM = 50 A·kΩ (2 mΩ) -> ~9.6 A"),
        Part("R", "R2%s12" % k, "30.1 kΩ", {"1": ch + "_FSW", "2": "GND"}, desc="FSW_SYNC: ~300 kHz (EVM setting)"),
        Part("R", "R2%s13" % k, "10.1 kΩ", {"1": ch + "_VAC", "2": ch + "_ACUV"}, desc="ACUV divider top"),
        Part("R", "R2%s14" % k, "3.01 kΩ", {"1": ch + "_ACUV", "2": "GND"}, desc="ACUV divider bottom (~4.2 V)"),
        Part("R", "R2%s15" % k, "294 kΩ", {"1": ch + "_VAC", "2": ch + "_ACOV"}, desc="ACOV divider top"),
        Part("R", "R2%s16" % k, "64.9 kΩ", {"1": ch + "_ACOV", "2": "GND"}, desc="ACOV divider bottom"),
        Part("R", "R2%s17" % k, "1.00 MΩ", {"1": ch + "_VBAT_OUT", "2": ch + "_FB"}, desc="FB divider top"),
        Part("R", "R2%s18" % k, "55 kΩ", {"1": ch + "_FB", "2": "GND"}, desc="FB divider bottom (7S Li-ion / 8S LiFePO4, 30 V max)"),
        Part("R", "R2%s19" % k, "10 kΩ", {"1": ch + "_REGN", "2": ch + "_TS"}, desc="TS bias resistor"),
        Part("NTC", "TH2%s1" % k, "103AT-2", {"1": ch + "_TS", "2": "GND"}, desc="10 kΩ NTC thermistor"),
        Part("C", "C2%s11" % k, "4.7 µF", {"1": ch + "_LDO_3V3", "2": "GND"}, desc="LDO_3V3 capacitor"),
        Part("C", "C2%s12" % k, "0.1 µF", {"1": ch + "_LDO_3V3", "2": "GND"}, desc="LDO_3V3 capacitor"),
        Part("R", "R2%s20" % k, "100 kΩ", {"1": ch + "_LDO_3V3", "2": ch + "_ADCIN1"}, desc="ADCIN1 divider top"),
        Part("R", "R2%s21" % k, "40.2 kΩ", {"1": ch + "_ADCIN1", "2": "GND"}, desc="ADCIN1 divider bottom"),
        Part("R", "R2%s22" % k, "0 Ω", {"1": ch + "_ADCIN2", "2": "GND"}, desc="ADCIN2 strap to GND"),
        Part("C", "C2%s13" % k, "2.2 µF", {"1": ch + "_LDO_1V5", "2": "GND"}, desc="LDO_1V5 capacitor"),
        Part("R", "R2%s23" % k, "3.3 kΩ", {"1": ch + "_LDO_3V3", "2": "MCU_I2C_SDA"}, desc="I2C pull-up (I2Ct)"),
        Part("R", "R2%s24" % k, "3.3 kΩ", {"1": ch + "_LDO_3V3", "2": "MCU_I2C_SCL"}, desc="I2C pull-up (I2Ct)"),
        Part("R", "R2%s25" % k, "10 kΩ", {"1": ch + "_LDO_3V3", "2": ch + "_PD_IRQ"}, desc="I2Ct_IRQ pull-up"),
        Part("R", "R2%s26" % k, "3.3 kΩ", {"1": ch + "_LDO_3V3", "2": ch + "_I2C_SDA"}, desc="I2C pull-up (I2Cc)"),
        Part("R", "R2%s27" % k, "3.3 kΩ", {"1": ch + "_LDO_3V3", "2": ch + "_I2C_SCL"}, desc="I2C pull-up (I2Cc)"),
        Part("C", "C2%s14" % k, "330 pF", {"1": ch + "_CC1", "2": "GND"}, desc="CC1 capacitor"),
        Part("C", "C2%s15" % k, "330 pF", {"1": ch + "_CC2", "2": "GND"}, desc="CC2 capacitor"),
        Part("C", "C2%s16" % k, "1 µF", {"1": ch + "_VBUS_5V", "2": "GND"}, desc="VBUS pin capacitor"),
        Part("C", "C2%s17" % k, "1 µF", {"1": ch + "_PP5V", "2": "GND"}, desc="PP5V capacitor"),
        Part("C", "C2%s18" % k, "10 µF", {"1": "+3V3", "2": "GND"}, desc="VIN_3V3 capacitor"),
        Part("FB", "FB2%s1" % k, "21 Ω @ 100 MHz", {"1": ch + "_VBUS", "2": ch + "_VBUS_F"}, desc="VBUS ferrite bead"),
        Part("C", "C2%s19" % k, "2.2 µF / 100 V", {"1": ch + "_VBUS_F", "2": "GND"}, desc="VBUS_IN capacitor"),
        Part("C", "C2%s20" % k, "0.1 µF", {"1": ch + "_VBUS_F", "2": "GND"}, desc="VBUS_IN capacitor"),
        Part("C", "C2%s21" % k, "10 µF", {"1": ch + "_PPHV", "2": "GND"}, desc="PPHV capacitor"),
        Part("C", "C2%s22" % k, "0.1 µF", {"1": ch + "_LDO_3V3", "2": "GND"}, desc="EEPROM capacitor"),
        Part("USB_C_24P", "J2%s1" % k, "USB-C 24P", usb_c_nets(ch),
             desc="USB Type-C receptacle, 24-pin full featured (USB 3.2 Gen2 + PD)"),
    )
    return sh


def tps55288_nets(ch):
    return {
        "1": ch + "_DR1L", "2": ch + "_DR1H", "3": "VBAT_PACK", "4": ch + "_EN",
        "5": ch + "_SCL", "6": ch + "_SDA", "7": "GND", "8": ch + "_FSW",
        "9": "GND", "10": "GND", "11": ch + "_VOUT", "12": ch + "_VOUT",
        "13": ch + "_VBUS", "14": ch + "_FAULT", "15": ch + "_MODE", "16": ch + "_CDC",
        "17": ch + "_ILIM", "18": ch + "_COMP", "19": ch + "_VCC",
        "20": ch + "_BOOT2", "21": ch + "_SW2", "22": ch + "_BOOT1", "23": ch + "_SW1",
        "24": "GND", "25": ch + "_SW2", "26": ch + "_VOUT",
    }


def husb382_nets(ch):
    return {
        "VIN": ch + "_VBUS", "VDD": ch + "_VDD", "GND": "GND", "GNDA": "GND",
        "GNDC": "GND", "OPTO": None, "VFB": None, "IFB": None, "DCV": None,
        "FC": None, "NTC": None, "BUSA": ch + "_BUSA", "BUSC": None, "CC1": None,
        "CC2": None, "DPA": ch + "_DP", "DMA": ch + "_DN", "DPC": None,
        "DMC": None, "CSPA": ch + "_VOUT", "CSNA": ch + "_VBUS", "CSPC": None,
        "CSNC": None,
    }


def usb_a_channel(n):
    ch = "CH%d_A" % n
    k = str(n)
    sh = Sheet("30%s" % k, "USB-A চ্যানেল %s — TPS55288 + HUSB382 + ৫ A USB-A" % k, "A2")
    sh.note(
        "U3%s0 TPS55288 (২৬ পিন, TI SLVSF01B): buck side-এর হাই/লো FET Q3%s1/Q3%s2; SW2/BOOT2-এ বνακτήθηκε boost লেগ ইন্টিগ্রেটেড।" % (k, k, k),
        "U3%s1 HUSB382: পিন নম্বর Hynetek-এর পাবলিক সামারিতে নেই — পিনের নাম নম্বর হিসেবে ব্যবহার করা হয়েছে (provisional, docs/10)।" % k,
        "আউটপুট: VBUS → R3%s01 ১০ mΩ সেন্স → J3%s1 USB-A; ISP/ISN ও CSPA/CSNA একই শান্টে Kelvin।" % (k, k),
        "VIN (pin 3) = VBAT_PACK; EN/UVLO ডিভাইডার R3%s09/R3%s10; FSW, MODE, CDC, ILIM, COMP মান ডেটাশিট টেবিল অনুযায়ী নির্ধারিত হবে (OPEN-027)।" % (k, k),
        "HUSB382-এর DPA/DMA → CH%s_A_DP/DN; USB 2.0 ডেটা (hub) একই লাইনে — OPEN-022 এখনো খোলা।" % k,
    )
    sh.add(
        Part("TPS55288", "U3%s0" % k, "TPS55288", tps55288_nets(ch),
             datasheet="https://www.ti.com/lit/ds/symlink/tps55288.pdf",
             desc="36 V, 16 A synchronous buck-boost converter with I2C, 26-pin VQFN-HR"),
        Part("HUSB382", "U3%s1" % k, "HUSB382", husb382_nets(ch),
             desc="USB Type-C and Type-A dual-port fast charge controller (pin numbers provisional)"),
        Part("Q_NMOS", "Q3%s1" % k, "SiR880BDP-T1-RE3",
             {"1": ch + "_G1", "2": "VBAT_PACK", "3": ch + "_SW1"}, desc="Buck high-side FET"),
        Part("Q_NMOS", "Q3%s2" % k, "SiR880BDP-T1-RE3",
             {"1": ch + "_G2", "2": ch + "_SW1", "3": "GND"}, desc="Buck low-side FET"),
        Part("R", "R3%s01" % k, "4.7 Ω", {"1": ch + "_DR1H", "2": ch + "_G1"}, desc="Q1 gate resistor"),
        Part("R", "R3%s02" % k, "4.7 Ω", {"1": ch + "_DR1L", "2": ch + "_G2"}, desc="Q2 gate resistor"),
        Part("C", "C3%s01" % k, "0.1 µF", {"1": ch + "_BOOT1", "2": ch + "_SW1"}, desc="BOOT1 capacitor"),
        Part("C", "C3%s02" % k, "0.1 µF", {"1": ch + "_BOOT2", "2": ch + "_SW2"}, desc="BOOT2 capacitor"),
        Part("L", "L3%s1" % k, "4.7 µH", {"1": ch + "_SW1", "2": ch + "_SW2"}, desc="Buck-boost inductor (TPS55288 typical application)"),
        Part("R", "R3%s03" % k, "10 mΩ", {"1": ch + "_VOUT", "2": ch + "_VBUS"}, desc="Output current sense resistor"),
        Part("C", "C3%s03" % k, "10 µF / 50 V", {"1": "VBAT_PACK", "2": "GND"}, desc="Input capacitor"),
        Part("C", "C3%s04" % k, "0.1 µF / 50 V", {"1": "VBAT_PACK", "2": "GND"}, desc="Input capacitor"),
        Part("C", "C3%s05" % k, "22 µF / 25 V", {"1": ch + "_VBUS", "2": "GND"}, desc="Output capacitor"),
        Part("C", "C3%s06" % k, "22 µF / 25 V", {"1": ch + "_VBUS", "2": "GND"}, desc="Output capacitor"),
        Part("C", "C3%s07" % k, "0.1 µF", {"1": ch + "_VBUS", "2": "GND"}, desc="Output capacitor"),
        Part("C", "C3%s08" % k, "4.7 µF", {"1": ch + "_VCC", "2": "GND"}, desc="VCC capacitor (>4.7 µF required)"),
        Part("R", "R3%s04" % k, "100 kΩ", {"1": "VBAT_PACK", "2": ch + "_EN"}, desc="EN/UVLO divider top"),
        Part("R", "R3%s05" % k, "24.9 kΩ", {"1": ch + "_EN", "2": "GND"}, desc="EN/UVLO divider bottom (~6.2 V UVLO)"),
        Part("R", "R3%s06" % k, "100 kΩ", {"1": ch + "_FSW", "2": "GND"}, desc="FSW resistor (set value from datasheet table)"),
        Part("R", "R3%s07" % k, "10 kΩ", {"1": ch + "_MODE", "2": "GND"}, desc="MODE strap resistor"),
        Part("R", "R3%s08" % k, "10 kΩ", {"1": ch + "_CDC", "2": "GND"}, desc="Cable droop compensation resistor"),
        Part("R", "R3%s09" % k, "20 kΩ", {"1": ch + "_ILIM", "2": "GND"}, desc="Average inductor current limit resistor"),
        Part("R", "R3%s10" % k, "10 kΩ", {"1": ch + "_COMP", "2": ch + "_COMP_RC"}, desc="Loop compensation R"),
        Part("C", "C3%s09" % k, "4.7 nF", {"1": ch + "_COMP_RC", "2": "GND"}, desc="Loop compensation C"),
        Part("C", "C3%s10" % k, "1 µF", {"1": ch + "_VDD", "2": "GND"}, desc="HUSB382 VDD capacitor"),
        Part("R", "R3%s11" % k, "100 kΩ", {"1": ch + "_VBUS", "2": ch + "_BUSA"}, desc="BUSA divider top"),
        Part("C", "C3%s11" % k, "10 nF", {"1": ch + "_BUSA", "2": "GND"}, desc="BUSA capacitor"),
        Part("USB_A_5A", "J3%s1" % k, "USB-A 5A",
             {"1": ch + "_VBUS", "2": ch + "_DN", "3": ch + "_DP", "4": "GND", "5": "GND"},
             desc="USB Type-A receptacle, 5 A VBUS contacts, USB 2.0 D+/D-"),
    )
    return sh


def sheet_401():
    sh = Sheet("401", "MCU, ডিসপ্লে ও USB ডেটা — ESP32-S3, OLED, USB7206C", "A2")
    sh.note(
        "U401 ESP32-S3 (QFN56, 57 পিন, Espressif v2.2): I2C নিয়ন্ত্রণ, ADC, GPIO, USB D+/D−; ১০ Gbps ডেটা পথ নয়।",
        "U402 USB7206C (১০০ পিন VQFN, Microchip DS00003850A): UP → CH1; DS1 → CH2; DS2 → CH3; DS3–DS5 ও port 6 unused (DP → 3.3 V, DM → 10 kΩ pull-up)।",
        "USB-C পোর্টের SS লাইন: CHn_SS_TXDP/TXDM hub DS TX; CHn_SS_RXDP/RXDM hub DS RX; *_B নেট OPEN-026 (mux)।",
        "USB-C ডেটা টপোলজি OPEN-021: FlexConnect দিয়ে যেকোনো USB-C পোর্ট হোস্ট ভূমিকা নিতে পারে (DEC-061)।",
        "OLED J401: 1.3-inch 128×64, SSD1306/SH1106, 3.3 V, I2C 0x3C/0x3D (DEC-042)।",
        "VCORE রেল শুধু ক্যাপ দিয়ে আঁকা; VCORE-এর উৎস (internal regulator না external) ডেটাশিট পৃষ্ঠা থেকে যাচাই করতে হবে (OPEN-028)।",
        "SPI flash এখনো নির্বাচিত নয় — SPI পিনগুলোর straps সেট করা আছে (CFG_NON_REM 200 kΩ pull-down, CFG_BC_EN 10 kΩ pull-down)।",
    )
    esp_nets = {
        "1": None, "2": "+3V3", "3": "+3V3", "4": "MCU_EN", "5": "MCU_IO0",
        "6": "MCU_I2C_SCL", "7": "MCU_I2C_SDA", "8": "BMS_SCL", "9": "BMS_SDA",
        "10": "OLED_SCL", "11": "OLED_SDA", "12": "CH1_PD_IRQ", "13": "CH2_PD_IRQ",
        "14": "CH3_PD_IRQ", "15": "CH1_BQ_INT", "16": "CH2_BQ_INT", "17": "CH3_BQ_INT",
        "18": "BMS_ALERT", "19": "HUB_RESET_N", "20": "+3V3", "21": None, "22": None,
        "23": None, "24": None, "25": "MCU_USB_DN", "26": "MCU_USB_DP", "27": None,
        "28": None, "29": "VDD_SPI", "30": None, "31": None, "32": None, "33": None,
        "34": None, "35": None, "36": None, "37": None, "38": None, "39": None,
        "40": None, "41": None, "42": None, "43": None, "44": None, "45": None,
        "46": "+3V3", "47": None, "48": None, "49": "MCU_TXD", "50": "MCU_RXD",
        "51": None, "52": None, "53": "MCU_XTAL_N", "54": "MCU_XTAL_P", "55": "+3V3",
        "56": "+3V3", "57": "GND",
    }
    hub_nets = {
        "1": "HUB_RESET_N", "2": "HUB_VBUS_MON", "3": None, "4": None,
        "5": "CH2_USB_DP", "6": "CH2_USB_DN", "7": "CH2_SS_TXDP", "8": "CH2_SS_TXDM",
        "9": "HUB_VCORE", "10": "CH2_SS_RXDP", "11": "CH2_SS_RXDM", "12": None, "13": None,
        "14": "CH3_USB_DP", "15": "CH3_USB_DN", "16": "CH3_SS_TXDP", "17": "CH3_SS_TXDM",
        "18": "HUB_VCORE", "19": "CH3_SS_RXDP", "20": "CH3_SS_RXDM", "21": "GND",
        "22": "GND", "23": "GND", "24": "GND", "25": "HUB_VCORE", "26": "+3V3",
        "27": "+3V3", "28": "HUB_DS3_DM", "29": None, "30": None, "31": "HUB_VCORE",
        "32": None, "33": None, "34": "+3V3", "35": "HUB_DS4_DM", "36": None, "37": None,
        "38": "HUB_VCORE", "39": None, "40": None, "41": "HUB_DS6_DM", "42": "+3V3",
        "43": "+3V3", "44": None, "45": None, "46": None, "47": None, "48": None,
        "49": None, "50": None, "51": None, "52": None, "53": "+3V3", "54": None,
        "55": "HUB_VCORE", "56": None, "57": None, "58": None, "59": None, "60": None,
        "61": None, "62": "+3V3", "63": "HUB_TEST1", "64": "HUB_TEST2", "65": "HUB_TEST3",
        "66": None, "67": "+3V3", "68": "HUB_SPI_CLK", "69": "HUB_SPI_CE_N",
        "70": "HUB_SPI_D0", "71": "GND", "72": "GND", "73": "GND", "74": None, "75": None,
        "76": None, "77": None, "78": "HUB_VCORE", "79": "+3V3", "80": None,
        "81": "+3V3", "82": "HUB_DS5_DM", "83": None, "84": None, "85": "HUB_VCORE",
        "86": None, "87": None, "88": "+3V3", "89": "CH1_USB_DP", "90": "CH1_USB_DN",
        "91": "CH1_SS_TXDP", "92": "CH1_SS_TXDM", "93": "HUB_VCORE", "94": "CH1_SS_RXDP",
        "95": "CH1_SS_RXDM", "96": None, "97": "HUB_XTALO", "98": "HUB_XTALI",
        "99": "+3V3", "100": "HUB_RBIAS", "101": "GND",
    }
    sh.add(
        Part("ESP32_S3", "U401", "ESP32-S3", esp_nets,
             datasheet="https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf",
             desc="Xtensa dual-core LX7 MCU, Wi-Fi + BLE, QFN56"),
        Part("USB7206C", "U402", "USB7206C", hub_nets,
             datasheet="https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB7206C-Data-Sheet-DS00003850A.pdf",
             desc="6-port USB 3.2 Gen 2 hub, 100-pin VQFN, FlexConnect"),
        Part("CRYSTAL", "Y401", "40 MHz", {"1": "MCU_XTAL_P", "2": "MCU_XTAL_N"}, desc="MCU 40 MHz crystal"),
        Part("CRYSTAL", "Y402", "25 MHz", {"1": "HUB_XTALI", "2": "HUB_XTALO"}, desc="Hub 25 MHz crystal (mandatory)"),
        Part("R", "R401", "10 kΩ", {"1": "+3V3", "2": "MCU_EN"}, desc="CHIP_PU pull-up"),
        Part("C", "C401", "1 µF", {"1": "MCU_EN", "2": "GND"}, desc="CHIP_PU capacitor"),
        Part("R", "R402", "10 kΩ", {"1": "+3V3", "2": "MCU_IO0"}, desc="GPIO0 strapping pull-up"),
        Part("C", "C402", "15 pF", {"1": "MCU_XTAL_P", "2": "GND"}, desc="XTAL_P load capacitor"),
        Part("C", "C403", "15 pF", {"1": "MCU_XTAL_N", "2": "GND"}, desc="XTAL_N load capacitor"),
        Part("C", "C404", "10 µF", {"1": "+3V3", "2": "GND"}, desc="MCU supply capacitor"),
        Part("C", "C405", "0.1 µF", {"1": "+3V3", "2": "GND"}, desc="MCU supply capacitor"),
        Part("C", "C406", "1 µF", {"1": "VDD_SPI", "2": "GND"}, desc="VDD_SPI capacitor"),
        Part("R", "R403", "10 kΩ", {"1": "+3V3", "2": "HUB_RESET_N"}, desc="HUB RESET_N pull-up"),
        Part("C", "C407", "1 µF", {"1": "HUB_RESET_N", "2": "GND"}, desc="HUB RESET_N capacitor"),
        Part("C", "C408", "18 pF", {"1": "HUB_XTALI", "2": "GND"}, desc="Hub crystal capacitor"),
        Part("C", "C409", "18 pF", {"1": "HUB_XTALO", "2": "GND"}, desc="Hub crystal capacitor"),
        Part("R", "R404", "10 kΩ", {"1": "HUB_SPI_CLK", "2": "GND"}, desc="SPI_CLK driven low at reset"),
        Part("R", "R405", "200 kΩ", {"1": "HUB_SPI_CE_N", "2": "GND"}, desc="CFG_NON_REM 200 kΩ pull-down (all ports removable)"),
        Part("R", "R406", "10 kΩ", {"1": "HUB_SPI_D0", "2": "GND"}, desc="CFG_BC_EN strap resistor"),
        Part("R", "R407", "12.0 kΩ", {"1": "HUB_RBIAS", "2": "GND"}, desc="RBIAS resistor (12.0 kΩ ±1%)"),
        Part("R", "R408", "10 kΩ", {"1": "+3V3", "2": "HUB_TEST1"}, desc="TEST1 pull-up"),
        Part("R", "R409", "10 kΩ", {"1": "+3V3", "2": "HUB_TEST2"}, desc="TEST2 pull-up"),
        Part("R", "R410", "10 kΩ", {"1": "+3V3", "2": "HUB_TEST3"}, desc="TEST3 pull-up"),
        Part("R", "R411", "43 kΩ", {"1": "CH1_VBUS", "2": "HUB_VBUS_MON"}, desc="VBUS_MON_UP divider top (43 kΩ)"),
        Part("R", "R412", "49.9 kΩ", {"1": "HUB_VBUS_MON", "2": "GND"}, desc="VBUS_MON_UP divider bottom (49.9 kΩ)"),
        Part("R", "R413", "10 kΩ", {"1": "+3V3", "2": "HUB_DS3_DM"}, desc="Unused DS3 D- pull-up"),
        Part("R", "R414", "10 kΩ", {"1": "+3V3", "2": "HUB_DS4_DM"}, desc="Unused DS4 D- pull-up"),
        Part("R", "R415", "10 kΩ", {"1": "+3V3", "2": "HUB_DS5_DM"}, desc="Unused DS5 D- pull-up"),
        Part("R", "R416", "10 kΩ", {"1": "+3V3", "2": "HUB_DS6_DM"}, desc="Unused port 6 D- pull-up"),
        Part("C", "C410", "10 µF", {"1": "+3V3", "2": "GND"}, desc="Hub VDD33 capacitor"),
        Part("C", "C411", "10 µF", {"1": "+3V3", "2": "GND"}, desc="Hub VDD33 capacitor"),
        Part("C", "C412", "0.1 µF", {"1": "+3V3", "2": "GND"}, desc="Hub VDD33 capacitor"),
        Part("C", "C413", "0.1 µF", {"1": "+3V3", "2": "GND"}, desc="Hub VDD33 capacitor"),
        Part("C", "C414", "0.1 µF", {"1": "+3V3", "2": "GND"}, desc="Hub VDD33 capacitor"),
        Part("C", "C415", "0.1 µF", {"1": "+3V3", "2": "GND"}, desc="Hub VDD33 capacitor"),
        Part("C", "C416", "4.7 µF", {"1": "HUB_VCORE", "2": "GND"}, desc="Hub VCORE capacitor"),
        Part("C", "C417", "4.7 µF", {"1": "HUB_VCORE", "2": "GND"}, desc="Hub VCORE capacitor"),
        Part("R", "R417", "4.7 kΩ", {"1": "+3V3", "2": "OLED_SCL"}, desc="OLED I2C pull-up"),
        Part("R", "R418", "4.7 kΩ", {"1": "+3V3", "2": "OLED_SDA"}, desc="OLED I2C pull-up"),
        Part("C", "C418", "10 µF", {"1": "+3V3", "2": "GND"}, desc="OLED supply capacitor"),
        Part("C", "C419", "0.1 µF", {"1": "+3V3", "2": "GND"}, desc="OLED supply capacitor"),
        Part("CONN_4", "J401", "OLED 1.3 inch",
             {"1": "GND", "2": "+3V3", "3": "OLED_SCL", "4": "OLED_SDA"},
             desc="1.3 inch 128x64 OLED module (SSD1306/SH1106), I2C 0x3C/0x3D"),
        Part("CONN_6", "J402", "DEBUG / USB",
             {"1": "GND", "2": "MCU_USB_DN", "3": "MCU_USB_DP", "4": "MCU_TXD",
              "5": "MCU_RXD", "6": "+3V3"},
             desc="MCU debug header: USB D+/D-, UART, 3.3 V"),
    )
    return sh


def sheet_501():
    sh = Sheet("501", "ব্যাটারি-প্যাক BMS ইন্টারফেস — BQ76952, প্যাক কানেক্টর, NTC", "A3")
    sh.note(
        "BQ76952 প্যাকের ভিতরে (DEC-049): U501 এখানে রেফারেন্স হিসেবে আঁকা — মডিউল PCB-তে নয়।",
        "BQ76952 ৪৮ পিন TQFP (TI SLUSE13B): VC0–VC16 প্রতি-সেল; SRP/SRN Kelvin; SCL/SDA/ALERT → J501।",
        "J501: 1 GND · 2 BMS_SCL · 3 BMS_SDA · 4 BMS_ALERT · 5 BMS_REG3V3 · 6 PACK_NTC।",
        "R502/R503 3.3 kΩ I2C পুল-আপ BMS_REG3V3-এ; R504 10 kΩ ALERT পুল-আপ; C502 BMS_REG3V3 ক্যাপ।",
        "মডিউল-পাশের NTC: TH501 103AT + R501 10 kΩ (+3V3) + C501; PACK_NTC নেট।",
        "BMS_REG18 (pin 24) ক্যাপ 2.2 µF; CP1 (pin 46) ক্যাপ 1 µF BAT (pin 47)-এ।",
    )
    bq76952_nets = {
        "1": "PACK_CELL15", "2": "PACK_CELL14", "3": "PACK_CELL13", "4": "PACK_CELL12",
        "5": "PACK_CELL11", "6": "PACK_CELL10", "7": "PACK_CELL9", "8": "PACK_CELL8",
        "9": "PACK_CELL7", "10": "PACK_CELL6", "11": "PACK_CELL5", "12": "PACK_CELL4",
        "13": "PACK_CELL3", "14": "PACK_CELL2", "15": "PACK_CELL1", "16": "PACK_CELL0",
        "17": "GND", "18": "BMS_SRP", "19": None, "20": "BMS_SRN", "21": None,
        "22": None, "23": None, "24": "BMS_REG18", "25": "BMS_ALERT", "26": "BMS_SCL",
        "27": "BMS_SDA", "28": None, "29": None, "30": None, "31": None, "32": None,
        "33": None, "34": "BMS_REG2", "35": "BMS_REG3V3", "36": "PACK_BAT", "37": None,
        "38": None, "39": None, "40": None, "41": None, "42": None, "43": None,
        "44": None, "45": None, "46": "BMS_CP1", "47": "PACK_BAT", "48": "PACK_CELL16",
    }
    sh.add(
        Part("BQ76952", "U501", "BQ76952", bq76952_nets,
             datasheet="https://www.ti.com/lit/ds/symlink/bq76952.pdf",
             desc="3S-16S battery monitor and protector (in pack, reference only)"),
        Part("CONN_6", "J501", "PACK BMS IF",
             {"1": "GND", "2": "BMS_SCL", "3": "BMS_SDA", "4": "BMS_ALERT",
              "5": "BMS_REG3V3", "6": "PACK_NTC"},
             desc="Battery-pack BMS interface connector"),
        Part("R", "R502", "3.3 kΩ", {"1": "BMS_REG3V3", "2": "BMS_SCL"}, desc="I2C pull-up"),
        Part("R", "R503", "3.3 kΩ", {"1": "BMS_REG3V3", "2": "BMS_SDA"}, desc="I2C pull-up"),
        Part("R", "R504", "10 kΩ", {"1": "BMS_REG3V3", "2": "BMS_ALERT"}, desc="ALERT pull-up"),
        Part("C", "C502", "4.7 µF", {"1": "BMS_REG3V3", "2": "GND"}, desc="BMS 3.3 V rail capacitor"),
        Part("C", "C503", "4.7 µF", {"1": "BMS_REG2", "2": "GND"}, desc="REG2 capacitor"),
        Part("C", "C504", "2.2 µF", {"1": "BMS_REG18", "2": "GND"}, desc="REG18 capacitor"),
        Part("C", "C505", "1 µF", {"1": "BMS_CP1", "2": "PACK_BAT"}, desc="CP1 charge-pump capacitor"),
        Part("NTC", "TH501", "103AT-2", {"1": "PACK_NTC", "2": "GND"}, desc="Module-side pack NTC"),
        Part("R", "R501", "10 kΩ", {"1": "+3V3", "2": "PACK_NTC"}, desc="Module-side NTC bias"),
        Part("C", "C501", "0.1 µF", {"1": "PACK_NTC", "2": "GND"}, desc="Module-side NTC filter"),
    )
    return sh


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def build_library():
    lib = Library()
    std_symbols(lib)
    add_box(lib, "XT90", [("1", "+"), ("2", "-")], [], ref="J",
            desc="XT90 battery connector")
    add_box(lib, "USB_C_24P", USB_C_PINS, [], ref="J",
            desc="USB Type-C receptacle, 24-pin")
    add_box(lib, "USB_A_5A",
            [("1", "VBUS"), ("2", "D-"), ("3", "D+"), ("4", "GND"), ("5", "SHIELD")], [],
            ref="J", desc="USB Type-A receptacle, 5 A VBUS")
    add_box(lib, "CONN_4",
            [("1", "GND"), ("2", "VCC"), ("3", "SCL"), ("4", "SDA")], [], ref="J",
            desc="4-pin I2C connector")
    add_box(lib, "CONN_6",
            [("1", "1"), ("2", "2"), ("3", "3"), ("4", "4"), ("5", "5"), ("6", "6")], [],
            ref="J", desc="6-pin connector")
    add_box(lib, "BQ25756", BQ25756_L, BQ25756_R, ref="U",
            ds="https://www.ti.com/lit/ds/symlink/bq25756.pdf",
            desc="Bidirectional synchronous buck-boost charger controller, VQFN-36")
    add_box(lib, "TPS25751D", TPS25751D_L, TPS25751D_R, ref="U",
            ds="https://www.ti.com/lit/ds/symlink/tps25751.pdf",
            desc="USB Type-C and USB PD controller, 38-pin QFN")
    add_box(lib, "TPS55288", TPS55288_L, TPS55288_R, ref="U",
            ds="https://www.ti.com/lit/ds/symlink/tps55288.pdf",
            desc="36 V, 16 A buck-boost converter with I2C, 26-pin VQFN-HR")
    add_box(lib, "BQ76952", BQ76952_L, BQ76952_R, ref="U",
            ds="https://www.ti.com/lit/ds/symlink/bq76952.pdf",
            desc="3S-16S battery monitor and protector, TQFP-48")
    add_box(lib, "ESP32_S3", ESP32S3_L, ESP32S3_R, ref="U",
            ds="https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf",
            desc="ESP32-S3 dual-core LX7 MCU, QFN56")
    add_box(lib, "USB7206C", USB7206C_L, USB7206C_R, ref="U",
            ds="https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB7206C-Data-Sheet-DS00003850A.pdf",
            desc="6-port USB 3.2 Gen 2 controller hub, 100-pin VQFN")
    add_box(lib, "CAT24C512",
            [("1", "A0"), ("2", "A1"), ("3", "A2"), ("4", "VSS"), ("5", "SDA"),
             ("6", "SCL"), ("7", "WP"), ("8", "VCC")], [], ref="U",
            desc="I2C EEPROM 512 kbit")
    add_box(lib, "HUSB382", HUSB382_PINS[:12], HUSB382_PINS[12:], ref="U",
            desc="USB Type-C / Type-A fast-charge controller, QFN-32L (pin numbers provisional)")
    return lib


def main():
    lib = build_library()
    os.makedirs(OUTDIR, exist_ok=True)
    sheets = [sheet_101(), usbc_channel(1), usbc_channel(2), usbc_channel(3),
              usb_a_channel(1), usb_a_channel(2), usb_a_channel(3), sheet_401(), sheet_501()]

    written = []
    for i, sh in enumerate(sheets):
        text, stats = emit_sheet(sh, lib, i + 2)
        path = os.path.join(OUTDIR, sh.file)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        written.append((sh.file, stats))
        flag = "OVERFLOW" if stats["overflow"] else "ok"
        print("%-24s parts=%3d wires=%3d labels=%3d nc=%3d %s h=%s %s"
              % (sh.file, stats["parts"], stats["wires"], stats["labels"], stats["nc"],
                 stats["paper"], stats["height"], flag))

    with open(os.path.join(OUTDIR, PROJECT + ".kicad_sch"), "w", encoding="utf-8") as fh:
        fh.write(emit_root(sheets))
    with open(os.path.join(OUTDIR, PROJECT + ".kicad_pro"), "w", encoding="utf-8") as fh:
        fh.write(emit_project(sheets))
    with open(os.path.join(OUTDIR, PROJECT + ".kicad_sym"), "w", encoding="utf-8") as fh:
        fh.write(emit_kicad_sym(lib))
    with open(os.path.join(OUTDIR, "sym-lib-table"), "w", encoding="utf-8") as fh:
        fh.write(emit_sym_lib_table())

    print("wrote %d sheets + root + project + symbol library to %s"
          % (len(sheets), os.path.relpath(OUTDIR, ROOT)))


if __name__ == "__main__":
    main()
