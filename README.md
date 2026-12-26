# ZAMASU
### Camera-Guided 12 V Auto-Fire Foam-Dart Turret

![ZAMASU brand banner — reticle-Z monogram, ZAMASU wordmark and camera-guided 12 V auto-fire foam-dart turret descriptor](docs/images/zamasu_banner.png)

![CAD-derived hero render of the ZAMASU foam-dart turret](docs/images/hero_turret.png)

*CAD-derived software render of the modeled assembly — **not a physical photograph**. Opaque parts are the 10 unique printed PETG parts; translucent ghosts are purchased-part reference envelopes (blaster, servos, webcam, battery, electronics, E-stop, fire-enable module). See the full [Visual Gallery](docs/GALLERY.md).*

![CAD self-check: PASS](https://img.shields.io/badge/CAD%20self--check-PASS-22c55e?style=flat-square)
![software tests: 19 pass](https://img.shields.io/badge/software%20tests-19%20pass-22c55e?style=flat-square)
![firmware: uncompiled · unbench-tested](https://img.shields.io/badge/firmware-uncompiled%20%C2%B7%20unbench--tested-f97316?style=flat-square)
![live host path: not run](https://img.shields.io/badge/live%20host%20path-not%20run-ef4444?style=flat-square)
![hardware interlocks: not verified](https://img.shields.io/badge/hardware%20interlocks-not%20verified-ef4444?style=flat-square)

**ZAMASU** is an editable, dimensionally constrained CadQuery mechanical design and control package for a **camera-guided, automatic-firing 12 V foam-dart turret** built around the 26-item component list. The concept is inspired by the public ORCAS project and `turret-sim` (see [License / provenance](#license--provenance)); ZAMASU is the project's own name and visual identity. The laptop runs target detection, PID aiming and fire gating; an ESP32 drives the pan/tilt STS3215 servos, an MG90S-class trigger servo over a 2 mm Bowden cable, and an opto-isolated fire-enable module that interrupts **blaster drive power only**. A separate hardware E-stop/contactor safety chain removes the turret servo bus, the MG90S 5 V BEC and the blaster supply.

The package contains printable STLs, per-part and full-assembly STEP files, parametric CAD source, verification scripts/reports, ESP32 firmware source, laptop host software/tests, a BOM (the complete 26-item list plus extra auto-fire kit items A1–A7), printing/assembly/safety/auto-fire documentation, and a reproducible CAD-derived visual gallery.

> **Status — read first.** The **auto-fire upgrade self-check** passes: CAD rebuild and static collision checks are clean for the modeled envelopes, and hardware-free protocol/host state-machine tests pass (**7 protocol + 12 host-logic tests**; see [`verification_autofire.md`](verification_autofire.md)). **This is not a physical or independent verification of the upgrade:** the ESP32 firmware is source-complete but **not compiled/flashed/bench-tested** here; the OpenCV/pyserial live host path (camera, serial reader, threads, preview) has **not run**; the MG90S geometry/trigger location, Bowden/clevis/return-spring linkage, 5 V BEC, fire-enable load rating, fuse/contactor DC ratings and physical E-stop/blaster power interruption are **not verified**. The prior independent audits (`verification_independent_final.md`, `verification_independent_geometry.md`) are historical and cover only the **pre-auto-fire manual-firing** package at commit `3f7cdc5`. Do not load darts or connect blaster power until every hardware gate in [`docs/AUTOFIRE.md`](docs/AUTOFIRE.md) §9 and [`docs/SAFETY.md`](docs/SAFETY.md) is closed and the staged commissioning passes.

**Start here:** [Visual Gallery](docs/GALLERY.md) · [Brand system](docs/BRAND.md) · [Auto-fire design](docs/AUTOFIRE.md) · [Safety & wiring rules](docs/SAFETY.md) · [Full CAD design](docs/DESIGN.md) · [BOM](docs/BOM.md) · [Printing](docs/PRINTING.md) · [Assembly](docs/ASSEMBLY.md) · [Firmware](firmware/README.md) · [Host software](software/README.md) · [Verification](verification_autofire.md)

---

## Headline numbers

| Item | Result |
|---|---|
| Hard envelope limit | ≤ **300 mm high × 250 mm long × 250 mm wide** (H × L × B) |
| Static envelope (tilt 0°) | **200.12 × 222.06 × 294.53 mm** padded OCC (`verification.json`); limiter is camera/trigger reference top height; margins **≈ 49.88 W / 27.94 L / 5.47 H** |
| Tilt sweep envelope (±10°) | **200.12 × 245.31 × 295.64 mm** at −10° / **200.12 × 245.31 × 293.90 mm** at +10° (hard limit passed; **tight length/height margins ≈ 4.69 / 4.36 mm**) |
| Moving-vs-static overlap at −10°/0°/+10° | **0 flagged > 2 mm³**, max overlap **0.00 mm³** (`verification.json`) |
| Static pairwise check | **31 shapes, 46 bbox-overlap pairs tested, 0 flagged, 0 errors** (`static_collision_report.json`) |
| Base conflict resolution | 32 × 22 cm list base is impossible under the 250 mm limit → **200 × 200 mm rounded-square base (R24)**, split into floor / shell / deck |
| Printed parts | **10 unique / 13 instances**; every printed STL watertight/winding-consistent and fits a **220 × 220 × 250 mm** bed |
| Printed mass (solid-equivalent) | **986,434 mm³ ≈ 1.25 kg** at PETG 1.27 g/cm³ (conservative 100% infill); `cradle_frame` print **87.4 × 188.0 × 175.0 mm** (158,292.6 mm³) |
| Pan / tilt limits & rates | **Pan ±120°** (vertical axis at base centre), **tilt ±10°** (horizontal axis **Z = 173 mm**); firmware slew **60°/20° per s**, host caps **45°/15° per s** |
| Auto-fire trigger bracket | Integral to `cradle_frame`: servo axis **(39.5, −51.25)**, shaft tip **Z = 174.0**, shelf **X 20.4–57.0 / Y −60…−42.5 / Z 157–160**; body-to-blaster X gap **8.1 mm**; shelf-to-tilt-servo 30.13 mm; shelf-to-swept-cheek ref 8.5 mm |
| Auto-fire fire module bay | Base-left floor, generic opto module **36 × 22 × 12 mm** at centre **(−75.5, −50.0)**, Z = 14–26, zip-tie slots **(−85, −65)** / **(−66, −65)** |
| Auto-fire hardware kit | Extra BOM items **A1–A7**: MG90S-class metal-gear servo, 2 mm Bowden/clevis/return-spring kit, opto-isolated fire-enable module (or + DC-rated relay), fused **5 V BEC ≥ 2 A** for the trigger servo, M2 servo hardware, inline XT30 blaster cutoff harness/wire, fuses/pull resistor/flyback diode/connectors/contactor(s) |
| Control split | Laptop = HSV detection + PID aiming + lock dwell + `--arm`/cooldown/shot-limit fire gate + heartbeat thread; ESP32 = pan/tilt bus, trigger PWM, fire-enable GPIO, E-stop monitor, watchdog, pulse/dwell/limits |
| Trigger power & fail-safe architecture | MG90S runs from a **separate fused 5 V BEC ≥ 2 A** switched by the E-stop/contactor bus (not ESP32 3V3/USB); it stays powered during firmware `SAFE`/`FAULT`/heartbeat loss so the ESP32 can actively hold/command release. **MG90S is not fail-safe unpowered** — verify the real trigger returns with 5 V removed and add a return spring/spring-return actuator if needed |
| Fire-enable & hardware E-stop | GPIO26 opto fire-enable gates **blaster battery/drive power only**. Physical NC E-stop/contactor loop directly removes the **12 V servo bus + 5 V BEC + blaster supply** (including a separate blaster pack), fail-safe and non-auto-restart; GPIO27/GPIO26 are secondary layers only |
| Software / firmware status | **7/7 protocol + 12/12 host-logic tests pass**; live camera/OpenCV/pyserial/threads/preview **not run**; ESP32 firmware **not compiled/flashed/bench-tested** |

**The ±10° tilt margins are tight by design** (~4.7 mm length, ~4.4 mm height beyond the padded model). Real blaster accessories, camera mounts, straps, Bowden cable and service loops can consume them. **Never quote “0 overlaps” without the envelope/modeling scope limits** in [`docs/DESIGN.md`](docs/DESIGN.md) §5.1 and [`verification_autofire.md`](verification_autofire.md).

---

## ZAMASU visual identity & gallery

The **ZAMASU** identity — reticle-Z monogram, tracked wordmark, obsidian/jade palette and voice rules — is documented in **[`docs/BRAND.md`](docs/BRAND.md)**, with the standalone mark (`docs/images/zamasu_mark.png`), README banner (`docs/images/zamasu_banner.png`) and identity sheet (`docs/images/zamasu_brand_sheet.png`).

All visuals are generated from the repository's actual CAD tessellations/STL meshes or from `cad/params.py` + verification values with a dependency-light CPU renderer. **No physical photos exist in this repository**; every image is labeled as a CAD-derived render. Full-resolution sheets, individual part cards, captions and data tables are in **[`docs/GALLERY.md`](docs/GALLERY.md)**.

![ZAMASU annotated CAD overview of the turret](docs/images/annotated_overview.png)

*Annotated overview of the modeled assembly. Opaque = printed parts; translucent ghosts = reference envelopes for purchased components. Full gallery: [docs/GALLERY.md](docs/GALLERY.md).*

| Visual (in gallery) | What it shows |
|---|---|
| [ZAMASU banner & brand sheet](docs/images/zamasu_banner.png) · [BRAND.md](docs/BRAND.md) | Reticle-Z mark, wordmark, palette and voice rules |
| [Hero render](docs/images/hero_turret.png) | Full ZAMASU assembly with printed parts, ghost envelopes and brand lockup |
| [Annotated overview](docs/images/annotated_overview.png) | Main structural, drive, camera and auto-fire groups |
| [Exploded assembly](docs/images/turret_exploded.png) | Print/assembly stack and reference package relationship |
| [Parts gallery](docs/images/parts_gallery.png) + 10 cards in `docs/images/parts/` | Every unique printed STL, dimensions and mass data |
| [Dimensioned orthographic sheet](docs/images/turret_dimensions.png) | Front/side elevations, hard envelope, Z-stack anchors |
| [Motion envelope](docs/images/motion_envelope.png) | Tilt sweep at −10°/0°/+10°, pan/tilt limits and envelopes |
| [Auto-fire close-up](docs/images/autofire_closeup.png) | Integrated MG90S bracket, 8.1 mm blaster gap and spec panel |
| [System architecture](docs/images/system_architecture.png) | Host ↔ ESP32 ↔ outputs + hardware E-stop chain |
| [Power & interlock diagram](docs/images/power_interlock.png) | Turret and blaster power paths, safety contacts, fuses and commissioning proof |

Reproduce every image with `python3 tools/render_gallery.py` (see [Reproducing the gallery](#reproducing-the-gallery) below).

---

## System architecture

![ZAMASU system architecture diagram: laptop host, USB serial, ESP32 firmware, pan/tilt, trigger, fire-enable outputs and hardware E-stop/contactor](docs/images/system_architecture.png)

*Control and safety architecture. Details in [docs/AUTOFIRE.md](docs/AUTOFIRE.md), [firmware/README.md](firmware/README.md) and [software/README.md](software/README.md).*

- **Laptop host (`software/auto_turret.py`)** — USB webcam capture, HSV blob detection, PID pan/tilt aiming with rate limits, aim-box lock dwell, explicit `--arm` fire gate, cooldown/shot limit, heartbeat thread, preview/dry-run. The host sends checksummed ASCII commands over USB serial (115200 8N1) to the ESP32 and never bypasses firmware limits.
- **ESP32 controller (`firmware/turret_controller/turret_controller.ino`)** — boots `SAFE`; drives the half-duplex 1 Mbaud STS3215 pan/tilt bus; enforces `MOVE` soft limits (±120°/±10°) and slew rates (60°/20° per s); generates GPIO13 50 Hz trigger PWM (500–2500 µs); drives GPIO26 fire-enable; monitors GPIO27 dry NC E-stop loop; enforces 60–350 ms fire pulses, 250 ms release dwell, 300 ms heartbeat watchdog, fault latching and `MOVE` rejection in `FAULT`.
- **Fire-enable & hardware safety** — an opto-isolated module controlled by GPIO26 gates **blaster battery/drive power only**. The hardware NC E-stop loop — through a DC-rated contactor/relay — directly removes the **12 V servo bus, MG90S 5 V BEC and blaster supply**. The MG90S stays powered during firmware `SAFE`/`FAULT`/heartbeat loss specifically so the ESP32 can actively command/hold trigger release; on hardware E-stop/total power loss, verify the physical trigger returns (not fail-safe unpowered).

> **Corrected architecture (non-negotiable).** The MG90S is on a **separate fused 5 V BEC ≥ 2 A** that is switched by the E-stop/contactor and remains alive during firmware `SAFE`/`FAULT` so firmware can actively drive trigger release. Fire-enable gates **blaster battery/drive power only** — never servo/BEC/logic power. The **hardware E-stop/contactor** directly removes the **turret 5 V/12 V servo bus, the 5 V BEC and the blaster supply**. GPIO26/GPIO27 and software are secondary layers and never replace the physical safety chain. See [`docs/SAFETY.md`](docs/SAFETY.md) and [`docs/AUTOFIRE.md`](docs/AUTOFIRE.md) §4.

---

## Mechanical design & CAD

The CAD is parameter-driven from [`cad/params.py`](cad/params.py) in millimeters, with origin on the floor under the pan axis, **+X right, +Y forward (muzzle), +Z up**. Full coordinate/stack-up details and assumptions are in [`docs/DESIGN.md`](docs/DESIGN.md).

### Base-plate conflict — explicit resolution

The list calls for a **“Base plate, about 32 × 22 cm”**, which violates the **250 × 250 mm** length/width limit. The design resolves this by shrinking the footprint to **200 × 200 mm with R24 rounded corners**, split into floor, perimeter shell and top deck so each fits a 220 × 220 bed (and the 200 mm plates fit a 220 mm bed) and the electronics/E-stop/wiring remain accessible. The list’s “rubber feet” become four separate printed **Ø22 × 10 mm** TPU/PLA feet bonded to the base underside (with optional rubber pads).

### Mechanical stack at a glance

- **Base (Z = 0–70 mm):** four 10 mm feet create an under-floor cable gap; 200 × 200 mm base floor with LiPo tray, adapter bosses, ESP32/alarm slots, four Ø2.4 pan-servo access holes, a Ø12 cable grommet hole at `(0, −30)` and **two fire-enable zip-tie slots at `(−85, −65)` and `(−66, −65)`**; perimeter shell with rear E-stop and rocker cut-outs, side vents and USB entry; separate top deck with Ø10 cable hole at `(90, −50)`; 4-inch lazy susan bearing; 176 mm printed turntable with captive M3 hex-nut pockets for the yoke joint.
- **Pan drive:** pan STS3215 on a 4 mm bracket; bottom tabs fixed by **4 × M2×12 from below**; bracket by **4 × M3×10 + washers/nuts**; pan horn with **4 × M3×6 socket-head** in deep counterbores; pan soft limit **±120°** because cable loops have no slip ring in the 26-item list.
- **Tilt yoke/drive:** single-print U-yoke on the turntable with **608ZZ** left pocket and right tilt STS3215; **tilt axis Z = 173 mm** (lowered 7 mm for blaster/camera spacing). Right STS3215 drives the cradle through the Ø20 boss with **4 × M3×10 ISO 10642 flat-head only** in 90° conical seats. Compact tapered cradle arms open trigger access and permit tilt-servo M2 driver access; **tilt limit ±10°**.
- **Cradle/blaster/camera:** Worker Nightingale 1.0 reference envelope **220 (Y) × 165 (Z) × 40 (X) mm** in a 4 mm-floor trough; left pivot with printed spacer + **M8×30 ISO 10642** + M8 washer + nyloc; two rear masts carry the separate **100 × 100 × 4 mm** camera platform at **Z = 261.5–265.5**, **6 mm above the blaster reference top**; Logitech C920-class webcam reference top at **Z = 294.5**.
- **Auto-fire trigger bracket in `cradle_frame`:** integral right-side riser web + shelf behind the trough carrying the MG90S with output shaft vertical (+Z), body through a **23.2 × 12.8 mm** cutout, ears on the shelf top with **2 × Ø2.4 mm** holes at **27.5 mm pitch**; modeled servo axis **(39.5, −51.25)**, shaft tip **Z = 174.0**. It tilts with the cradle and is included in `cad/build.py`'s moving group. A **2 mm Bowden cable** from the horn to the real blaster trigger guard is required but **not modeled** (real trigger only estimated near **Y ≈ 0, Z ≈ 183**).
- **Fire-enable and trigger power:** generic opto-isolated MOSFET/relay module (**36 × 22 × 12 mm** envelope) sits at **(−75.5, −50)** in the base-left bay, GPIO26 controlled, load contact interrupting **blaster battery/drive power only**. The MG90S runs from a separate **fused 5 V BEC ≥ 2 A** (not ESP32 3V3/USB) on the E-stop/contactor-switched bus so firmware can actively command trigger release in `SAFE`/`FAULT`; pressing hardware E-stop/contactor must directly remove the turret servo bus, 5 V BEC and blaster supply (including a separate blaster pack).
- **Control:** laptop captures the USB webcam, finds the largest target-colour contour, PID-aims pan/tilt, requires continuous target-in-aim-box dwell, explicit `--arm`, fresh telemetry and no E-stop/fault, then sends `ARM`/`FIRE,ms`; a heartbeat thread stops `HB` if the vision loop stalls (ESP32 300 ms watchdog commands trigger release and cuts fire-enable). The ESP32 enforces boot-`SAFE`, pulse 60–350 ms, 250 ms release dwell, soft limits ±120°/±10°, slew 60°/20° per s, E-stop `FAULT` latch and rejects `MOVE` in `FAULT`.

### Dimensions, envelopes and Z-stack

![ZAMASU dimensioned orthographic views of the turret with hard envelope and Z-stack data](docs/images/turret_dimensions.png)

*Front and right-side elevations with hard envelope and Z-stack footnotes. CAD-derived; dimensions in mm.*

| Configuration | Width X | Length Y | Height Z | Margin to 250 W / 250 L / 300 H |
|---|---:|---:|---:|---|
| Hard limit | 250 mm | 250 mm | 300 mm | — |
| Static (tilt 0°) | 200.12 mm | 222.06 mm | 294.53 mm | 49.88 / 27.94 / 5.47 mm |
| Tilt sweep (−10°) | 200.12 mm | 245.31 mm | 295.64 mm | 49.88 / **4.69** / **4.36** mm |
| Tilt sweep (+10°) | 200.12 mm | 245.31 mm | 293.90 mm | 49.88 / **4.69** / 6.10 mm |

| Z (mm) | Element | Notes |
|---:|---|---|
| 0–10 | Feet ×4 | Under-floor cable gap |
| 10–14 | Base floor | Part of `base_bottom_plate` (print envelope spans 10–28 incl. tray walls) |
| 14–52 | `base_shell` | E-stop at X=−40/Z=34, rocker at X=+40/Z=34, USB port at +X wall Y=−60/Z=30 |
| 52–56 | `top_deck` | 8 radial slots, Ø10 cable hole at (90, −50) |
| 56–63.94 | 4-inch lazy susan | OD 101.6 × ID 56.7 × 7.94 mm reference |
| 64–70 | `turntable` | Hub down to Z=52.6; bolts to yoke at Z=70 |
| 70–226 | `yoke` | Base Z=70–76; tilt axis at Z=173 |
| 86.5–261.5 | `cradle_frame` | Floor/trough, arms to Z=196, mast pads to Z=261.5 |
| 90.5–255.5 | Blaster reference | 40 X × 220 Y × 165 Z mm; Y −110…+110, X −20…+20 |
| 157–160 | MG90S trigger shelf | Integral to cradle right side; body cutout below |
| 173 | Tilt axis | Lowered 7 mm for camera/blaster clearance |
| 261.5–265.5 | `camera_platform` | Separate 100 × 100 × 4 mm shelf |
| 294.5 | Webcam reference top | C920-class envelope 94 × 24 × 29 mm |

**Selected clearances verified in `verification.json`:** blaster tray side **0.4 mm/side**; tilt horn-to-cheek radial **0.53 mm**; tilt boss-to-cheek radial **0.50 mm**; camera platform underside-to-blaster top **6.0 mm**; camera bottom-to-blaster top **10.0 mm**; pan case top-to-deck **3.7 mm**; pan plug bottom-to-turntable **7.4 mm**; trigger shelf-to-tilt-servo envelope **30.13 mm**; trigger shelf-to-swept yoke cheek **8.5 mm**; trigger body-to-blaster X gap **8.1 mm**.

### Motion envelope

![ZAMASU pan and tilt motion envelope sheet with tilt sweep at minus ten, zero and plus ten degrees](docs/images/motion_envelope.png)

*CAD-derived tilt-sweep and motion-envelope sheet. The envelope is checked only at −10°/0°/+10°; cable loops, Bowden sheath/spring, real connectors, straps and dense pan+tilt combinations are not in the check.*

- **Pan ±120°** about the vertical base axis; soft-limited by firmware because the cable harnesses need service loops and there is no slip ring.
- **Tilt ±10°** about the horizontal axis at **Z = 173 mm**; tightest length/height margins are at the tilt endpoints.
- **Slew:** firmware ramps pan **60°/s** and tilt **20°/s**; host caps **45°/s** pan and **15°/s** tilt. Commands are clamped ±120°/±10° in both layers. No homing sensor or encoder readback: start physically near level 0,0 and set servo-internal limits as a second layer.

To adapt dimensions, edit [`cad/params.py`](cad/params.py) first and rebuild both `cad/build.py` and `cad/check_static.py`.

---

## Printed parts & materials

![ZAMASU gallery of all 10 unique printed parts with dimensions](docs/images/parts_gallery.png)

*All 10 unique printed parts rendered from `stl/*.stl`; cards for each individual part are in [`docs/GALLERY.md`](docs/GALLERY.md#individual-part-cards). Print settings, orientation, supports and coupon guidance are in [`docs/PRINTING.md`](docs/PRINTING.md).*

| Part | Qty | Print dims X × Y × Z (mm) | Solid volume (mm³) | Solid-equiv. mass @ PETG 1.27 g/cm³ | Role |
|---|---:|---|---:|---:|---|
| `foot` | 4 | 22.1 × 22.1 × 10.1 | 3,753.4 ea | 4.77 g ea / 19.07 g total | Base feet; TPU preferred |
| `base_bottom_plate` | 1 | 200.1 × 200.1 × 18.0 | 167,455.9 | 212.67 g | Floor + LiPo tray walls + fire-enable tie slots |
| `base_shell` | 1 | 200.1 × 200.1 × 38.1 | 115,045.2 | 146.11 g | Perimeter wall, bosses, rear E-stop/rocker cut-outs, USB hole |
| `top_deck` | 1 | 200.1 × 200.1 × 4.1 | 145,192.6 | 184.39 g | Bearing slots, central clearance, cable hole |
| `pan_servo_bracket` | 1 | 53.0 × 48.0 × 4.0 | 7,297.7 | 9.27 g | Pan STS3215 bracket |
| `turntable` | 1 | 176.1 × 176.2 × 17.5 | 157,652.0 | 200.22 g | Rotating plate + hub + captive nut pockets |
| `yoke` | 1 | 69.4 × 104.0 × 156.0 | 180,843.2 | 229.67 g | Base, cheeks, 608ZZ pocket, tilt-servo seat |
| `pivot_spacer` | 1 | 12.0 × 12.0 × 4.0 | 230.7 | 0.29 g | Bearing inner-race spacer |
| `cradle_frame` | 1 | **87.4 × 188.0 × 175.0** | 158,292.6 | 201.03 g | Blaster trough, arms, masts, camera pads, integrated MG90S bracket |
| `camera_platform` | 1 | 100.0 × 100.0 × 4.0 | 39,410.5 | 50.05 g | Separate camera shelf; 1/4"-20 mount at (0, −5) |
| **Total** | **13** | — | **986,434.0** | **≈ 1.25 kg** solid-equivalent | Actual printed parts with walls/infill are lighter (roughly 0.65–0.9 kg expected; order ≥1.5 kg PETG) |

- Material: **PETG** recommended for base floor/shell/deck, pan bracket, turntable, yoke, cradle frame and camera platform; TPU or PLA for feet. All print STLs fit a 220 × 220 × 250 mm bed; largest XY is 200.1 mm (base plates), largest Z is 175.0 mm (cradle).
- **Do not print `stl/turret_assembly_preview.stl`** — it is an all-shape visual preview (overlapping reference envelopes, not watertight), not a manufacturing file.
- Print/test coupons first for the 608ZZ pocket (`LEFT_BEARING_POCKET_D` = 22.3 mm), M3 heat-set inserts, Ø2.4 ear holes, 23.2 × 12.8 trigger body cutout, 8.1 mm blaster gap and thin webs.
- Full fastener schedule (M2/M3/M8 lengths, heat-set inserts, threadlocker notes, MG90S bracket screws, fire-enable zip ties, BEC/relay mounting) is in [`docs/BOM.md`](docs/BOM.md) §3.

---

## Auto-fire MG90S trigger bracket

![ZAMASU close-up CAD render of the integrated MG90S trigger bracket, ghost blaster and servo envelopes with 8.1 mm gap](docs/images/autofire_closeup.png)

*CAD-derived close-up of the right-side cradle bracket (orange), ghost yellow MG90S envelope and ghost blue blaster envelope. Numbered markers match the in-image spec panel. The Bowden cable, clevis, horn hardware, trigger anchor, spring and real trigger are **not modeled**.*

| Feature | Modeled value / location |
|---|---|
| Trigger servo axis | **(X, Y) = (39.5, −51.25) mm**, output shaft vertical **+Z**, shaft tip **Z = 174.0 mm** |
| MG90S body envelope | **22.8 × 12.4 × 28.5 mm**; X ≈ 28.1–50.9, Y ≈ −57.45…−45.05, Z = 141.5–170.0 |
| MG90S ears envelope | **32.1 × 12.4 × 2.5 mm**, modeled ears **Z = 160–162.5** (underside on shelf top Z = 160) |
| Horn | Modeled arm **15.0 mm toward +Y**; conservative horn sweep radius 20 mm |
| Bracket shelf | **X 20.4–57.0, Y −60…−42.5, Z 157–160**, integral to `cradle_frame` |
| Body cutout through shelf | **23.2 × 12.8 mm** (≈0.2 mm/side around modeled 22.8 × 12.4 body) |
| Ear holes | **2 × Ø2.4 mm at 27.5 mm pitch**, X = 25.75 / 53.25, Y = −51.25 (2 × M2×10 screws from below) |
| Gap to blaster | **8.1 mm** X gap (blaster envelope X ≤ 20.0 → servo body X ≥ 28.1) |
| Servo power & signal | **GPIO13** 50 Hz PWM, 500–2500 µs (defaults release 1150 / pull 1850 µs); separate **fused 5 V BEC ≥ 2 A** on E-stop/contactor-switched bus |
| Not modeled | 2 mm Bowden sheath/inner cable, clevis, horn fastener, adjustable trigger stop, trigger guard anchor, return spring, real trigger travel/force and wire exit |

**Trigger caveats (mandatory):**

- Real **Worker Nightingale 1.0** blaster, trigger, guard, grip, magazine/rails and real MG90S body/ears/horn/wire exit are **caliper-verify** items. The trigger anchor is only estimated near **Y ≈ 0, Z ≈ 183 mm**. Do not lock in the Bowden geometry until the physical pieces are measured and the full tilt ±10°/pan ±120° hand sweep clears straps, blaster and magazine.
- **MG90S is not fail-safe unpowered.** Gear friction can hold a pulled trigger when 5 V is lost. In firmware `SAFE`/`FAULT`/heartbeat loss the BEC stays powered so the ESP32 can actively drive release, and the hardware E-stop/contactor removes blaster power independently. On hardware E-stop/total power loss the BEC is removed too: with the blaster unpowered and darts removed, cut 5 V mid-pull and confirm the physical trigger returns fully; add a **light return spring or spring-return actuator** if it sticks. Never arm/re-apply blaster power with a stuck trigger.
- Verify BEC continuous/stall margin against the actual MG90S, polarity, thermal location and insulated mounting; **never** power the MG90S from ESP32 3V3, GPIO or laptop USB.

Detailed architecture, wiring and staged commissioning: [`docs/AUTOFIRE.md`](docs/AUTOFIRE.md) and [`docs/SAFETY.md`](docs/SAFETY.md).

---

## Software, firmware & protocol

### Laptop host (`software/auto_turret.py`)

| Option / behavior | Default | Notes |
|---|---:|---|
| `--port`, `--baud` | required / 115200 | USB serial to ESP32; `--port` not needed with `--dry-run`; close Arduino Serial Monitor before running |
| `--camera` | `0` | Camera index or recorded video path |
| `--dry-run` | off | No serial link; simulates SAFE telemetry and logs commands; `--arm` ignored |
| `--arm` | off | Explicitly enables automatic ARM/FIRE gating; omit for tracking-only permanently SAFE |
| `--preview` | off | Annotated OpenCV window; `q` quits |
| `--hsv-low` / `--hsv-high` | `5,120,80` / `25,255,255` | Orange target defaults; OpenCV HSV H 0–179, S/V 0–255 |
| `--min-area` | 300 px | Contour area threshold |
| `--aim-radius` | 0.15 | Radial aim-box half-size in normalised half-frame units |
| `--lock-s` | 0.6 s | Continuous target-in-aim-box dwell before ARM |
| `--fire-ms` | 120 ms | Trigger pull pulse; firmware accepts 60–350 ms |
| `--shot-cooldown` | 0.8 s | Host interval between FIRE requests (firmware also enforces 250 ms release dwell) |
| `--max-shots-per-lock` | 3 | `0` = unlimited (not recommended); target must leave/re-enter for fresh lock |
| `--pan-kp/ki/kd`, `--tilt-kp/ki/kd` | 40/2/3, 22/1/1.5 | Rate PID in deg/s per normalised error |
| `--pan-sign`, `--tilt-sign` | +1, −1 | Flip after low-power direction check; match firmware constants |
| `--max-pan-rate`, `--max-tilt-rate` | 45°/s, 15°/s | Host caps under firmware 60°/20° per s |

- **Detection:** BGR→HSV threshold → 5×5 elliptical open/close → largest external contour ≥ `--min-area` → moments centroid + bbox. Single-target color tracker, not a classifier; adjust HSV/lighting for the matte target and avoid orange-brown backgrounds.
- **PID & aim:** normalised centroid error (`ex`, `ey`); host clamps angles to ±120°/±10°; preview shows target box, centroid and aim circle. Mechanical direction is calibrated with signs and firmware constants.
- **Lock/fire gate:** requires `--arm`, fresh STATUS ≤0.6 s with `estop_ok=1` and not `FAULT`, target present and inside aim box for ≥0.6 s, cooldown and shot limit; sends `MOVE` at up to 20 Hz (default), `ARM` throttled when SAFE, then `FIRE,ms` only after firmware reports `ARMED`. After last shot lets pulse finish (`fire-ms+50 ms`) then sends `SAFE` and requires fresh lock. Target loss, open E-stop, fault or stale telemetry sends `SAFE` immediately.
- **Heartbeat/watchdog:** background thread sends `HB` every 100 ms only while main vision loop liveness is ≤300 ms old. Vision stall/crash stops HB; ESP32 300 ms watchdog commands trigger release, disables fire-enable and enters SAFE (~0.6 s total). `SerialLink.close()` sends final `SAFE`. Host never clears firmware `FAULT` by arming; serial errors force SAFE and exit.
- **Verification status:** all 7 protocol and 12 host-logic tests pass with fake clock/detector/link. OpenCV, pyserial, camera, threads and preview have **not been run** here.

### ESP32 firmware (`firmware/turret_controller/turret_controller.ino`)

**Pin map (ESP32-DevKitC-class):**

| Signal | GPIO | Behavior / wiring requirement |
|---|---:|---|
| MG90S trigger PWM | 13 | 50 Hz, 500–2500 µs; defaults release 1150 / pull 1850 µs; power from separate fused 5 V BEC ≥2 A (not ESP32 3V3/USB) |
| Fire-enable output | 26 | Active-high default (`FIRE_EN_ACTIVE_HIGH`); external 10 kΩ pull-down holds reset/boot OFF; drives opto module input only, load contact interrupts blaster positive battery path |
| E-stop/arming loop monitor | 27 | `INPUT_PULLUP`; dry NC safety-loop contact to GND reads LOW when closed/healthy; open/broken = HIGH → FAULT. Monitor only — not the safety disconnect |
| Status LED | 2 | Solid SAFE, blink ARMED, fast blink FIRING, off FAULT |
| STS3215 bus TX / RX / DE | 17 / 16 / 4 | Serial2, 1 Mbaud 8N1, 3.3 V-compatible half-duplex buffer/level shifter; DE LOW after transmit |
| Laptop USB serial | native USB | 115200 baud 8N1, line-based ASCII frames with checksum |

**State & safety behavior (source-complete; not compiled/flashed/bench-tested here):**

1. **Boot/SAFE:** GPIO26 fire-enable OFF; trigger release PWM attached and written (1150 µs); pan/tilt torque disabled until first `MOVE`; status LED solid SAFE. Cradle must start physically near level 0,0 because there is no homing/encoder readback. Before ESP32 attaches PWM the servo may twitch: start with clevis/trigger disconnected.
2. **State machine:** `SAFE` (boot, SAFE command, heartbeat timeout) → `ARMED` (ARM requires healthy E-stop loop, fresh heartbeat, motion initialized, not FAULT/FIRING) → `FIRING` (FIRE in ARMED only; 60–350 ms pulse; release commanded at pulse end; 250 ms release dwell not reset by ARM) → `FAULT` (GPIO27 loop open; latched; trigger release, fire-enable OFF, `MOVE`/ARM/FIRE rejected; explicit `SAFE` after loop closes; ARM never clears FAULT).
3. **Motion:** `MOVE,<pan>,<tilt>` clamps to ±120°/±10° and ramps at 60°/20° per s; first `MOVE` initializes torque/goal; `MOVE` rejected in FAULT. STS3215 bus is write-only in this revision (STATUS angles are commanded values; no encoder readback/ACK checking).
4. **Watchdog:** no `HB` for 300 ms while ARMED/FIRING → SAFE (fault code 1), trigger release, fire-enable OFF; re-ARM required.
5. **E-stop monitor:** GPIO27 open → immediate FAULT; physical E-stop/contactor still must directly remove turret servo bus, 5 V BEC and blaster supply. After loop closure send explicit SAFE before ARM.

**Serial protocol (host ↔ ESP32, 115200 8N1, `\n` or `\r\n`):**

```text
$<payload>*<XX>\n        XX = uppercase hex XOR of every payload byte (not '$' or '*')
$HB*0A                   example heartbeat: 'H' ^ 'B' = 0x0A
```

| Payload | Meaning / reply |
|---|---|
| `HB` | Heartbeat (no reply; host sends every 100 ms) |
| `SAFE` | Trigger release, fire-enable OFF, hold current pan/tilt goal, clear non-E-stop fault after loop closed; reply `ACK,SAFE`; `MOVE` still accepted while SAFE tracking |
| `MOVE,<pan>,<tilt>` | Clamped target; initializes torque/goal on first call; reply `ACK,MOVE`; rejected in FAULT with `ERR,4,FAULT` |
| `ARM` | Requires healthy E-stop loop, fresh HB, motion initialized, non-FAULT/non-FIRING; reply `ACK,ARM`; enables fire-enable in ARMED |
| `FIRE,<ms>` | Only in ARMED, healthy loop, after release dwell; reply `ACK,FIRE`; auto-release at ms (60–350 allowed) |
| `STATUS` | Reply `STATUS,<state>,<pan>,<tilt>,<trigger_us>,<fire_en>,<estop_ok>,<fault>,<uptime_ms>` at 5 Hz (also `ACK,STATUS`); state ∈ SAFE/ARMED/FIRING/FAULT; angles commanded; `estop_ok` 1 when loop closed |

ESP32 replies use the same `$...*XX` framing: `ACK,<CMD>`, `ERR,<code>,<detail>` (codes 1 heartbeat, 2 E-stop open, 3 bad argument/checksum/frame, 4 not armed / MOVE in FAULT, 5 release cooldown, 6 motion not initialized, 7 busy), and 5 Hz `STATUS`. Fault codes in STATUS: `0 none, 1 heartbeat timeout, 2 E-stop/arming loop open, 3 bad argument/frame, 4 not armed, 5 release cooldown, 6 motion not initialised, 7 busy`.

**Firmware verification status:** source-complete and source-inspection reviewed only. No ESP32/Arduino toolchain or board is available here; **compile, flash and bench tests are not done**. STS3215 IDs/baud/internal limits, TTL level shifting, GPIO26 boot state/load contact, E-stop FAULT, heartbeat loss, pulse/dwell, MOVE rejection in FAULT and trigger calibration must pass [`docs/AUTOFIRE.md`](docs/AUTOFIRE.md) commissioning before live use.

---

## Power, E-stop & safety interlocks

![ZAMASU power distribution and safety interlock diagram with turret 3S path, blaster battery path, E-stop contactor, fire-enable, fuse/rating gates and commissioning proof](docs/images/power_interlock.png)

*Power topology and interlocks (design intent; not a certified wiring diagram). Full-resolution diagram and notes are in [`docs/GALLERY.md`](docs/GALLERY.md#8-power-distribution--safety-interlocks).*

### Lane A — turret 3S LiPo power path

`Turret 3S LiPo (+) 11.1 V nom / 12.6 V full` → **main fuse close to battery pack** (baseline 5 A — measure and resize) → **manual DPST power cutoff (item 15)** → **E-stop/contactor main contacts (DC-rated, fail-safe, non-auto-restart, flyback diode)** → distribution bus:

- **12 V STS3215 pan/tilt servo bus** through a verified 3.3 V-compatible half-duplex adapter/level shifter rated **≥ 12.6 V on power** with common ground → 2 × STS3215 (pan ID 1 ±120°, tilt ID 2 ±10°, 1 Mbaud TTL; configure internal limits as a second layer).
- **Fused 5 V BEC ≥ 2 A** → **MG90S trigger servo** (GPIO13 PWM 50 Hz, 500–2500 µs; defaults release 1150 / pull 1850 µs). Stays powered in firmware SAFE/FAULT/heartbeat loss by design so the ESP32 can actively hold/command trigger release. **Never** from ESP32 3V3, GPIO or laptop USB. Hardware E-stop/contactor removes the BEC too.
- **ESP32 logic supply / USB as applicable** — verify board/adapter power sequencing and back-feed protection; common ground mandatory.

### Lane B — blaster battery power path

`Blaster battery (+)` (own pack per manual; item 22) → **inline XT30 / rated harness** (rated wire/connector/branch fuse, strain-relieved exit) → **E-stop safety contact (NO) in series in blaster positive** (opens when E-stop/contactor drops out; same hardware E-stop must kill blaster supply including a separate pack; fail-safe, no auto-restart) → **fire-enable load contact (NO)** (opto-isolated MOSFET/relay module, GPIO26 active-high with external 10 kΩ pull-down holding reset/boot OFF; opens at boot/SAFE/FAULT/heartbeat timeout; DC-rated for blaster stall/inrush or pilots a rated DC relay) → **blaster drive (+)**. Battery negative returns per blaster wiring.

**Fire-enable rules:** gates **blaster battery/drive power only** — never servos, BEC, ESP32 or MG90S; never route blaster motor current through ESP32, GPIO or logic ground; verify the real module's active level and safe boot/reset state with a meter; if using a shared turret pack, the blaster manual must permit it, and wiring/fuse must be sized for the combined load.

### Safety invariants & failure behavior

1. **Hardware E-stop/contactor is the primary safety layer:** its NC safety loop directly holds a DC-rated contactor/relay coil energized and, on E-stop press or loop break, drops the **12 V servo bus + 5 V MG90S BEC + blaster supply (incl. separate blaster pack)**. Fail-safe, non-auto-restart, deliberate reset/start required; flyback diode across coil; fuse/protect coil. Verify ratings and prove power removal under load.
2. **Fire-enable gates blaster power only:** GPIO26 drives opto input only; external 10 kΩ pull-down holds active-high output LOW at reset/boot; load contact open at reset/boot/SAFE/FAULT/timeout; closes only in ARMED/FIRING. Verify load-contact/relay DC rating for blaster stall/inrush or pilot a DC-rated relay. Never substitute for E-stop.
3. **MG90S trigger fail-safe caveat:** MG90S remains powered during firmware SAFE/FAULT/HB timeout so release is actively commanded, while blaster power is removed by fire-enable/E-stop. MG90S is **not fail-safe unpowered** — with blaster unpowered and darts removed, cut 5 V mid-pull and confirm the real trigger returns; add return spring or spring-return actuator if needed.
4. **GPIO27 is monitor-only:** dry NC loop contact to GND, `INPUT_PULLUP`: closed = LOW, open/broken wire = HIGH → latched FAULT, trigger release, fire-enable OFF, MOVE rejected; explicit SAFE after closure, ARM never clears FAULT.
5. **Fuse/rating gates:** 5 A main fuse is only a baseline; measure steady/stall/inrush for 2× STS3215 + MG90S + blaster and size main fuse, BEC branch fuse, relay coil protection and blaster inline harness within wire/connector/switch/battery ratings; holders ≥12.6 V DC; DPST cutoff DC-rated for full load; **never bypass or oversize a fuse to stop nuisance trips**.
6. **TTL interface caveat:** FE-URT-2 representative TTL side is specified 4.8–12 V, below a charged 3S pack (12.6 V). Buy an adapter explicitly rated ≥12.6 V or use an ESP32 3.3 V↔TTL half-duplex level shifter with common ground (GPIO17/16/4); never connect 12 V to ESP32 pins.
7. **Commissioning proof:** with darts removed and blaster isolated, press E-stop with a test load/meter and verify all three feeds (12 V servo bus, 5 V BEC output, blaster contact feed) are dead; release must not restart; open loop wire drops contactor; GPIO26 LOW/load contact open at reset/SAFE/FAULT/timeout; GPIO27 behavior; trigger returns with 5 V removed; close all gates in [`docs/AUTOFIRE.md`](docs/AUTOFIRE.md) §9 and [`docs/SAFETY.md`](docs/SAFETY.md) before live firing.

All electrical ratings, E-stop/contactor and blaster interruption behavior, trigger linkage and BEC thermal/fit are **not physically tested** here. See [`docs/SAFETY.md`](docs/SAFETY.md) and [`docs/AUTOFIRE.md`](docs/AUTOFIRE.md) §4–§9 for full requirements.

---

## Verification

### Current self-check matrix

| Check | Status | Details |
|---|---|---|
| `cad/build.py` — BREP validity, watertight STLs, bed fit, static/tilt envelope, moving-vs-static overlaps | **PASS** | 10 unique/13 instances, 18 reference envelopes; envelopes 200.12 × 222.06 × 294.53 mm static, 200.12 × 245.31 × 295.64 mm at −10°; 0 overlaps > 2 mm³; see [`verification_autofire.md`](verification_autofire.md) |
| `cad/check_static.py` — pairwise static check | **PASS** | 31 shapes, 46 bbox-overlap pairs checked, 0 flagged, 0 errors; `static_collision_report.json` |
| `software/test_protocol.py` | **PASS (7/7)** | Checksum/framing round-trip and malformed rejection, `HB` frame, clamps ±120°/±10°, FIRE 60–350 ms limits, NaN MOVE rejection, STATUS parse, parser errors |
| `software/test_autoturret_logic.py` | **PASS (12/12)** | Fake clock/detector/link tests: no `--arm` never fires; aim dwell→ARM→FIRE; cooldown; target loss SAFE; outside aim box never fires; clamps; E-stop SAFE; stale telemetry; FAULT reset; max shots final pulse; link error; dry-run never arms |
| `py_compile` and `software/auto_turret.py --help` | **PASS** | Host source syntax/CLI import check |
| ESP32 firmware compile, flash, bench tests | **NOT DONE** | Source-complete only; no ESP32/Arduino toolchain or board here |
| Live host camera, OpenCV, pyserial threads, preview | **NOT RUN** | OpenCV/pyserial/camera absent here; host exercised only with fake detector/link/clock |
| Hardware/electrical/physical verification | **NOT VERIFIED** | MG90S/trigger/Bowden/return spring geometry, BEC, fire-enable module/relay, E-stop/contactor, fuses/wire/TTL interface, real currents, physical fit and E-stop power removal all require hardware tests |

**Historical scope warning:** `verification_independent_final.md` and `verification_independent_geometry.md` are independent audits of the **pre-auto-fire manual-firing package** at commit `3f7cdc5`; their shape counts/verdicts do not cover the integrated trigger bracket, MG90S envelope, fire-enable module, firmware or software. The current auto-fire self-check is [`verification_autofire.md`](verification_autofire.md).

### Reproducing the CAD checks and tests

CAD requirements: Python 3.10+, CadQuery 2.8+, trimesh, numpy (Pillow for research/rendering only). From the project root:

```bash
python3 cad/build.py            # ~20–35 s here; regenerates STL/STEP + verification.json
python3 cad/check_static.py     # ~10–20 s; writes static_collision_report.json
```

`cad/build.py` exits successfully only if every printed part is a valid BREP, every printed STL is watertight/winding-consistent, all parts fit the 220 × 220 × 250 mm bed, the hard envelope passes at level and tilt endpoints, and no moving-vs-static overlap exceeds 2 mm³. Tilt is sampled at −10°/0°/+10°; pan rotation and dense sampled tilt were only in the historical independent pre-auto-fire audit. To adapt dimensions, edit `cad/params.py` and rebuild both scripts.

Hardware-free software tests (standard library only; no OpenCV/pyserial needed):

```bash
python3 software/test_protocol.py          # 7 tests
python3 software/test_autoturret_logic.py  # 12 tests (fake clock/detector/link)
python3 -m py_compile software/auto_turret.py software/turret_protocol.py software/test_protocol.py software/test_autoturret_logic.py
python3 software/auto_turret.py --help
```

### Reproducing the gallery

Requirements: CadQuery/OCP, NumPy, Pillow, trimesh, DejaVu fonts (`/usr/share/fonts/truetype/dejavu/`). From the project root:

```bash
python3 tools/render_gallery.py --list                  # generator names
python3 tools/render_gallery.py                         # render all images + brand assets + part cards
python3 tools/render_gallery.py --only brand hero architecture power
```

`tools/render_lib.py` projects actual CadQuery tessellations/STL meshes with an orthographic camera, directional shading and a per-pixel z-buffer, then composites with Pillow; no stock photos, GPU, display or external rendering service are used. The 2D sheets are drawn from `cad/params.py`, `verification.json`, firmware/software defaults and docs values. Outputs go to `docs/images/` and `docs/images/parts/`; see [`docs/GALLERY.md`](docs/GALLERY.md).

---

## Quick start & bring-up order

Live host requirements and usage are in [`software/README.md`](software/README.md) (`python3 -m pip install -r software/requirements.txt`). Firmware build/flash/bench steps are in [`firmware/README.md`](firmware/README.md): install ESP32 core + ESP32Servo, compile `firmware/turret_controller/turret_controller.ino` and flash — **not done in this environment**. Start with the trigger linkage disconnected, blaster unpowered and darts removed.

Safe host sequence after firmware bench checks:

```bash
# 1. No serial/hardware: tune HSV/target box; never sends ARM/FIRE
python3 software/auto_turret.py --dry-run --camera 0 --preview

# 2. Camera aim/tracking only (no --arm): remains permanently SAFE
python3 software/auto_turret.py --port /dev/ttyACM0 --camera 0 --preview

# 3. Only after all hardware/bench gates are closed:
python3 software/auto_turret.py --port /dev/ttyACM0 --camera 0 --arm
```

Use `--port COM5` on Windows. Close the Arduino Serial Monitor before running the host; two programs cannot own the serial port at once. Calibrate signs (`--pan-sign`/`--tilt-sign` and firmware constants), servo soft limits/internal limits, trigger release/pull PWM (`TRIGGER_RELEASE_US`/`TRIGGER_PULL_US`) and target HSV/lighting on the actual build. Mechanical/optical alignment, camera field of view and ballistic calibration are physical tasks outside the software.

---

## Verification gates before printing or powered/live use

Do **not** print final structural parts or apply power until these are measured/checked against `cad/params.py` and closed on real hardware (summary; full lists in [`docs/DESIGN.md`](docs/DESIGN.md) §7.2, [`docs/AUTOFIRE.md`](docs/AUTOFIRE.md) §9, [`docs/SAFETY.md`](docs/SAFETY.md) and [`verification_autofire.md`](verification_autofire.md)):

1. **Blaster and trigger:** measure Worker Nightingale 1.0 with magazine/rails/grip; confirm envelope, top-rail/height margins, trigger/guard location and force/travel; confirm Bowden anchor/clevis/routing and return spring clear over full tilt ±10° and pan ±120°; verify the physical trigger returns when servo power is removed (add a light return spring or spring-return actuator if it sticks).
2. **MG90S and bracket:** caliper-verify body (assumed 22.8 × 12.4 × 28.5 mm), ear span/thickness/hole pitch (assumed 32.1 × 12.4 × 2.5, 27.5 mm pitch), shaft/horn/wire exit and stall current; test cutout `23.2 × 12.8` and Ø2.4 ear holes on a coupon; confirm horn/Bowden/clevis/return-spring clearances and actual ear underside/shelf stack (5.5 mm clamp).
3. **Servos/adapter/level shifting:** verify STS3215 tab planes, horn holes, plug depth, IDs/baud/internal limits; select an adapter/level shifter compatible with 3.3 V ESP32 logic and ≥12.6 V battery (FE-URT-2 TTL side is only 4.8–12 V and is not compliant on a charged 3S pack without verified regulation).
4. **E-stop/fire-enable/fuses/BEC:** verify DC-rated contactor/relay directly removes **both turret servo bus + 5 V BEC and blaster supply** (including separate blaster pack positive), does not auto-restart, and meets DC ratings; verify fire-enable load contact rating for the real blaster and that GPIO26/load is OFF at boot/SAFE/FAULT/timeout; measure actual currents with 2 × STS3215 + MG90S + blaster and size main/branch fuses, wires, connectors, switches and holders; verify the fused 5 V BEC (≥2 A) voltage margin/thermal/mounting; verify 5 V is not drawn from ESP32 3V3/USB.
5. **Lazy susan/608ZZ/inserts/print fits:** verify OD/ID/thickness/hole pattern/screw heads; print coupons for Ø22.3 bearing pocket, M3 inserts, Ø2.4/Ø3.4 holes, 40.8 mm trough width, camera 1/4"-20 mount and thin webs.
6. **Camera/cables:** verify C920-class body/socket/clip/cable exit; route 30–50 cm tilt-servo extension, trigger-servo lead and webcam USB through service loops; verify no snag through full hand sweep; check 7.4 mm pan-plug gap and under-floor cable gap.
7. **Firmware/host:** compile/flash and run `docs/AUTOFIRE.md` Stage 1–3 bench tests (GPIO26 fire-enable load test, E-stop FAULT, heartbeat loss, pulse/dwell, MOVE-in-FAULT rejection, host `--dry-run`/no-`--arm`/with-`--arm` logic, camera/Hz on the target laptop) before Stage 4 live firing.
8. **Mounting/unmodeled items:** add insulated standoffs for ESP32, retention for BEC/relay/fuse holder/LiPo, strain relief/grommets, and verify the unmodeled fire-enable/BEC/relay/wiring fit inside the base. Add separate branch protection for the 5 V BEC and blaster harness per measured currents; verify contactor/relay coil voltage/flyback and actual contact DC ratings.

---

## Important caveats (read before building or operating)

- **Automatic firing changes the risk profile.** A software-armed trigger can fire without a human pulling it. Read `docs/SAFETY.md` and `docs/AUTOFIRE.md`; the hardware E-stop/contactor, blaster power interruption and trigger-return verification are mandatory, not optional. Do not operate until the staged commissioning in `docs/AUTOFIRE.md` §8 passes with the blaster unpowered and darts removed first.
- **MG90S is not fail-safe unpowered.** Gear friction can hold a pulled trigger if 5 V is lost. Firmware keeps the servo powered in `SAFE`/`FAULT`/heartbeat loss to actively drive release, the fire-enable gates blaster power, and the hardware E-stop/contactor removes the servo/BEC/blaster supply — but you must verify the real trigger returns with 5 V removed and add a light return spring or spring-return actuator if it sticks. Never re-apply blaster power with a stuck trigger.
- **Tight envelope/clearance margins:** ±10° tilt length/height margins are only ~4.7/4.4 mm; blaster-to-trough side clearance 0.4 mm/side; tilt horn/boss radial clearance ~0.50–0.53 mm; near M2 counterbore web 0.69 mm; trigger body-to-blaster gap 8.1 mm; trigger shelf-to-cheek reference 8.5 mm. Print coupons, check for elephant-foot/over-extrusion and re-run CAD checks after any measurement change.
- **Independent audits are pre-auto-fire.** See the scope banners in `verification_independent_final.md` and `verification_independent_geometry.md`; the current auto-fire self-check is `verification_autofire.md`.
- **Unmodeled auto-fire parts:** Bowden cable/sheath, clevis, full horn sweep, M2 screws, 5 V BEC, relay/contactor, BEC branch fuse holder, fire-enable leads, trigger-servo cable and service loops are not in the interference checks. The fire-enable envelope is generic; the real module/relay and BEC must be measured/fitted and mounted with insulation/ventilation.
- **Serial-bus adapter voltage:** FE-URT-2 representative TTL side is specified 4.8–12 V, below a charged 3S pack (12.6 V). Buy an adapter explicitly rated ≥12.6 V or use an ESP32 3.3 V↔TTL half-duplex level shifter with common ground; see `firmware/README.md`.
- **E-stop/fuse ratings:** the modeled Schneider XB5AS8442 NC contact block is not rated to break servo/blaster stall current; use its NC loop to pilot a DC-rated contactor/relay that removes turret servo bus, 5 V BEC and blaster supply. “Start with 5 A” may nuisance-trip when the auto-fire loads are added — measure and size fuses/branches; never bypass or upsize to silence nuisance trips. Fuse holders, wires, connectors, switches and fire-enable load contacts must be DC-rated for 12.6 V and actual currents; verify flyback diode and contactor coil ratings.
- **Cable service loops:** pan ±120°/tilt ±10° require long flexible servo leads (stock tilt pigtail ~15 cm is short), long USB cable and a trigger-servo lead dressed down from the right cradle to the base; verify full sweep by hand.
- **No physical prototype or photograph:** all gallery images are CAD-derived renders. Real hardware fit, firmware behavior, host live path and electrical safety interlocks remain unverified until the gates above are closed.

---

## Repository map

| Path | Contents |
|---|---|
| `README.md`, `docs/GALLERY.md`, `docs/BRAND.md` | Project landing page, visual gallery/atlas and ZAMASU brand guidelines (mark, palette, wordmark, voice, provenance) |
| `docs/images/`, `docs/images/parts/` | Generated brand assets, gallery sheets, architecture/power diagrams, dimension/motion/closeup visuals and 10 individual part cards |
| `tools/render_gallery.py`, `tools/render_lib.py` | Reproducible CPU renderer over CadQuery/STL geometry, Pillow diagrams and ZAMASU brand assets |
| `cad/params.py` | Single source of truth for all dimensions (mm), including trigger servo/bracket, BEC/fire-enable envelopes and clearances. Edit here first. |
| `cad/parts_base.py` | Foot, base floor (with fire-module tie slots), base shell, top deck, pan servo bracket, turntable |
| `cad/parts_motion.py` | Yoke, pivot spacer, cradle frame (with integrated MG90S shelf/web/cutout/ear holes), camera platform |
| `cad/parts_ref.py` | Non-printed reference envelopes (blaster, webcam, STS3215 servos/horns, bearing, electronics, E-stop, switch, **MG90S trigger servo**, **fire-enable module**) |
| `cad/build.py` | Rebuilds all STL/STEP files, writes `verification.json`; runs envelope/tilt-sweep/moving-vs-static checks including the trigger servo in the tilt group |
| `cad/check_static.py` | Static pairwise interference check across all printed/reference shapes; writes `static_collision_report.json` |
| `stl/*.stl` | Current print-oriented STLs for the 10 unique printed parts + `turret_assembly_preview.stl` (all components, not for printing) |
| `step/parts/*.step` | Individual printed parts in world assembly coordinates |
| `step/zamasu_assembly.step` | Full ZAMASU assembly STEP (`ZAMASU_foam_dart_turret`) with printed parts + reference envelopes |
| `verification.json`, `static_collision_report.json` | Current build/geometry/envelope/collision/clearance reports |
| `verification_autofire.md` | **Current self-check** of auto-fire CAD/static checks + software tests, firmware/live-path status and open hardware gates |
| `verification_independent_final.md`, `verification_independent_geometry.md` | **Historical pre-auto-fire independent audits** of commit `3f7cdc5` (bannered with scope note; do not treat as auto-fire verification) |
| `firmware/turret_controller/turret_controller.ino` | ESP32 Arduino firmware: ASCII checksummed protocol, STS3215 bus, MG90S PWM, fire-enable/E-stop/watchdog/limits (source-complete, **uncompiled/untested**) |
| `firmware/README.md` | Pinout, wiring assumptions, protocol, state machine, bench test and calibration guide |
| `software/auto_turret.py` | Laptop host: OpenCV HSV detection, PID aim, aim-box lock, explicit `--arm` fire gate, cooldown/max shots, heartbeat thread, preview/dry-run |
| `software/turret_protocol.py`, `software/test_protocol.py` | Shared protocol framing/parser + 7 hardware-free unit tests |
| `software/test_autoturret_logic.py` | 12 hardware-free tests of the host lock/arm/fire/SAFE state machine with fake clock/detector/link |
| `software/requirements.txt`, `software/README.md` | Host dependencies and usage/options/limitations |
| `docs/AUTOFIRE.md` | **Auto-fire source of truth:** architecture, CAD placement, Bowden/MG90S fail-safe caveat, power/E-stop/fire-enable wiring, firmware/host behavior, ORCAS gaps, staged commissioning, open gates |
| `docs/SAFETY.md` | Hazards, hard rules, automatic-firing rules, E-stop/contactor + fire-enable architecture, return-spring caveat, pre-op checklist |
| `docs/DESIGN.md` | Architecture, coordinate system, stack-ups, auto-fire bracket/fire-module placement, clearances, assumptions and open items |
| `docs/BOM.md` | Complete 26-item accounting + extra auto-fire kit **A1–A7**, printed parts/masses, fastener schedule, tools |
| `docs/PRINTING.md` | Materials, orientation, supports (including new trigger shelf), tolerances/coupons, post-processing |
| `docs/ASSEMBLY.md` | Step-by-step mechanical/electrical/wiring assembly, trigger/Bowden/fire-enable/BEC installation, calibration/commissioning |
| `research/` | Source-cited component/blaster/bearing research and ORCAS firmware/software/hardware audits (pre-auto-fire background; bannered where they say manual/no trigger) |

---

## Safety in one paragraph

This device combines a 3S LiPo, motor-driven pan/tilt, an automatic trigger actuator and a foam-dart blaster that can cause eye injury. Treat it as a real projectile device: always wear impact-rated eye protection, keep the muzzle pointed at a safe target/backstop, keep people and animals out of the line of fire, unload darts and disconnect power when adjusting or storing, and charge LiPo packs only outside the turret on a non-flammable surface using a balance charger and fire-resistant bag. Verify the hardware E-stop/contactor removes all motive/blaster power (servo bus, 5 V BEC and blaster supply) and use the fuse/cutoff/fire-enable layers in `docs/SAFETY.md`. Never leave the turret armed, loaded or powered unattended. Local law and a site-specific safety assessment apply; this package is not certified or legally compliant for any particular use.

---

## License / provenance

**ZAMASU** is the project name and visual identity created for this design package (reticle-Z monogram, tracked wordmark, obsidian/jade palette; see [`docs/BRAND.md`](docs/BRAND.md)). The name and identity are not affiliated with, sponsored by or endorsed by any other project, brand or franchise. Original CAD, documentation, firmware, software and CAD-derived gallery renders in this repository were created for this project from the 26-item list, the public ORCAS audits in `research/`, and public component research. Purchased component dimensions and vendors remain subject to their own datasheets and your physical verification. ORCAS was used only as concept inspiration and historical audit provenance; no ORCAS code is copied. No physical photographs or stock imagery are included; all gallery visuals are generated from the repository's own geometry/data by `tools/render_gallery.py`.
