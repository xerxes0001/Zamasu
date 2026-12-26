# ZAMASU Visual Gallery & CAD-Derived Render Atlas

This gallery is the visual companion to the [main README](../README.md) and the **ZAMASU** identity guide in [BRAND.md](BRAND.md). Every image here is a **CAD-derived render or drawing**, generated from the repository's own CadQuery geometry, STL meshes, `cad/params.py` values and verification data. There are **no physical photographs** in this repository, and none of these images is a photograph of an assembled, powered or fired device.

> **What the pictures do and do not prove.** Opaque colored bodies are modeled printed parts; translucent "ghost" bodies are purchased-part reference envelopes; dimensions and annotations are drawn from `cad/params.py` and `verification.json`. The images show the **modeled design intent** only. They are not evidence that the ESP32 firmware is compiled/tested, that the laptop camera/serial path has run, or that real trigger linkage, MG90S geometry, 5 V BEC, fire-enable module, E-stop/contactor or blaster power interruption work on hardware. Read [SAFETY.md](SAFETY.md), [AUTOFIRE.md](AUTOFIRE.md) and [verification_autofire.md](../verification_autofire.md) before building or applying power.

---

## 0. ZAMASU brand identity

![ZAMASU brand banner — reticle-Z monogram, ZAMASU wordmark and turret descriptor](images/zamasu_banner.png)

*ZAMASU identity banner.* The project uses a **reticle-Z monogram** (segmented targeting ring, cardinal ticks and a geometric Z with jade diagonal and cloud-white bars), a bold tracked **ZAMASU** wordmark, and an obsidian/void + jade palette with ion-violet, signal-amber and alert-rose functional accents. Full usage rules, color values, typography and provenance are in [BRAND.md](BRAND.md).

![ZAMASU reticle-Z mark on an obsidian tile](images/zamasu_mark.png)

*Standalone mark (`images/zamasu_mark.png`).* It is built from Pillow vector primitives in `tools/render_gallery.py`; no character art, borrowed logos or stock imagery is used.

![ZAMASU identity sheet showing the primary lockup, palette and type/voice rules](images/zamasu_brand_sheet.png)

*Identity sheet (`images/zamasu_brand_sheet.png`): primary lockup, color system, typography sample and voice rules.* Rebuild all three brand assets with `python3 tools/render_gallery.py --only brand`.

---

## 1. Hero — the modeled ZAMASU turret

![CAD-derived hero render of the ZAMASU auto-fire foam-dart turret with brand lockup and system snapshot](images/hero_turret.png)

*Software-rendered hero view of the full assembly from CadQuery tessellations, framed with the ZAMASU lockup and system snapshot. Opaque printed parts use the ZAMASU colorway: dark-teal base floor, teal shell and aqua deck/pan bracket, emerald turntable, ion-violet yoke, amber spacer, orange cradle frame with the integrated MG90S trigger bracket, rose camera platform and slate feet. Translucent reference envelopes show the Worker Nightingale 1.0-class blaster, 12 V pan/tilt STS3215 servos, MG90S trigger servo, webcam, LiPo, ESP32, adapter, E-stop, switch and fire-enable module. The `*LINKAGE UNVERIFIED` note and all build/verification caveats remain visible. No physical prototype or photo is depicted.*

**High-level facts encoded in the model**

| Quantity | Modeled value | Source |
|---|---|---|
| Hard envelope limit | **300 mm H × 250 mm L × 250 mm W** | `cad/params.py` (`ENV_H`, `ENV_L`, `ENV_B`) |
| Static envelope at tilt 0° | **200.12 W × 222.06 L × 294.53 H mm** padded OCC bbox | `verification.json` |
| Tilt-sweep envelope at −10° | **200.12 W × 245.31 L × 295.64 H mm** | `verification.json` |
| Tilt-sweep envelope at +10° | **200.12 W × 245.31 L × 293.90 H mm** | `verification.json` |
| Printed parts | **10 unique / 13 instances**; all valid BREP + watertight STLs | `verification.json` |
| Printed solid-equivalent mass | **986,434 mm³ ≈ 1.25 kg** at PETG 1.27 g/cm³ | `docs/BOM.md` §2 |
| Moving-vs-static overlaps > 2 mm³ at −10°/0°/+10° | **0 flagged**, max 0.00 mm³ | `verification.json` |
| Static pairwise check | **31 shapes, 46 bbox-overlap pairs, 0 flagged, 0 errors** | `static_collision_report.json` |

---

## 2. Annotated overview

![ZAMASU annotated CAD overview of the turret assembly](images/annotated_overview.png)

*Annotated assembly overview.* The callouts identify the main structural and reference groups in the modeled stack: base enclosure, pan drive, tilted yoke/cradle, blaster trough, camera platform and the auto-fire trigger and fire-enable hardware. Callout placement is cosmetic; drive dimensions and positions come from `cad/params.py`.

---

## 3. Exploded assembly

![ZAMASU exploded CAD view of the printed structure and reference packages](images/turret_exploded.png)

*Exploded assembly view of the printed structure and major reference components.* Use this as a visual guide to the stack-up order: base floor/shell/deck → pan bracket and servo → lazy susan and turntable → yoke and bearing/pivot → cradle frame with mast pads → camera platform → blaster, camera and electronics/service envelopes. For the complete fastener schedule, assembly sequence and torque/engagement notes, use [ASSEMBLY.md](ASSEMBLY.md) and [BOM.md](BOM.md) §3.

---

## 4. Printed-parts gallery

![ZAMASU printed-parts gallery of all 10 unique parts with dimensions](images/parts_gallery.png)

*All 10 unique printed parts rendered from the print-oriented STLs in `stl/`.* Dimensions shown are from `verification.json`; PETG density 1.27 g/cm³ at 100% infill gives a conservative solid-equivalent mass, not a slicer estimate. TPU is allowed for the feet; structural PETG is recommended.

### Printed-parts matrix

| Part (card) | Qty | Print dims X × Y × Z (mm) | Solid volume (mm³) | Solid-equiv. mass | Role / key feature |
|---|---:|---|---:|---:|---|
| [ `foot` ](images/parts/foot.png) | 4 | 22.1 × 22.1 × 10.1 | 3,753.4 ea | 4.77 g ea / 19.07 g total | 10 mm feet bonded under base corners; TPU preferred |
| [ `base_bottom_plate` ](images/parts/base_bottom_plate.png) | 1 | 200.1 × 200.1 × 18.0 | 167,455.9 | 212.67 g | Base floor + LiPo tray walls; fire-enable tie slots at (−85, −65)/(−66, −65); underside on bed |
| [ `base_shell` ](images/parts/base_shell.png) | 1 | 200.1 × 200.1 × 38.1 | 115,045.2 | 146.11 g | Perimeter wall + bosses; rear E-stop/rocker cut-outs and +X USB hole |
| [ `top_deck` ](images/parts/top_deck.png) | 1 | 200.1 × 200.1 × 4.1 | 145,192.6 | 184.39 g | 8 lazy-susan slots, central clearance, Ø10 cable hole at (90, −50) |
| [ `pan_servo_bracket` ](images/parts/pan_servo_bracket.png) | 1 | 53.0 × 48.0 × 4.0 | 7,297.7 | 9.27 g | 4 mm pan STS3215 bracket on base floor; idler/connector windows |
| [ `turntable` ](images/parts/turntable.png) | 1 | 176.1 × 176.2 × 17.5 | 157,652.0 | 200.22 g | Printed plate-down; hub down to Z=52.6; M3 captive hex-nut pockets |
| [ `yoke` ](images/parts/yoke.png) | 1 | 69.4 × 104.0 × 156.0 | 180,843.2 | 229.67 g | Base + asymmetric cheeks; Ø22.3 × 7.0 608ZZ pocket, tilt-servo seat, yoke-bolt holes |
| [ `pivot_spacer` ](images/parts/pivot_spacer.png) | 1 | 12.0 × 12.0 × 4.0 | 230.7 | 0.29 g | OD12 × Ø8.4 bore spacer; contacts 608ZZ inner race and left arm |
| [ `cradle_frame` ](images/parts/cradle_frame.png) | 1 | **87.4 × 188.0 × 175.0** | 158,292.6 | 201.03 g | Trough + arms + masts + camera pads + **integrated MG90S trigger bracket** (see §6) |
| [ `camera_platform` ](images/parts/camera_platform.png) | 1 | 100.0 × 100.0 × 4.0 | 39,410.5 | 50.05 g | Separate camera shelf; 1/4"-20 mount hole at (0, −5); M3 counterbores |
| **Total** | **13** | — | **986,434.0** | **≈ 1,252.8 g** | **≈ 1.25 kg solid PETG equivalent** (actual parts with walls/infill lighter) |

Useful reminders from `docs/BOM.md`:

- `stl/turret_assembly_preview.stl` is an **all-shape visual preview**, not a manufacturing STL; do not print it.
- All printed STLs fit a **220 × 220 × 250 mm** bed; largest XY extent is 200.1 mm (base plates) and largest Z is 175.0 mm (`cradle_frame`).
- Print coupons first for the 608ZZ pocket, M3 heat-set inserts, Ø2.4 ear holes, 23.2 × 12.8 trigger cutout and thin webs.

### Individual part cards

<table>
  <tr>
    <td width="50%"><img src="images/parts/foot.png" alt="foot render" width="100%"><br><b>foot ×4</b> — 22.1 × 22.1 × 10.1 mm; bonded under base corners.</td>
    <td width="50%"><img src="images/parts/base_bottom_plate.png" alt="base bottom plate render" width="100%"><br><b>base_bottom_plate</b> — 200.1 × 200.1 × 18.0 mm; floor, LiPo tray, fire-enable tie slots.</td>
  </tr>
  <tr>
    <td><img src="images/parts/base_shell.png" alt="base shell render" width="100%"><br><b>base_shell</b> — 200.1 × 200.1 × 38.1 mm; rear panel cut-outs and USB hole.</td>
    <td><img src="images/parts/top_deck.png" alt="top deck render" width="100%"><br><b>top_deck</b> — 200.1 × 200.1 × 4.1 mm; bearing slots and cable hole.</td>
  </tr>
  <tr>
    <td><img src="images/parts/pan_servo_bracket.png" alt="pan servo bracket render" width="100%"><br><b>pan_servo_bracket</b> — 53.0 × 48.0 × 4.0 mm; pan STS3215 mounting plate.</td>
    <td><img src="images/parts/turntable.png" alt="turntable render" width="100%"><br><b>turntable</b> — 176.1 × 176.2 × 17.5 mm; rotates on the 4-inch lazy susan.</td>
  </tr>
  <tr>
    <td><img src="images/parts/yoke.png" alt="yoke render" width="100%"><br><b>yoke</b> — 69.4 × 104.0 × 156.0 mm; 608ZZ pocket and tilt-servo cheek.</td>
    <td><img src="images/parts/pivot_spacer.png" alt="pivot spacer render" width="100%"><br><b>pivot_spacer</b> — 12.0 × 12.0 × 4.0 mm; bearing inner-race spacer.</td>
  </tr>
  <tr>
    <td><img src="images/parts/cradle_frame.png" alt="cradle frame render" width="100%"><br><b>cradle_frame</b> — 87.4 × 188.0 × 175.0 mm; blaster trough, masts, camera pads and MG90S bracket.</td>
    <td><img src="images/parts/camera_platform.png" alt="camera platform render" width="100%"><br><b>camera_platform</b> — 100.0 × 100.0 × 4.0 mm; separate camera shelf.</td>
  </tr>
</table>

---

## 5. Dimensions, clearances and motion envelope

### Dimensioned orthographic sheet

![ZAMASU dimensioned front and side elevations with hard-envelope and Z-stack footnotes](images/turret_dimensions.png)

*Front (+Y view) and right-side elevations drawn from the actual modeled envelopes.* The dashed box is the **250 L × 250 W × 300 H mm** hard limit. Dimensions are in millimeters. The footer records the Z-stack anchors: floor Z=0, feet 0–10, base plate 10–28, base shell 14–52, top deck 52–56, bearing 56–63.94, turntable 64–70, tilt axis Z=173, cradle 86.5–261.5, camera platform 261.5–265.5, webcam reference top 294.5 mm.

**Envelope and margin table (padded OCC bounding boxes)**

| Configuration | Width X (mm) | Length Y (mm) | Height Z (mm) | Margin to 250 W / 250 L / 300 H |
|---|---:|---:|---:|---|
| Hard limit | 250 | 250 | 300 | — |
| Static, tilt 0° | 200.12 | 222.06 | 294.53 | 49.88 W / 27.94 L / 5.47 H |
| Tilt sweep, −10° | 200.12 | 245.31 | 295.64 | 49.88 W / **4.69 L** / **4.36 H** |
| Tilt sweep, +10° | 200.12 | 245.31 | 293.90 | 49.88 W / **4.69 L** / 6.10 H |

The ±10° tilt margins are intentionally tight (~4.7 mm length, ~4.4 mm height). Real blaster accessories, camera mounts, straps, Bowden cable and service loops can consume them; re-run `cad/build.py` after any measurement change.

**Modeled Z-stack**

| Z range (mm) | Element | Notes |
|---:|---|---|
| 0–10 | `foot` ×4 | Bonded to base underside; under-floor cable gap |
| 10–14 | base floor | Part of `base_bottom_plate` (print spans 10–28 incl. tray walls) |
| 14–52 | `base_shell` | Rear E-stop at X=−40/Z=34, rocker at X=+40/Z=34, USB hole at +X wall Y=−60/Z=30 |
| 52–56 | `top_deck` | 8 radial bearing slots; Ø10 cable hole at (90, −50) |
| 56–63.94 | 4-inch lazy susan | OD 101.6 × ID 56.7 × 7.94 mm reference |
| 64–70 | `turntable` | Hub extends down to Z=52.6; hook-up to yoke at Z=70 |
| 70–226 | `yoke` | Yoke base Z=70–76; tilt axis at Z=173 |
| 86.5–261.5 | `cradle_frame` | Floor/trough, arms to Z=196, mast pads to Z=261.5 |
| 90.5–255.5 | Blaster reference envelope | 40 (X) × 220 (Y) × 165 (Z) mm; Y=−110…+110, X=−20…+20 |
| 157–160 | MG90S trigger shelf | Integral to `cradle_frame` right side; slot body below |
| 173 | Tilt axis | Lowered 7 mm for blaster-top/camera-platform clearance |
| 261.5–265.5 | `camera_platform` | Separate 100 × 100 × 4 mm shelf; 6 mm above blaster top |
| 294.5 | Webcam reference top | 94 × 24 × 29 mm C920-class envelope; 1/4"-20 mount at (0, −5) |

**Selected geometry/clearance checks from `verification.json`**

| Check | Value |
|---|---:|
| Blaster tray side clearance | 0.4 mm/side (40.8 mm trough vs 40 mm envelope) |
| Tilt horn to cheek hole radial clearance | 0.53 mm |
| Tilt coupler boss to cheek hole radial clearance | 0.50 mm |
| Camera platform underside to blaster reference top | 6.0 mm |
| Camera body bottom to blaster reference top | 10.0 mm |
| Pan servo case top to deck underside | 3.7 mm |
| Pan plug bottom to turntable | 7.4 mm |
| Trigger shelf to tilt-servo envelope clearance | 30.13 mm |
| Trigger shelf aft edge to swept yoke cheek reference | 8.5 mm |
| Trigger servo body to blaster X gap | 8.1 mm |

### Pan/tilt motion envelope

![ZAMASU motion-envelope sheet showing tilt sweep at minus ten, zero and plus ten degrees with pan and tilt gauges](images/motion_envelope.png)

*Motion-envelope sheet.* The cradle, blaster, camera and trigger hardware tilt about the horizontal tilt axis at **Z = 173 mm**; the pan axis is vertical through the base center. Firmware limits are **pan ±120°** and **tilt ±10°**, with ramp limits of **60°/s pan** and **20°/s tilt**; host software additionally caps commands at **45°/s pan** and **15°/s tilt**. There is no homing sensor or encoder readback: the cradle must start physically near level 0,0, and servo-internal limits should be configured as a second layer.

**Motion notes**

- Pan is limited to ±120° soft by the servo firmware because the 26-item list has **no slip ring**; camera USB, servo leads and trigger-servo lead must form service loops over the full sweep.
- Tilt is limited to ±10° because of the tight blaster/camera/yoke envelope; the model checks moving-vs-static overlaps only at −10°, 0° and +10° and does not model cable loops, Bowden sheath, springs or real connectors.
- `MOVE` is rejected in `FAULT`; boot starts in `SAFE` with torque off until the first `MOVE` initializes the servo goal/torque.

---

## 6. Auto-fire MG90S trigger bracket close-up

![ZAMASU close-up CAD render of the integrated MG90S trigger bracket on the cradle frame](images/autofire_closeup.png)

*Close-up of the right-side cradle bracket.* Solid orange is the actual printed `cradle_frame` geometry; ghost blue is the blaster reference envelope; ghost yellow is the purchased MG90S-class servo envelope. Numbered markers match the specification panel in the image. The **2 mm Bowden cable, clevis, horn hardware, trigger anchor, trigger guard, return spring and real trigger geometry are not modeled**; the close-up shows where the servo is intended to mount and the modeled clearance to the blaster envelope.

| Feature | Modeled value / location |
|---|---|
| Trigger servo axis | **(X, Y) = (39.5, −51.25) mm** |
| Output shaft direction | **+Z**, shaft tip **Z = 174.0 mm** |
| Modeled horn arm | **15.0 mm toward +Y** (servo horn/sweep conservative radius 20 mm not modeled in detail) |
| MG90S body envelope | **22.8 (X) × 12.4 (Y) × 28.5 (Z) mm**; Z = 141.5–170.0, X ≈ 28.1–50.9, Y ≈ −57.45…−45.05 |
| MG90S ears envelope | **32.1 × 12.4 × 2.5 mm**; modeled ears at **Z = 160–162.5** (underside rests on shelf top Z = 160) |
| Shelf / ears interface | Ears rest on shelf top **Z = 160**; shelf spans **X 20.4–57.0, Y −60…−42.5, Z 157–160** |
| Body cutout through shelf | **23.2 × 12.8 mm** (nominal ~0.2 mm/side around the 22.8 × 12.4 body) |
| Ear mounting holes | **2 × Ø2.4 mm** at **27.5 mm pitch**, X = 25.75 and 53.25, Y = −51.25 (shelf Y through-holes; ears sit at shelf top) |
| Body-to-blaster X gap | **8.1 mm** (blaster envelope X ≤ 20.0 → servo body starts at X = 28.1) |
| Blaster trough side clearance | **0.4 mm/side** against the 40 mm blaster envelope (separate check from trigger gap) |
| Riser web | Integrated into `cradle_frame` right side; overlaps right side wall by 0.5 mm and wall top by 1.0 mm in the CAD union |
| Placement in moving group | Trigger servo reference is included in `cad/build.py`'s tilt-moving group; it tilts with the cradle |

**Mandatory caveats for this subsystem**

- The MG90S body, ears, hole pitch, horn, wire exit and stall current are representative and **not physically verified**. Print the bracket/cradle only after a coupon check against the real servo.
- The 2 mm Bowden cable, clevis, adjustable stop, trigger-guard anchor and return spring are **not modeled**; the real blaster trigger is only estimated near **Y ≈ 0, Z ≈ 183 mm**. Measure its pull travel, force, routing over ±10° tilt/±120° pan and clearance to straps/blaster/magazine before relying on it.
- **MG90S is not fail-safe unpowered.** Metal-gear friction can hold a pulled trigger if the 5 V BEC is removed. Firmware keeps the servo powered in `SAFE`/`FAULT`/heartbeat loss specifically so it can actively command release, while the blaster-power fire-enable and hardware E-stop/contactor remove blaster power. On hardware E-stop/power loss the BEC is removed too: with the blaster unpowered and darts removed, cut 5 V mid-pull and prove the physical trigger returns fully; add a light return spring or a spring-return actuator if it sticks.
- The MG90S must be powered from a separate **fused 5 V BEC ≥ 2 A** on the E-stop/contactor-switched turret bus, **never** from ESP32 3V3, a GPIO pin or laptop USB. Verify actual MG90S voltage, stall/steady current, BEC thermal margin and mounting.

See [docs/AUTOFIRE.md](AUTOFIRE.md) and [docs/SAFETY.md](SAFETY.md) for the full trigger and fail-safe requirements.

---

## 7. System architecture & control spine

![ZAMASU system architecture diagram linking laptop host, USB serial, ESP32 firmware and pan/tilt, trigger and fire-enable outputs above the hardware E-stop/contactor banner](images/system_architecture.png)

*Control and safety architecture.* The laptop performs vision, PID aiming, lock dwell and fire policy; the ESP32 enforces real-time limits, trigger PWM, fire-enable, E-stop monitoring and the heartbeat watchdog; the hardware E-stop/contactor is the independent primary layer.

### Host software (`software/auto_turret.py`)

| Function | Defaults / behavior |
|---|---|
| Detection | USB 1080p camera → BGR→HSV threshold defaults `5,120,80` to `25,255,255` → 5×5 elliptical open/close → largest contour area ≥ 300 px → centroid + bounding box |
| PID aiming | PID defaults pan **40 / 2 / 3**, tilt **22 / 1 / 1.5**; normalised error aim-box radius **0.15**; host rate caps **45°/s pan**, **15°/s tilt**; commands clamped to ±120° / ±10°; signs +1 / −1 (calibratable) |
| Lock dwell | Target present and inside radial aim box continuously for **0.6 s** |
| Fire gate | Requires explicit `--arm`; fresh STATUS ≤ **0.6 s** with `estop_ok=1` and not `FAULT`; lock complete; `SAFE` → host sends `ARM` (throttled) → after firmware reports `ARMED`, sends `FIRE,<ms>` |
| Pulse / cooldown / shot limit | Default `FIRE` pulse **120 ms** (firmware accepts 60–350 ms); shot cooldown **0.8 s**; max **3 shots per lock** by default; after final allowed pulse, waits pulse+50 ms then sends `SAFE` and requires fresh lock |
| Heartbeat | Background thread sends `HB` every **100 ms** only while vision-loop liveness ≤ **300 ms** old; if vision stalls, HB stops → ESP32 300 ms watchdog ⇒ total stall-to-safe ≈ 0.6 s |
| Fault handling | Target loss, target outside aim box, open E-stop/fault, stale telemetry >0.6 s, or serial error → `SAFE` immediately, lock reset, pulse aborted if necessary; host never clears firmware `FAULT` by arming |
| Safe bring-up | `--dry-run` ignores `--arm` and never sends ARM/FIRE; running without `--arm` tracks/aims only and remains permanently `SAFE`; preview overlay shows target box, centroid and aim circle |

### ESP32 firmware (`firmware/turret_controller/turret_controller.ino`)

| Function | Behavior |
|---|---|
| Boot state | **SAFE**: GPIO26 fire-enable OFF, trigger PWM command 1150 µs release, pan/tilt torque off until first `MOVE`; status LED solid; no homing (start near level 0,0) |
| State machine | `SAFE` (boot / SAFE command / heartbeat timeout) → `ARMED` (ARM with healthy E-stop, fresh HB, motion initialized, not FAULT/FIRING) → `FIRING` (FIRE in ARMED; 60–350 ms pulse; auto release at pulse end; 250 ms release dwell not reset by ARM) → `FAULT` (E-stop monitor open; latched; explicit SAFE only after loop closes; ARM never clears FAULT) |
| Motion limits | `MOVE` clamps pan ±120° and tilt ±10°; ramps pan at 60°/s and tilt at 20°/s; first `MOVE` initializes torque/goal; `MOVE` rejected in `FAULT` |
| Trigger timing | GPIO13 PWM 50 Hz, 500–2500 µs; defaults `TRIGGER_RELEASE_US=1150`, `TRIGGER_PULL_US=1850`; FIRE pulse 60–350 ms; 250 ms minimum release dwell; ARM does not bypass dwell |
| Watchdog | No heartbeat for **300 ms** while ARMED/FIRING → trigger release, fire-enable OFF, enter SAFE/fault code 1; re-ARM required |
| E-stop monitor | GPIO27 `INPUT_PULLUP`, dry NC safety-loop contact to GND reads LOW when closed/healthy; open/broken wire = HIGH → latched FAULT, trigger release, fire-enable OFF, MOVE rejected. **Monitor only, not the safety disconnect itself** |
| Fire-enable output | GPIO26 active-high default (`FIRE_EN_ACTIVE_HIGH`), external 10 kΩ pull-down for boot/reset OFF; drives opto-isolated module input only; load contact interrupts blaster battery positive path |
| Status | 5 Hz `STATUS` frame with state, commanded pan/tilt, trigger pulse, fire-enable, E-stop healthy, fault code, uptime; angles are commanded values (write-only STS3215 bus in this revision) |

**Pin map**

| Signal | GPIO | Notes |
|---|---:|---|
| MG90S trigger servo PWM | 13 | 50 Hz, 500–2500 µs; servo power from separate fused 5 V BEC ≥2 A |
| Fire-enable output | 26 | Active-high default; external 10 kΩ pull-down; drives opto input only |
| E-stop/arming loop monitor | 27 | `INPUT_PULLUP`; dry NC contact to GND; closed = LOW; open/broken = HIGH → FAULT |
| Status LED | 2 | Solid SAFE, blink ARMED, fast blink FIRING, off FAULT |
| STS3215 bus TX | 17 | Serial2 TX, 1,000,000 baud 8N1 via 3.3 V-compatible half-duplex level shifter/buffer |
| STS3215 bus RX | 16 | Serial2 RX |
| STS3215 bus DE | 4 | Half-duplex driver enable; goes LOW after transmit |
| Laptop USB serial | native USB | 115200 baud 8N1 |

**Serial protocol (line-based ASCII, checksummed)**

- Host → ESP32 frame: `$<payload>*<XX>\n`, where `XX` is two uppercase hex digits = XOR of every byte in `<payload>` (excluding `$` and `*`). Example: heartbeat payload `HB` ⇒ `'H' ^ 'B' = 0x0A` ⇒ `$HB*0A\n`.
- Commands: `HB`, `SAFE`, `MOVE,<pan>,<tilt>`, `ARM`, `FIRE,<ms>`, `STATUS`.
- Replies/telemetry use the same framed checksum format: `ACK,<CMD>`, `ERR,<code>,<detail>` (codes 1–7) and `STATUS,<state>,<pan>,<tilt>,<trigger_us>,<fire_en>,<estop_ok>,<fault>,<uptime_ms>` at 5 Hz.
- Full host CLI/defaults table and firmware protocol/error-code details are in [software/README.md](../software/README.md) and [firmware/README.md](../firmware/README.md).

> **Status:** firmware is source-complete but **not compiled, flashed or bench-tested** here; the OpenCV/pyserial live camera, threads and preview path has **not been run** (only 7 protocol + 12 host-logic hardware-free tests pass). Physical hardware checks remain mandatory (see §10).

---

## 8. Power distribution & safety interlocks

![ZAMASU power distribution and interlock diagram with two battery paths, E-stop contactor, fire-enable and commissioning notes](images/power_interlock.png)

*Power topology and safety architecture (design intent).* Two independent battery paths are separated unless the blaster manual permits otherwise. The hardware E-stop NC loop holds a DC-rated contactor/relay energized; pressing E-stop or losing the loop drops the contactor and removes all motive/blaster power. GPIO26/GPIO27 are secondary electronic layers, not substitutes for the physical safety chain.

### Lane A — turret 3S LiPo power path

`Turret 3S LiPo (+) 11.1 V nom / 12.6 V full` → **main fuse close to pack** (baseline 5 A — measure and resize) → **manual DPST cutoff (item 15, DC-rated)** → **E-stop/contactor main contacts (DC-rated, fail-safe, non-auto-restart, flyback diode)** → branches:

- **12 V STS3215 pan/tilt servo bus** via a verified 3.3 V-compatible half-duplex adapter/level shifter rated **≥ 12.6 V on power** with common ground → 2 × STS3215 (pan ID 1 ±120°, tilt ID 2 ±10°, 1 Mbaud TTL; configure internal limits as a second layer).
- **Fused 5 V BEC ≥ 2 A** → **MG90S trigger servo** on GPIO13 PWM (50 Hz, defaults release 1150 / pull 1850 µs). Stays powered in firmware SAFE/FAULT/heartbeat loss by design so the ESP32 can actively hold/command trigger release. **Never** power from ESP32 3V3, GPIO or laptop USB; hardware E-stop/contactor removes the BEC too.
- **ESP32 logic supply / USB as applicable** — verify board/adapter power sequencing and USB-vs-battery back-feed protection; common ground mandatory.

### Lane B — blaster battery power path

`Blaster battery (+)` (separate pack per manual, item 22) → **inline XT30 / rated harness** with branch protection/wire/connector ratings measured → **E-stop safety contact (NO)** in series in blaster positive (opens when E-stop/contactor drops out; same hardware E-stop must kill the blaster supply including a separate pack; fail-safe, no auto-restart) → **fire-enable load contact (NO)** (opto-isolated MOSFET/relay module, GPIO26 active-high, external 10 kΩ pull-down holds reset/boot OFF, opens in SAFE/FAULT/boot/heartbeat timeout; contact rated for blaster stall/inrush or pilots a rated DC relay) → **blaster drive (+)**. Fire-enable gates **blaster battery/drive power only**; it must never switch or power servos, BEC, ESP32 or MG90S.

### Safety invariants encoded by the design

1. **Hardware E-stop/contactor removes the 12 V servo bus, the 5 V MG90S BEC and the blaster supply** (including the blaster's separate pack when fitted). E-stop NC loop directly controls the DC-rated contactor/relay coil; release must not auto-restart; require a deliberate reset/start.
2. **Fire-enable gates blaster battery/drive power only.** It is a secondary electronic layer; never route blaster or servo current through ESP32 pins or logic ground.
3. **MG90S power is separate and independently switched.** It runs from a fused 5 V BEC ≥2 A on the E-stop-switched turret bus, not ESP32 3V3/USB, and stays alive during firmware SAFE/FAULT/heartbeat loss so release is actively commanded. On hardware E-stop/power loss the BEC is removed too — verify physical trigger return and add a return spring/spring-return actuator if needed.
4. **Boot/reset defaults are OFF.** GPIO26 active-high default with external 10 kΩ pull-down keeps the fire-enable load contact open at boot/reset; trigger PWM is commanded to release; pan/tilt torque is off until first MOVE. Verify module active level with a meter and never test initial states with the blaster connected.
5. **E-stop monitor is secondary only.** GPIO27 `INPUT_PULLUP` reads the dry NC loop: closed = LOW, open/broken = HIGH → latched FAULT, release trigger, fire-enable OFF, reject MOVE, require explicit SAFE after closure; ARM never clears FAULT.
6. **Ratings are unverified.** Fuse sizing (5 A is a baseline only), wire/connector/switch/contactor/fire-enable DC ratings, BEC thermal margin/mounting, flyback diodes, TTL adapter voltage compliance (FE-URT-2 TTL side 4.8–12 V is below charged 3S 12.6 V) and physical E-stop effectiveness must be measured and proven before live use. See [SAFETY.md](SAFETY.md) and [AUTOFIRE.md](AUTOFIRE.md) §9.

---

## 9. Verification status & how to reproduce the renders

### Verification matrix

| Area | Status in this repository | Evidence / limitation |
|---|---|---|
| CAD rebuild: valid BREP, watertight STLs, bed fit, envelope, tilt sweep, moving-vs-static overlaps | **PASS** (self-check) | `python3 cad/build.py`; `verification.json`; details in `verification_autofire.md` |
| Static pairwise interference check | **PASS** (self-check) | `python3 cad/check_static.py`; 31 shapes, 46 bbox-overlap pairs, 0 flagged, 0 errors |
| Protocol framing/parser/limits | **PASS** (7/7 tests) | `python3 software/test_protocol.py` |
| Host lock/arm/fire/SAFE logic with fake clock/detector/link | **PASS** (12/12 tests) | `python3 software/test_autoturret_logic.py` |
| Host source syntax / help | **PASS** | `py_compile` and `software/auto_turret.py --help` |
| ESP32 firmware compile/flash/bench | **NOT DONE** | No ESP32/Arduino toolchain or board here; source-complete only |
| Live OpenCV camera, pyserial threads, preview | **NOT RUN** | OpenCV, pyserial and camera absent in this environment |
| Physical MG90S/trigger/Bowden/guard/spring geometry | **NOT VERIFIED** | Measured envelopes only; linkage not modeled; trigger estimate Y≈0, Z≈183 |
| 5 V BEC, fire-enable module/relay, E-stop/contactor, fuses, TTL interface | **NOT VERIFIED** | Must measure currents/ratings and prove E-stop removes all three loads |
| Historical independent audits | **PRE-AUTO-FIRE ONLY** | `verification_independent_*.md` cover commit `3f7cdc5` manual package; not this upgrade |

### Regenerating the visuals

The gallery is fully reproducible from the repository (no stock photos, external rendering service or GPU). Requirements: Python 3, CadQuery/OCP, NumPy, Pillow, trimesh, and DejaVu fonts at `/usr/share/fonts/truetype/dejavu/` (standard on many Linux systems).

```bash
# from repository root
python3 tools/render_gallery.py --list          # show generator names
python3 tools/render_gallery.py                 # render every image + 10 part cards
python3 tools/render_gallery.py --only brand hero architecture power   # subset
```

How the images are made:

- `tools/render_gallery.py` imports the actual param geometry builders (`cad/params.py`, `parts_base.py`, `parts_motion.py`, `parts_ref.py`) and the print-oriented STLs; it tessellates/CAD-meshes printed parts and loads `stl/*.stl` for the part cards.
- `tools/render_lib.py` is a small CPU software renderer: orthographic projection, directional flat shading with rim light, per-pixel z-buffer triangle rasterization, premultiplied supersampled antialiasing, soft shadow ellipses, plus Pillow primitives for text, leaders, badges, dimensions and ghost overlays.
- The 2D sheets (dimensions, motion envelope, architecture, power/interlock) are drawn directly with Pillow from `cad/params.py`, `verification.json`, firmware/software defaults and docs values.
- Outputs are written to `docs/images/` and `docs/images/parts/`; image dimensions and sizes can be inspected with any image tool. Re-render after changing CAD parameters or documentation values.

---

## 10. Related documents

- [Main README](../README.md) — overview, design tables, quick start and repository map.
- [BRAND.md](BRAND.md) — ZAMASU brand system: reticle-Z mark, palette, typography, voice rules, provenance and asset rebuild command.
- [DESIGN.md](DESIGN.md) — full CAD design, coordinate system, stack-ups, assumptions and open fit items.
- [AUTOFIRE.md](AUTOFIRE.md) — auto-fire architecture, trigger bracket, wiring, protocol, commissioning stages and gates.
- [SAFETY.md](SAFETY.md) — hazards, mandatory rules, power/E-stop/fire-enable requirements and pre-op checklist.
- [PRINTING.md](PRINTING.md) and [ASSEMBLY.md](ASSEMBLY.md) — print orientation/tolerances and staged assembly/commissioning.
- [BOM.md](BOM.md) — complete 26-item list + A1–A7 auto-fire kit + fasteners + tools.
- [verification_autofire.md](../verification_autofire.md) — current self-check and open hardware gates.
- [software/README.md](../software/README.md) and [firmware/README.md](../firmware/README.md) — host options and firmware pinout/protocol/calibration.

**Bottom line:** the modeled ZAMASU package is visually and dimensionally detailed, and its CAD/static checks plus hardware-free software tests pass; the physical auto-fire upgrade — firmware, live host path, trigger linkage and electrical safety interlocks — is **not yet verified**. Do not load darts or connect blaster power until every gate in `docs/AUTOFIRE.md` §9 and `docs/SAFETY.md` is closed.
