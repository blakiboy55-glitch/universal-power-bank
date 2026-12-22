# ০৯ — ডেলিভারেবল স্ট্যাটাস ও খোলা কাজ

**প্রকল্প:** সর্বজনীন স্মার্ট পাওয়ার ব্যাংক মডিউল
**নথি আইডি:** USPB-P1-STA-001
**Rev:** 1.0 · **তারিখ:** 2026-12-22

## ১. তিন ধরনের স্কিমেটিক — বর্তমান অবস্থা

### TYPE 1 — PROFESSIONAL PDF SCHEMATIC

| ফাইল | পৃষ্ঠা | সাইজ | অবস্থা |
|---|---|---|---|
| `01-PDF-Schematics/Complete-Schematic.pdf` | ১০ (রুট + ৯ শিট) | A3/A2 | ✅ KiCad ৮.০.৯-এর `kicad-cli` এক্সপোর্ট; রেন্ডার যাচাইকৃত |
| `01-PDF-Schematics/Input-Architecture.pdf` | ৩ | A3 | ⚠️ আগের হাতে-আঁকা খসড়া (0.1) — KiCad এক্সপোর্ট নয় |
| `01-PDF-Schematics/Output-Architecture.pdf` | ৩ | A3 | ⚠️ আগের হাতে-আঁকা খসড়া (0.1) |
| `01-PDF-Schematics/IC-Pinout-Guide.pdf` | ৪ | A3 | ⚠️ আগের হাতে-আঁকা খসড়া (0.1) |

**নোট:** এখন TYPE 1-এর প্রধান ডেলিভারেবল হলো KiCad এক্সপোর্ট করা `Complete-Schematic.pdf` — ১০ পাতা: রুট শিট + UPB-SCH-101, 201, 202, 203, 301, 302, 303, 401, 501। আগের তিনটি PDF (0.1) ইতিহাসের জন্য রাখা।

### TYPE 2 — VISUAL SCHEMATIC FILES

| ফরম্যাট | অবস্থা |
|---|---|
| SVG | ✅ ১০টি: `02-Visual-Schematics/SVG/UPB-PowerBank-UPB-SCH-101.svg` … `-501.svg` ও `UPB-PowerBank.svg` (KiCad `kicad-cli sch export svg`) |
| PNG | ✅ ১০টি: `02-Visual-Schematics/PNG/UPB-PowerBank-UPB-SCH-101.png` … `-501.png` ও `UPB-PowerBank-Root.png` — ৬০০০ px চওড়া, সাদা ব্যাকগ্রাউন্ড (`rsvg-convert`) |

### TYPE 3 — EDITABLE SOURCE

| ফাইল | অবস্থা |
|---|---|
| KiCad ৮.০ নেটিভ সোর্স | ✅ `03-Editable-Source/KiCad/`: `UPB-PowerBank.kicad_pro`, `UPB-PowerBank.kicad_sch` (রুট, ৯টি hierarchical sheet), `UPB-SCH-101 … 501.kicad_sch` (৯টি), `UPB-PowerBank.kicad_sym` (সিম্বল লাইব্রেরি), `sym-lib-table` |
| জেনারেটর | ✅ `tools/kicad/gen.py` — এক ডেটা মডেল থেকে সব ফাইল; `github.com/blakiboy55-glitch/universal-power-bank` পাবলিক রেপোতে GitHub Actions চালায় |
| EDA যাচাই | ✅ **kicad-cli ERC (KiCad ৮.০.৯): ০ ত্রুটি, ০ সতর্কতা, ০ বার্তা** (রুট + ৯ শিট) |
| KiCad-এ খুলে সম্পাদনা | ⚠️ GUI-তে খুলে দেখা হয়নি — Actions-এ kicad-cli দিয়ে পার্স/ERC/এক্সপোর্ট হয়েছে |

**BOM ও নেটলিস্ট:** `04-Component-Library/UPB-BOM.csv` (KiCad BOM এক্সপোর্ট) ও `06-Engineering-Documentation/UPB-Netlist.net` (KiCad নেটলিস্ট, ৩৫০ KB)।

## ২ক. পিন-বাই-পিন কানেকশন মাস্টার লিস্ট (PDF)

| ফাইল | অবস্থা |
|---|---|
| `07-Pin-Connection-Map/UPB-Pin-Connection-Map.pdf` | ✅ তৈরি — WeasyPrint + Noto Sans Bengali; ৩৩৭ কম্পোনেন্ট · ১৩৪৫ পিন · ৪৪২ নেট (৩০৩ সংযুক্ত + ১৩৯ NC); Cover, কম্পোনেন্ট সারসংক্ষেপ, প্রতি শিটের প্রতি কম্পোনেন্টের পিন টেবিল (পিন নম্বর, নাম, ধরন, নেট, সংযুক্ত পিন “+” চিহ্নে), নেট-ভিত্তিক সূচি ও NC তালিকা |
| `07-Pin-Connection-Map/UPB-Pin-Connection-Map.html` | ✅ একই তথ্য, ব্রাউজারে |
| `tools/kicad/pinmap.py` | ✅ নেটলিস্ট পার্স করে HTML বানায়; WeasyPrint PDF বানায় GitHub Actions-এ (`.github/workflows/pinmap.yml`) |

## ২. যা এই রিভিশনে করা হয়েছে

1. KiCad ৮.০ নেটিভ স্কিমেটিক জেনারেটর `tools/kicad/gen.py` — ৯ শিট, প্রতিটি IC-এর যাচাইকৃত পিন টেবিল, global label দিয়ে নেট, `no_connect` ফ্ল্যাগ।
2. `docs/10-kicad-pin-tables.md` — TPS25751D (৩৮), TPS55288 (২৬), BQ76952 (৪৮), ESP32-S3 (৫৭), USB7206C (১০০+pad), BQ25756 (৩৬+pad ৩৭), HUSB382 (নাম-ভিত্তিক) পিন টেবিল ও DEC-059–062।
3. GitHub Actions: `tools/kicad/gen.py` → `kicad-actions@v2.9-k8.0` ERC/PDF/SVG/BOM/netlist → `rsvg-convert` PNG → `exports` ব্রাঞ্চে কমিট।
4. সব এক্সপোর্ট `exports` ব্রাঞ্চ থেকে নামিয়ে `01`, `02`, `03`, `04`, `06` ফোল্ডারে বসানো।
5. পুরনো হাতে-আঁকা দুটি SVG সরানো (KiCad এক্সপোর্ট দিয়ে প্রতিস্থাপিত)।

## ৩. যা এখনো বাকি

| # | কাজ | কেন বাকি |
|---|---|---|
| 1 | শিটের ভিতরের শিরোনাম ও নোট ইংরেজিতে | KiCad-এর স্ট্রোক ফন্ট ও DejaVu Sans-এ বাংলা গ্লিফ নেই (বক্স দেখায়) — OPEN-030; বাংলা ব্যাখ্যা docs/09 ও docs/10-এ |
| 2 | TPS25751D-এর PP5V/VBUS (৫ V) রেলের উৎস | OPEN-025 (docs/10) |
| 3 | USB-C ফ্লিপ-অরিয়েন্টেশনের SS mux | OPEN-026 |
| 4 | TPS55288 FSW/MODE/CDC/ILIM/COMP ও HUSB382 OPTO/VFB/IFB মান | OPEN-027 |
| 5 | USB7206C-এর VCORE রেলের উৎস | OPEN-028 |
| 6 | ESP32-S3-এর SPI flash/PSRAM ও RF (LNA_IN) | OPEN-029 |
| 7 | PCB লেআউট | এই ধাপের বাইরে |
| 8 | ZIP প্যাকেজ | কোনো ZIP টুল নেই; EasyEDA/KiCad এক্সপোর্ট আলাদা ফোল্ডারে |

## ৪. সৎ সীমাবদ্ধতা

- **ERC পাস:** kicad-cli ERC (KiCad ৮.০.৯) ০ ত্রুটি/০ সতর্কতা দিয়েছে (শেষ রানে `global_label_dangling` warning "ignore" করা হয়েছে — এক-শিটের স্ট্যাটাস নেট)।
- **GUI যাচাই হয়নি:** KiCad GUI-তে খুলে সম্পাদনা করা হয়নি; Actions-এ ক্লি দিয়ে যাচাই।
- **বাংলা গ্লিফ:** KiCad স্ট্রোক ফন্ট ও DejaVu Sans-এ বাংলা গ্লিফ নেই; তাই শিটের শিরোনাম/নোট ইংরেজি (OPEN-030)।
- **HUSB382 পিন নম্বর provisional:** পাবলিক ডেটাশিটে নেই।
- **A2 পৃষ্ঠা:** শিট 201–203 ও 401 A2-তে (দুটি PDF রাইটার A3 পর্যন্তই দিত)।
