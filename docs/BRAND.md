# ZAMASU Brand System

**ZAMASU** is the name and visual identity of this camera-guided 12 V auto-fire
foam-dart turret design package. The identity wraps the existing technical
work — editable CAD, firmware, host software, verification evidence and safety
rules — in one clear, recognizable system. It does not replace or soften any
engineering caveat.

> **Scope of the visuals:** every image in this repository is a CAD-derived
> software render or a diagram drawn from `cad/params.py` / verification data.
> There are no physical photographs, stock images or third-party character
> assets here.

![ZAMASU brand banner — reticle-Z mark, ZAMASU wordmark and turret descriptor](images/zamasu_banner.png)

## 1. Name and positioning

| Item | Usage |
|---|---|
| Primary name | **ZAMASU** (uppercase in titles and wordmark) |
| Descriptor | Camera-guided 12 V auto-fire foam-dart turret |
| Subsystem naming | **ZAMASU Auto-Fire** for the trigger / fire-enable upgrade |
| Sheet headings | `ZAMASU // <SHEET NAME>` (for example `ZAMASU // SYSTEM ARCHITECTURE & CONTROL SPINE`) |
| Repository / package | ZAMASU design package — CAD, ESP32 firmware, laptop host, safety documentation and CAD-derived visual atlas |
| Pronunciation | Not prescribed; written as one word, all caps |

**Naming rules**

- Use **ZAMASU** as the project name in headings, captions, diagrams and
  repository descriptions.
- Keep **ORCAS** only where it is historically accurate: external audits in
  `research/orcas_*.md`, source-audit comparisons in `docs/AUTOFIRE.md` §7,
  and provenance notes explaining inspiration. Never present ORCAS as the
  current project name or as validation of ZAMASU.
- Keep safety labels literal: **UNVERIFIED**, **NOT PHYSICALLY TESTED**,
  **CAD-DERIVED**, **NOT A PHYSICAL PHOTO**.

## 2. Identity at a glance

| Asset | File | Use |
|---|---|---|
| Primary emblem | [`images/zamasu_mark.png`](images/zamasu_mark.png) | Avatar, icon, sheet headers, standalone mark |
| Horizontal banner | [`images/zamasu_banner.png`](images/zamasu_banner.png) | README top banner, documentation headers |
| Identity sheet | [`images/zamasu_brand_sheet.png`](images/zamasu_brand_sheet.png) | Palette, typography, lockup and voice reference |
| CAD hero render | [`images/hero_turret.png`](images/hero_turret.png) | Full modeled assembly with ZAMASU lockup and system snapshot |

![ZAMASU identity sheet with primary lockup, color system and type/voice rules](images/zamasu_brand_sheet.png)

![ZAMASU reticle-Z mark on an obsidian tile](images/zamasu_mark.png)

## 3. The Reticle-Z monogram

The emblem combines two ideas from the project: **targeting** and the initial
**Z**.

- **Segmented targeting ring** — four jade and mint arcs around a dim orbit,
  with gaps at the four cardinal points. One top-left segment is ion violet as
  the secondary accent.
- **Cardinal reticle ticks** — four short ticks outside the ring (N/E/S/W)
  anchor the mark as a sighting reticle.
- **Geometric Z** — two cloud-white rounded bars joined by a bold jade
  diagonal. It stays legible from a favicon up to a banner scale.
- **Obsidian tile** — the mark sits on a deep obsidian rounded square with a
  thin jade-dark inner border, so it reads on both light and dark GitHub
  backgrounds.

**Construction rules**

- Keep clear space around the tile of at least 15% of its width.
- Do not rotate, stretch, outline, bevel, add glows or replace the jade
  diagonal / white bars with another colorway inside the lockup.
- Do not place character art, borrowed logos, stock photography or mocked-up
  hardware into the mark or banner.
- Minimum raster size: 32 px for the favicon-style mark, 56 px in sheet headers.

## 4. Color system

Obsidian and jade carry the identity; violet, amber and rose carry specific
functional meaning and remain limited accents.

| Token | Hex | Role |
|---|---|---|
| Void | `#040807` | Dark background top / deepest neutral |
| Obsidian | `#08110E` | Panels, mark tile, dark cards |
| Panel | `#0C1915` | Elevated dark surfaces |
| **Zamasu Jade** | `#34D399` | Primary accent; active highlights; wordmark bars |
| Jade Dark | `#047857` | Brand accent on light backgrounds; light-sheet rules |
| Mint | `#A7F3D0` | Light data highlights; secondary arc on dark |
| Teal | `#2DD4BF` | Mechanical / structural render family |
| **Ion Violet** | `#8B5CF6` | Secondary accent; yoke / interlock accents |
| Violet Dark | `#6D28D9` | Violet badge outlines and dark fills |
| **Signal Amber** | `#FBBF24` | Caution, physical limits, trigger actuator |
| **Alert Rose** | `#FB7185` | Stop, unverified status, E-stop/contactor warnings |
| Cloud | `#F8FAFC` | Primary text on dark; Z bars; highlight text |
| Slate | `#94A3B8` | Secondary text on dark |

**Usage ratio (approximate):** 70% obsidian/void surfaces, 20% cloud/slate
text and neutral structure, 10% jade / mint / violet / amber / rose accents.
Amber and rose are reserved for limits and warnings so a warning never reads
as decoration. On light sheets (`docs/images/turret_exploded.png`,
`parts_gallery.png`, `turret_dimensions.png`), use jade-dark for rules and
brand accents and ink for body text.

**CAD print-part colorway** (also written into the STEP assembly palette):

| Printed part | Color | Hex |
|---|---|---|
| `base_bottom_plate` | dark teal | `#0D9488` |
| `base_shell` | teal | `#14B8A6` |
| `top_deck` | light aqua | `#5EEAD4` |
| `pan_servo_bracket` | cyan-teal | `#22D3EE` |
| `turntable` | emerald | `#34D399` |
| `yoke` | ion violet | `#8B5CF6` |
| `pivot_spacer` | amber-yellow | `#FDE047` |
| `cradle_frame` | orange | `#FB923C` |
| `camera_platform` | rose | `#FB7185` |
| `foot` | slate | `#64748B` |

## 5. Typography and layout

- **Display / wordmark:** DejaVu Sans Bold, all caps, tracked wide (roughly
  10–15% of font size). Used for `ZAMASU` and sheet headers.
- **Technical labels:** DejaVu Sans Mono for dimensions, hex codes, pin names,
  serial command tokens and caveat chips.
- **Body:** DejaVu Sans regular for documentation and diagram explanations.
- **Backgrounds:** obsidian-to-panel vertical gradient with a restrained jade
  glow, subtle dot grid on dark sheets, white/light neutral gradients on
  printable-part and dimension sheets.
- **Layout pattern:** small mark + tracked `ZAMASU` + `// SECTION TITLE` at
  top-left; safety/status chips directly below; source and caveat footer at
  the bottom. Keep the mark and wordmark consistent across every sheet.

## 6. Voice and editorial rules

1. **Exact over promotional.** Prefer measured dimensions, clear status and
   direct instructions over superlatives or hype.
2. **Safety-first.** Automatic firing is the highest-consequence function.
   Every summary that mentions firing keeps the hardware E-stop/contactor,
   blaster-only fire-enable gate and unverified-hardware caveats attached.
3. **Show provenance.** Say when a number comes from CAD, a host test or an
   unrun physical check. Keep historical ORCAS audits labeled as historical
   external research.
4. **Never blur render and reality.** Captions call gallery images
   CAD-derived renders / diagrams; no mock physical photos, no implied
   prototype.
5. **Keep the open items open.** The firmware is uncompiled/unflashed/unbench-
   tested here, the live OpenCV/pyserial host path is unrun, and the physical
   trigger/Bowden/MG90S/BEC/fire-enable/E-stop/contactor/fuse hardware is
   unverified until every gate in `docs/SAFETY.md` §9 and `docs/AUTOFIRE.md` §9
   is closed.

## 7. Rebuilding the brand assets

From the repository root:

```bash
python3 tools/render_gallery.py --only brand
```

This regenerates `docs/images/zamasu_mark.png`, `zamasu_banner.png` and
`zamasu_brand_sheet.png` using only Pillow and the constants in
`tools/render_gallery.py`. The full visual atlas is rebuilt with
`python3 tools/render_gallery.py`; see [`GALLERY.md`](GALLERY.md).

## 8. Provenance and affiliation

ZAMASU is the project name and visual identity created for this design package.
The name and mark are not affiliated with, sponsored by, or endorsed by any
other project, company, brand or franchise. ORCAS is credited only as external
inspiration and audit provenance: the public ORCAS audits in `research/` were
reviewed for failure modes, and no ORCAS code is copied. All visuals are
generated from this repository's own CAD/params/verification data by
`tools/render_gallery.py`.
