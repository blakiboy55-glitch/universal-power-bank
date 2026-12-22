# ১০ — KiCad পিন টেবিল ও নতুন সিদ্ধান্ত

**প্রকল্প:** সর্বজনীন স্মার্ট পাওয়ার ব্যাংক মডিউল
**নথি আইডি:** USPB-P1-KIC-001
**Rev:** 1.0 · **তারিখ:** 2026-12-22
**উৎস:** `05-Datasheets/`-এর অফিসিয়াল ডেটাশিট ও `01-PDF-Schematics/IC-Pinout-Guide.pdf`

এই নথির সব পিন নম্বর ও নাম ডেটাশিট থেকে সরাসরি নেওয়া। যেখানে ডেটাশিট নম্বর দেয় না (HUSB382), সেখানে নম্বর বানানো হয়নি — পিনের নামই পিন-নম্বর হিসেবে ব্যবহার করা হয়েছে এবং "provisional" লেখা আছে।

## ১. নতুন সিদ্ধান্ত (DEC-059 – DEC-062)

| আইডি | বিষয় | সিদ্ধান্ত | কারণ |
|---|---|---|---|
| DEC-059 | ১S-এ ৬৫ W | প্রতি USB-C চ্যানেলে **১× BQ25756**; ১S-এ ~৫৫–৬০ W ডিরেটেড | BQ25756-এর কারেন্ট সীমা ~২০ A (K_ICHG = 50 A·kΩ, R 2.49 kΩ → ২০ A)। ৩.২ V-এ ২০ A ≈ ৬০ W; ৩.৭ V-এ ৬৫ W-এর উপরে। মোট ৩× BQ25756 + ৩× TPS55288 = ৬টি কনভার্টার (OPEN-024-এর ছোট বিকল্প)। OPEN-019 বন্ধ। |
| DEC-060 | USB-A ১S পাওয়ার | একক TPS55288; ১S-এ ডিরেটিং গ্রহণ | TPS55288 ১৬ A সুইচ, ৮ A আউটপুট-সীমা; ১S ৩.২ V-এ ৬৫–১০০ W পেতে ২০–৩১ A দরকার — তাই ১S-এ ডিরেটেড (~৪৫–৫১ W), ২S+ তে ১০০ W-এর লক্ষ্য। OPEN-023 বন্ধ। |
| DEC-061 | USB-C ডেটা টপোলজি (৩× USB 3.2 Gen2) | **USB7206C** হাব: UP → USB-C ১; DS1 → USB-C ২; DS2 → USB-C ৩; FlexConnect-এ ভূমিকা বদলানো যাবে | DS00003850A: ৫টি USB 3.2 Gen2 ডাউনস্ট্রিম + ১টি USB 2.0 ডাউনস্ট্রিম পোর্ট; FlexConnect-এ আপস্ট্রিম ও ডাউনস্ট্রিম ভূমিকা reversible। DS3–DS5 ও port 6 অব্যবহৃত (DP → 3.3 V, DM → 10 kΩ pull-up)। OPEN-021 বন্ধ (ফ্লিপ-অরিয়েন্টেশন mux OPEN-026-এ খোলা)। |
| DEC-062 | HUSB382 পিন নম্বর | পিনের নামই পিন-নম্বর; provisional | Hynetek-এর পাবলিক ১-পাতার সামারিতে শুধু ফাংশন পিন নাম আছে, QFN-32L পিন নম্বর নেই — কোনো নম্বর বানানো হয়নি। |

## ২. যাচাইকৃত পিন টেবিল

### ২.১ BQ25756 — ৩৬-পিন VQFN + pad 37 (TI SLUSEN5A)

| পিন | নাম | কাজ | পিন | নাম | কাজ |
|---|---|---|---|---|---|
| 1 | SCL | I²C ঘড়ি | 19 | HIDRV2 | Q4 boost HS গেট |
| 2 | SDA | I²C ডেটা | 20 | BTST2 | C 0.1 µF → SW2 |
| 3 | INT | ইন্টারাপ্ট | 21 | LODRV2 | Q3 boost LS গেট |
| 4 | STAT1 | স্ট্যাটাস | 22 | PGND | পাওয়ার গ্রাউন্ড |
| 5 | STAT2 | স্ট্যাটাস | 23 | DRV_SUP | REGN/10 V |
| 6 | PG | পাওয়ার গুড | 24 | REGN | 4.7 µF → PGND |
| 7 | CE | চার্জ এনাবল | 25 | LODRV1 | Q2 buck LS গেট |
| 8 | TS | NTC | 26 | BTST1 | C 0.1 µF → SW1 |
| 9 | ICHG | R 2.49 kΩ → ২০ A | 27 | HIDRV1 | Q1 buck HS গেট |
| 10 | ILIM_HIZ | R 5.23 kΩ | 28 | SW1 | L1a |
| 11 | FBG | PGND | 29 | ACN | 2 mΩ সেন্স − |
| 12 | FB | 1.82 MΩ / 100 kΩ | 30 | ACP | 2 mΩ সেন্স + |
| 13 | SRN | ৫ mΩ সেন্স − | 31 | NC | ফাঁকা |
| 14 | SRP | ৫ mΩ সেন্স + | 32 | VAC | ইনপুট/রিভার্স আউটপুট |
| 15 | NC | ফাঁকা | 33 | VAC | ইনপুট বায়াস, 1 µF → PGND |
| 16 | NC | ফাঁকা | 34 | ACUV | UV ডিভাইডার |
| 17 | PGND | পাওয়ার গ্রাউন্ড | 35 | ACOV | OV ডিভাইডার |
| 18 | SW2 | L1b | 36 | FSW_SYNC | R_FSW |
| 37 | PAD | থার্মাল প্যাড → PGND | | | |

### ২.২ TPS25751D — ৩৮-পিন QFN (TI SLVSH93A Table 5-1)

| পিন | নাম | পিন | নাম | পিন | নাম |
|---|---|---|---|---|---|
| 1 | LDO_3V3 | 14 | GND | 27 | GPIO5/USB_N/LD2 |
| 2 | ADCIN1 | 15 | DRAIN | 28 | CC1 |
| 3 | ADCIN2 | 16 | I2Cc_SDA | 29 | CC2 |
| 4 | LDO_1V5 | 17 | I2Cc_SCL | 30 | DRAIN |
| 5 | GPIO0 | 18 | I2Cc_IRQ | 31 | GND |
| 6 | GPIO1 | 19 | GPIO3 | 32 | VBUS (5 V আউটপুট) |
| 7 | GPIO2 | 20 | PPHV | 33 | VBUS (5 V আউটপুট) |
| 8 | I2Ct_SDA | 21 | PPHV | 34 | PP5V |
| 9 | I2Ct_SCL | 22 | PPHV | 35 | PP5V |
| 10 | I2Ct_IRQ | 23 | VBUS_IN | 36 | GPIO7 |
| 11 | GND | 24 | VBUS_IN | 37 | GPIO6 |
| 12 | GND | 25 | VBUS_IN | 38 | VIN_3V3 |
| 13 | GPIO11 | 26 | GPIO4/USB_P/LD1 | | |

### ২.৩ TPS55288 — ২৬-পিন VQFN-HR (TI SLVSF01B)

| পিন | নাম | পিন | নাম |
|---|---|---|---|
| 1 | DR1L | 14 | FB/INT |
| 2 | DR1H | 15 | MODE |
| 3 | VIN | 16 | CDC |
| 4 | EN/UVLO | 17 | ILIM |
| 5 | SCL | 18 | COMP |
| 6 | SDA | 19 | VCC |
| 7 | DITH/SYNC | 20 | BOOT2 |
| 8 | FSW | 21 | SW2 |
| 9 | PGND | 22 | BOOT1 |
| 10 | AGND | 23 | SW1 |
| 11 | VOUT | 24 | PGND |
| 12 | ISP | 25 | SW2 |
| 13 | ISN | 26 | VOUT |

### ২.৪ BQ76952 — ৪৮-পিন TQFP (TI SLUSE13B)

| পিন | নাম | পিন | নাম |
|---|---|---|---|
| 1–15 | VC15 … VC1 (ক্রমানুসারে) | 25 | ALERT |
| 16 | VC0 | 26 | SCL |
| 17 | VSS | 27 | SDA |
| 18 | SRP | 28 | HDQ |
| 19 | NC | 29 | CFETOFF |
| 20 | SRN | 30 | DFETOFF |
| 21 | TS1 | 31 | DCHG |
| 22 | TS2 | 32 | DDSG |
| 23 | TS3 | 33 | RST_SHUT |
| 24 | REG18 | 34 | REG2 |
| 35 | REG1 | 42 | PACK |
| 36 | REGIN | 43 | DSG |
| 37 | BREG | 44 | NC |
| 38 | FUSE | 45 | CHG |
| 39 | PDSG | 46 | CP1 |
| 40 | PCHG | 47 | BAT |
| 41 | LD | 48 | VC16 |

### ২.৫ ESP32-S3 — ৫৭-পিন QFN56 (Espressif v2.2, Table 2-1)

| পিন | নাম | পিন | নাম | পিন | নাম |
|---|---|---|---|---|---|
| 1 | LNA_IN | 21 | XTAL_32K_P | 41 | GPIO36 |
| 2, 3 | VDD3P3 | 22 | XTAL_32K_N | 42 | GPIO37 |
| 4 | CHIP_PU | 23 | GPIO17 | 43 | GPIO38 |
| 5–19 | GPIO0 … GPIO14 | 24 | GPIO18 | 44 | MTCK |
| 20 | VDD3P3_RTC | 25 | GPIO19 | 45 | MTDO |
| 26 | GPIO20 (USB D+) | 46 | VDD3P3_CPU | 49 | U0TXD |
| 27 | GPIO21 | 47 | MTDI | 50 | U0RXD |
| 28 | SPICS1 | 48 | MTMS | 51 | GPIO45 |
| 29 | VDD_SPI | 52 | GPIO46 | 53 | XTAL_N |
| 30–37 | SPIHD, SPIWP, SPICS0, SPICLK, SPIQ, SPID, SPICLK_N, SPICLK_P | 54 | XTAL_P | 55, 56 | VDDA |
| 38–40 | GPIO33, GPIO34, GPIO35 | 57 | GND | | |

### ২.৬ USB7206C — ১০০-পিন VQFN + pad (Microchip DS00003850A)

| পিন | নাম | পিন | নাম |
|---|---|---|---|
| 1 | RESET_N | 89 | USB2UP_DP |
| 2 | PF30/VBUS_MON_UP | 90 | USB2UP_DM |
| 5, 6 | USB2DN_DP1/DM1 | 91, 92 | USB3UP_TXDP/TXDM |
| 7, 8 | USB3DN_TXDP1/TXDM1 | 94, 95 | USB3UP_RXDP/RXDM |
| 10, 11 | USB3DN_RXDP1/RXDM1 | 96 | ATEST |
| 14, 15 | USB2DN_DP2/DM2 | 97 | XTALO |
| 16, 17 | USB3DN_TXDP2/TXDM2 | 98 | XTALI/CLK_IN |
| 19, 20 | USB3DN_RXDP2/RXDM2 | 100 | RBIAS |
| 21–23 | CFG_STRAP1–3 | 9, 18, 25, 31, 38, 55, 78, 85, 93 | VCORE |
| 24 | TESTEN | 26, 43, 53, 62, 67, 79, 88, 99 | VDD33 |
| 27–33 | port 3 (2.0 D±, 3.2 Gen2 TX/RX) | 63–65 | TEST1–TEST3 |
| 34–40 | port 4 (2.0 D±, 3.2 Gen2 TX/RX) | 68 | SPI_CLK/PF21 |
| 41, 42 | USB2DN_DM6/DP6 | 69 | SPI_CE_N/CFG_NON_REM/PF20 |
| 81–87 | port 5 (2.0 D±, 3.2 Gen2 TX/RX) | 70 | SPI_D0/CFG_BC_EN/PF22 |
| 44–52, 54, 56–61, 66, 74–77 | PF3 … PF19 | 71–73 | SPI_D1–D3 |
| 101 | PAD (VSS) → GND | 68–73 | (উপরের নিচে) |

**DATASHEET নোট:** `VBUS_MON_UP` ডিভাইডার 43 kΩ (VBUS_UP) ও 49.9 kΩ (GND); TEST1–3 প্রতি পিনে 10 kΩ pull-up; RBIAS 12.0 kΩ; CFG_NON_REM 200 kΩ pull-down = সব পোর্ট removable; CFG_BC_EN 10 kΩ pull-down; SPI_D1–D3 GND-এ।

### ২.৭ HUSB382 — QFN-32L (পিন নম্বর provisional)

ফাংশন পিন (Hynetek পাবলিক সামারি): VIN, VDD, GND, GNDA, GNDC, OPTO, VFB, IFB, DCV, FC, NTC, BUSA, BUSC, CC1, CC2, DPA, DMA, DPC, DMC, CSPA, CSNA, CSPC, CSNC।

### ২.৮ কানেক্টর

| কানেক্টর | পিন |
|---|---|
| USB-C ২৪-পিন | A1 GND · A2 TX1+ · A3 TX1− · A4 VBUS · A5 CC1 · A6 D+ · A7 D− · A8 SBU1 · A9 VBUS · A10 RX2− · A11 RX2+ · A12 GND · B1 GND · B2 TX2+ · B3 TX2− · B4 VBUS · B5 CC2 · B6 D+ · B7 D− · B8 SBU2 · B9 VBUS · B10 RX1− · B11 RX1+ · B12 GND |
| USB-A ৫ A | 1 VBUS · 2 D− · 3 D+ · 4 GND · 5 SHIELD |
| XT90 | 1 + · 2 − |

## ৩. KiCad স্কিমেটিক কাঠামো (`03-Editable-Source/KiCad/`)

- `UPB-PowerBank.kicad_pro`, `UPB-PowerBank.kicad_sch` (রুট, ৯টি hierarchical sheet), `UPB-SCH-101 … 501`, `UPB-PowerBank.kicad_sym`, `sym-lib-table`।
- সব সংযোগ **global label** দিয়ে (রুট-শিটে কোনো hierarchical pin নেই): এক প্রজেক্টের ভিন্ন শিটে একই নামের global label যুক্ত (EasyEDA/KiCad নিয়ম)।
- সব পিনের বৈদ্যুতিক টাইপ `passive` — ERC-তে pin-conflict এড়াতে।
- `tools/kicad/gen.py` এক ডেটা মডেল থেকে সব ফাইল তৈরি করে; `universal-power-bank` রেপোতে GitHub Actions `kicad-actions@v2.9-k8.0` দিয়ে ERC, PDF, SVG, BOM ও netlist চালায়।

## ৪. যা এখনো খোলা

| আইডি | বিষয় |
|---|---|
| OPEN-025 | TPS25751D-এর PP5V (৫ V সিস্টেম সাপ্লাই) ও VBUS (৫ V আউটপুট) পিনের উৎস/ভার — স্কিমেটিকে আলাদা নেট (CHn_PP5V, CHn_VBUS_5V) হিসেবে রাখা; কনফিগ সিদ্ধান্ত পরে। |
| OPEN-026 | USB-C ফ্লিপ অরিয়েন্টেশনের SuperSpeed mux (CHn_SS_*_B নেট) এখনো নির্বাচিত নয়। |
| OPEN-027 | TPS55288-এর FSW/MODE/CDC/ILIM/COMP মান ও HUSB382-এর OPTO/VFB/IFB/FC/DCV/NTC সংযোগ — ডেটাশিট টেবিল অনুযায়ী নির্ধারণ করতে হবে। |
| OPEN-028 | USB7206C-এর VCORE রেলের উৎস (internal regulator না external) — ডেটাশিট থেকে যাচাই করতে হবে। |
| OPEN-029 | ESP32-S3-এর SPI flash / PSRAM ও RF (LNA_IN) সংযোগ — এখনো নির্বাচিত নয়। |
