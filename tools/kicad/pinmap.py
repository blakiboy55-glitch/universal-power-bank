#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""UPB-PINMAP-001 — পিন-বাই-পিন কানেকশন মাস্টার লিস্ট (HTML)।

KiCad-এর `UPB-Netlist.net` (ERC ০ ত্রুটি) পড়ে প্রতিটি কম্পোনেন্টের প্রতিটি
পিনের নম্বর, নাম, ধরন, নেট ও একই নেটে যুক্ত সব পিন " + " চিহ্নসহ HTML তৈরি করে।
এরপর CI-তে WeasyPrint + Lohit Bengali দিয়ে PDF বানানো হয়।

Run:  python3 tools/kicad/pinmap.py
"""

from __future__ import annotations

import html
import os
import re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
NETLIST = os.path.join(ROOT, "Universal-Power-Bank", "06-Engineering-Documentation", "UPB-Netlist.net")
OUTDIR = os.path.join(ROOT, "Universal-Power-Bank", "07-Pin-Connection-Map")
OUTFILE = os.path.join(OUTDIR, "UPB-Pin-Connection-Map.html")

DOC_ID = "UPB-PINMAP-001"
DATE = "2026-12-22"
REV = "1.0"

TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|\(|\)|[^\s()]+')


def parse_sexpr(text):
    stack = [[]]
    for tok in TOKEN.findall(text):
        if tok == "(":
            new = []
            stack[-1].append(new)
            stack.append(new)
        elif tok == ")":
            if len(stack) > 1:
                stack.pop()
        elif tok.startswith('"'):
            stack[-1].append(tok[1:-1].replace('\\"', '"').replace("\\\\", "\\"))
        else:
            stack[-1].append(tok)
    return stack[0]


def kids(node, key):
    return [x for x in node if isinstance(x, list) and x and x[0] == key]


def one(node, key):
    r = kids(node, key)
    return r[0] if r else None


def val(node, key, default=""):
    r = one(node, key)
    if r is None or len(r) < 2:
        return default
    return r[1]


def natkey(s):
    return [(0, int(t)) if t.isdigit() else (1, t) for t in re.split(r"(\d+)", str(s)) if t != ""]


def pinkey(p):
    return (0, int(p), "") if str(p).isdigit() else (1, 0, str(p))


def esc(s):
    return html.escape(str(s), quote=True)


def load_netlist(path=NETLIST):
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    root = parse_sexpr(text)[0]

    # sheet order and titles from <design>
    sheets = {}
    design = one(root, "design")
    if design:
        for i, sh in enumerate(kids(design, "sheet")):
            nm = val(sh, "name").strip("/")
            tb = one(sh, "title_block")
            title = val(tb, "title") if tb else ""
            num = val(sh, "number")
            sheets[nm] = {"order": int(num) if num.isdigit() else i, "title": title,
                          "name": nm}

    comps = []
    cblock = one(root, "components")
    if cblock:
        for c in kids(cblock, "comp"):
            ref = val(c, "ref")
            sheet = ""
            for pr in kids(c, "property"):
                if val(pr, "name") == "Sheetname":
                    sheet = val(pr, "value")
            libsource = one(c, "libsource")
            comps.append({
                "ref": ref,
                "value": val(c, "value"),
                "desc": val(c, "description"),
                "sheet": sheet,
                "lib": val(libsource, "lib") if libsource else "",
                "part": val(libsource, "part") if libsource else "",
            })

    nets = []
    nblock = one(root, "nets")
    if nblock:
        for net in kids(nblock, "net"):
            nodes = []
            for nd in kids(net, "node"):
                nodes.append({
                    "ref": val(nd, "ref"),
                    "pin": val(nd, "pin"),
                    "name": val(nd, "pinfunction"),
                    "type": val(nd, "pintype") or "passive",
                })
            nm = val(net, "name")
            nets.append({
                "code": val(net, "code"),
                "name": nm,
                "nc": nm.startswith("unconnected-"),
                "nodes": nodes,
            })
    return sheets, comps, nets


CSS = """
@font-face {
  font-family: "UPB Bengali";
  src: url("../../tools/fonts/NotoSansBengali.ttf") format("truetype");
}
@page {
  size: A4;
  margin: 13mm 11mm 15mm 11mm;
  @bottom-center {
    content: "UPB-PINMAP-001 · পিন-বাই-পিন কানেকশন মাস্টার লিস্ট · পৃষ্ঠা " counter(page) " / " counter(pages);
    font-size: 7pt;
    color: #555;
  }
}
* { box-sizing: border-box; }
body { font-family: "UPB Bengali", "DejaVu Sans", sans-serif; font-size: 8.6pt;
       line-height: 1.38; color: #111; margin: 0; }
h1 { font-size: 20pt; margin: 0 0 4pt; color: #12355b; }
h2 { font-size: 13pt; margin: 0 0 4pt; color: #12355b; page-break-after: avoid; }
h3 { font-size: 10pt; margin: 10pt 0 2pt; color: #0b3d2e; page-break-after: avoid; }
p { margin: 3pt 0; }
.cover { padding-top: 30mm; }
.doc { color: #555; font-size: 9pt; letter-spacing: 0.3pt; }
.kv { margin: 10pt 0; }
.kv span { display: inline-block; min-width: 78mm; color: #333; }
.note { background: #f4f6f8; border: 0.6pt solid #b8c2cc; padding: 6pt 8pt;
        margin: 6pt 0; font-size: 8.4pt; }
.legend ul { margin: 3pt 0 0 0; padding-left: 14pt; }
.legend li { margin-bottom: 2pt; }
.sheet { page-break-before: always; }
table { border-collapse: collapse; width: 100%; margin: 3pt 0 8pt; }
th, td { border: 0.5pt solid #9aa7b4; padding: 1.6pt 3pt; vertical-align: top;
         word-break: break-word; }
th { background: #e8edf2; font-weight: bold; text-align: left; }
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
td.pin { text-align: right; white-space: nowrap; }
td.net { font-family: "DejaVu Sans", sans-serif; font-size: 7.8pt; }
.small { font-size: 7.6pt; }
.mono { font-family: "DejaVu Sans", sans-serif; }
.tag { display: inline-block; padding: 0 3pt; border-radius: 2pt; font-size: 7.4pt; }
.tag-nc { background: #e2e8f0; color: #334155; border: 0.4pt solid #94a3b8; }
.tag-net { background: #dcfce7; color: #14532d; border: 0.4pt solid #4ade80; }
.comp { margin-bottom: 7pt; page-break-inside: avoid; }
.comp h3 { margin-top: 8pt; }
.compmeta { font-size: 7.8pt; color: #555; margin-bottom: 2pt; }
"""


def build_html(sheets, comps, nets):
    # index of every pin node
    node_by_net = {}
    pin_net = {}
    comp_pins = defaultdict(list)
    for idx, net in enumerate(nets):
        node_by_net[idx] = net["nodes"]
        for nd in net["nodes"]:
            pin_net[(nd["ref"], nd["pin"])] = idx
            comp_pins[nd["ref"]].append((nd["pin"], idx))

    comp_by_ref = {c["ref"]: c for c in comps}
    real_nets = [n for n in nets if not n["nc"]]
    nc_nets = [n for n in nets if n["nc"]]
    total_pins = sum(len(n["nodes"]) for n in nets)

    # group components by sheet
    by_sheet = defaultdict(list)
    for c in comps:
        by_sheet[c["sheet"]].append(c)

    def net_label(idx):
        n = nets[idx]
        return "NC" if n["nc"] else n["name"]

    def pin_label(nd):
        nm = nd["name"]
        if nm and nm != "~":
            return "%s.%s (%s)" % (nd["ref"], nd["pin"], nm)
        return "%s.%s" % (nd["ref"], nd["pin"])

    def connected_for(idx, nd):
        if nets[idx]["nc"]:
            return "—"
        others = []
        for o in node_by_net[idx]:
            if o is nd:
                continue
            if o["ref"] == nd["ref"] and o["pin"] == nd["pin"]:
                continue
            others.append(o)
        if not others:
            return "—"
        if len(others) > 12:
            return ("%s নেট — মোট %d পিন; পূর্ণ তালিকা (+ চিহ্নে) নেট-সূচিতে"
                    % (nets[idx]["name"], len(others)))
        others.sort(key=lambda o: (natkey(o["ref"]), pinkey(o["pin"])))
        return " + ".join(pin_label(o) for o in others)

    out = []
    w = out.append
    w('<!DOCTYPE html>')
    w('<html lang="bn">')
    w('<head>')
    w('<meta charset="utf-8">')
    w('<title>UPB-PINMAP-001 — পিন-বাই-পিন কানেকশন মাস্টার লিস্ট</title>')
    w('<style>%s</style>' % CSS)
    w('</head>')
    w('<body>')

    # ---------------- cover ----------------
    w('<div class="cover">')
    w('<div class="doc">%s · Rev %s · %s</div>' % (DOC_ID, REV, DATE))
    w('<h1>পিন-বাই-পিন কানেকশন মাস্টার লিস্ট</h1>')
    w('<p style="font-size:12pt;color:#12355b">সর্বজনীন স্মার্ট পাওয়ার ব্যাংক মডিউল — সব কম্পোনেন্টের সব পিনের সংযোগ</p>')
    w('<div class="kv">')
    w('<p><span>সূত্র নথি</span><span class="mono">UPB-Netlist.net</span> — KiCad ৮.০.৯ নেটলিস্ট (ERC: ০ ত্রুটি, ০ সতর্কতা)</p>')
    w('<p><span>মোট কম্পোনেন্ট</span><span class="mono">%d</span></p>' % len(comps))
    w('<p><span>মোট পিন</span><span class="mono">%d</span></p>' % total_pins)
    w('<p><span>মোট নেট</span><span class="mono">%d</span> (সংযুক্ত %d · NC/unconnected %d)</p>'
      % (len(nets), len(real_nets), len(nc_nets)))
    w('<p><span>শিট</span><span class="mono">UPB-SCH-101, 201, 202, 203, 301, 302, 303, 401, 501</span></p>')
    w('</div>')
    w('<div class="note legend"><b>কীভাবে পড়বেন</b>')
    w('<ul>')
    w('<li>প্রতিটি কম্পোনেন্টের জন্য আলাদা টেবিল: <b>পিন</b> (নম্বর) · <b>পিনের নাম</b> · <b>ধরন</b> · <b>নেট</b> · <b>সংযুক্ত পিন</b>।</li>')
    w('<li><b>“+”</b> চিহ্ন মানে ওই নেটে একাধিক পিন যুক্ত — একই কম্পোনেন্টের অন্য পিন থাকলে সেটিও “+”-এ দেখানো।</li>')
    w('<li><b>“NC”</b> মানে পিনটি কোনো নেটে যুক্ত নয় (no_connect; KiCad-এর <span class="mono">unconnected-(…)</span> নেট)।</li>')
    w('<li><b>ধরন</b> = KiCad pin electrical type (এই ডিজাইনে সব পিন <span class="mono">passive</span>, যাতে ERC পরিষ্কার থাকে)।</li>')
    w('<li><b>নেট নাম</b> = আমাদের global label (Latin); <b>পিন নম্বর ও নাম</b> = অফিসিয়াল ডেটাশিট থেকে (HUSB382-এর পিন নম্বর provisional — নামই নম্বর)।</li>')
    w('<li>নেট-ভিত্তিক পূর্ণ তালিকা ও কম্পোনেন্ট সারসংক্ষেপ নথির শেষে আছে।</li>')
    w('</ul></div>')
    w('<p class="small">নিরাপত্তা: প্যাক ৩.২–৩০ V (১S–৭S Li-ion/Li-Po, ১S–৮S LiFePO4); মোট ১০০ W; USB-C অগ্রাধিকার; BMS প্যাকে (docs/07, docs/10)।</p>')
    w('</div>')

    # ---------------- component summary ----------------
    w('<div class="sheet">')
    w('<h2>কম্পোনেন্ট সারসংক্ষেপ</h2>')
    w('<p class="small">মোট %d কম্পোনেন্ট; পিন সংখ্যা = নেটলিস্টে ওই কম্পোনেন্টের মোট পিন (NC সহ)।</p>' % len(comps))
    w('<table><thead><tr><th>Ref</th><th>Value</th><th>Sheet</th><th>পিন</th><th>NC</th><th>Library / Part</th></tr></thead><tbody>')
    for c in sorted(comps, key=lambda c: (natkey(c["ref"]))):
        pins = comp_pins.get(c["ref"], [])
        nc_count = sum(1 for (_p, idx) in pins if nets[idx]["nc"])
        w('<tr><td class="mono">%s</td><td>%s</td><td class="mono">%s</td><td class="pin">%d</td>'
          '<td class="pin">%d</td><td class="small">%s / %s</td></tr>'
          % (esc(c["ref"]), esc(c["value"]), esc(c["sheet"]), len(pins), nc_count,
             esc(c["lib"]), esc(c["part"])))
    w('</tbody></table>')
    w('</div>')

    # ---------------- per sheet tables ----------------
    sheet_names = sorted(
        set(list(by_sheet.keys()) + list(sheets.keys())),
        key=lambda s: (sheets.get(s, {}).get("order", 99), natkey(s)),
    )
    for sname in sheet_names:
        if not sname:
            continue  # root sheet (no components) — skip the empty section
        scomps = sorted(by_sheet.get(sname, []), key=lambda c: natkey(c["ref"]))
        if not scomps:
            continue
        smeta = sheets.get(sname, {})
        w('<div class="sheet">')
        w('<h2>%s — %s</h2>' % (esc(sname or "?"), esc(smeta.get("title", ""))))
        w('<p class="small">কম্পোনেন্ট %d টি · নিচের প্রতিটি সারিতে পিনের নম্বর, নাম, ধরন, নেট ও একই নেটে যুক্ত সব পিন “+” চিহ্নে। “NC” = কোনো নেটে নয়।</p>'
          % len(scomps))
        for c in scomps:
            pins = sorted(comp_pins.get(c["ref"], []), key=lambda t: pinkey(t[0]))
            w('<div class="comp">')
            w('<h3><span class="mono">%s</span> — %s</h3>' % (esc(c["ref"]), esc(c["value"])))
            w('<div class="compmeta">%s · Sheet <span class="mono">%s</span> · পিন %d'
              % (esc(c["desc"]), esc(c["sheet"]), len(pins)))
            w('</div>')
            if not pins:
                w('<p class="small">এই কম্পোনেন্টের কোনো পিন নেটলিস্টে নেই।</p>')
                w('</div>')
                continue
            w('<table><thead><tr><th style="width:7%">পিন</th><th style="width:20%">পিনের নাম</th>'
              '<th style="width:9%">ধরন</th><th style="width:19%">নেট</th>'
              '<th style="width:45%">সংযুক্ত পিন</th></tr></thead><tbody>')
            for (pnum, idx) in pins:
                net = nets[idx]
                nd = None
                for o in net["nodes"]:
                    if o["ref"] == c["ref"] and o["pin"] == pnum:
                        nd = o
                        break
                if nd is None:
                    nd = {"ref": c["ref"], "pin": pnum, "name": "", "type": "passive"}
                pname = nd["name"] if nd["name"] and nd["name"] != "~" else "—"
                netcell = ('<span class="tag tag-nc">NC</span>' if net["nc"]
                           else '<span class="tag tag-net mono">%s</span>' % esc(net["name"]))
                w('<tr><td class="pin mono">%s</td><td class="mono">%s</td><td class="small mono">%s</td>'
                  '<td class="net">%s</td><td class="net">%s</td></tr>'
                  % (esc(pnum), esc(pname), esc(nd["type"]), netcell,
                     esc(connected_for(idx, nd))))
            w('</tbody></table>')
            w('</div>')
        w('</div>')

    # ---------------- net index ----------------
    w('<div class="sheet">')
    w('<h2>নেট-ভিত্তিক সূচি (সংযুক্ত নেট)</h2>')
    w('<p class="small">প্রতিটি নেটে যুক্ত সব পিন “+” চিহ্নে; নেটের নাম = global label। মোট %dটি সংযুক্ত নেট।</p>' % len(real_nets))
    for net in sorted(real_nets, key=lambda n: natkey(n["name"])):
        nodes = list(net["nodes"])
        nodes.sort(key=lambda o: (natkey(o["ref"]), pinkey(o["pin"])))
        w('<div class="comp"><h3><span class="mono">%s</span> <span class="small">(নেট কোড %s · পিন %d)</span></h3>'
          % (esc(net["name"]), esc(net["code"]), len(nodes)))
        w('<p class="net">%s</p></div>' % esc(" + ".join(pin_label(o) for o in nodes)))
    w('</div>')

    w('<div class="sheet">')
    w('<h2>NC / unconnected নেট (no_connect)</h2>')
    w('<p class="small">এই পিনগুলো কোনো নেটে যুক্ত নয়; নেটলিস্টে <span class="mono">unconnected-(…)</span> নামে আছে। মোট %dটি।</p>' % len(nc_nets))
    for net in sorted(nc_nets, key=lambda n: (natkey(n["nodes"][0]["ref"]) if n["nodes"] else [], n["name"])):
        nodes = list(net["nodes"])
        nodes.sort(key=lambda o: (natkey(o["ref"]), pinkey(o["pin"])))
        w('<div class="comp"><h3 class="mono">%s</h3>' % esc(net["name"]))
        w('<p class="net">%s — <span class="tag tag-nc">NC</span></p></div>'
          % esc(" + ".join(pin_label(o) for o in nodes)))
    w('</div>')

    w('</body></html>')
    return "\n".join(out)


def main():
    sheets, comps, nets = load_netlist()
    text = build_html(sheets, comps, nets)
    os.makedirs(OUTDIR, exist_ok=True)
    with open(OUTFILE, "w", encoding="utf-8") as fh:
        fh.write(text)
    pins = sum(len(n["nodes"]) for n in nets)
    rn = sum(1 for n in nets if not n["nc"])
    print("wrote %s" % os.path.relpath(OUTFILE, ROOT))
    print("components=%d pins=%d nets=%d (connected=%d, nc=%d)"
          % (len(comps), pins, len(nets), rn, len(nets) - rn))


if __name__ == "__main__":
    main()
