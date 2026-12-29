# AirPlay32 — Prototype A

Four-layer bench-prototype PCB for an ESP32 stereo **line-level** receiver powered by USB-C. The schematic and routed layout are in the KiCad project. There is no receiver firmware or hardware test result in this repository.

[Follow I²S to the left output](docs/airplay32-walkthrough-brief.md): start the interactive schematic canvas, find PCB probe locations, or work through a bench check for a silent channel.

## Connections

- **J1, power:** Use a regulated 5 V USB-C wall adapter rated **1.5 A or more**, with a short, low-resistance cable. J1 is a fixed-5 V sink with a separate 5.1 kΩ pull-down on each CC pin, not a USB data port or PD sink. The circuit does not measure source current advertisement, so use the specified supply, not an arbitrary host port. Verify at least **4.5 V at U2 pin 8** during Wi-Fi transmit bursts (the op-amp's minimum supply); allow margin above this.
- **J2/J3, audio:** Left/right line out. The PCB footprints are two-pin screw terminals for **off-board RCA jacks**. Terminal 1 goes to RCA center; terminal 2 goes to shell. Use short shielded leads and an amplifier input of at least 10 kΩ. Do not connect a speaker or headphones directly. Expected full scale is approximately **1.12 Vrms unloaded** (2 Vrms differential × 5.62 kΩ / 10 kΩ).
- **J4, programming:** Pin 1 GND, pin 2 ESP32 TX, pin 3 ESP32 RX. Use a **3.3 V logic** UART adapter, cross RX/TX, and power the board from USB-C. Hold BOOT, tap RESET, then release BOOT to enter the serial loader.
- **Firmware pinout:** ESP32 GPIO26 = BCLK, GPIO27 = LRCK, GPIO25 = DOUT. The DAC is strapped as an I²S target, 32-bit stereo slots, differential line-out. The ESP32 must provide 64 × Fs BCLK. Leave clocks stopped at startup until the DAC rails and mode pins have settled for at least 2 ms.

## Stereo mute assembly

| Build | Fit | Leave unpopulated |
| --- | --- | --- |
| Default (direct audio) | R33, R34 (0 Ω bypass links) | K1, D1, Q1, R35, R36 |
| **Relay Mute** (KiCad assembly variant) | K1, D1, Q1, R35, R36 | R33, R34 |

Never populate K1 and the bypass links together: the de-energized relay would short the pre-outputs. K1 uses `5V_SW`, not the filtered `5V_OPA` rail. With K1 fitted, `AUDIO_EN` (ESP32 GPIO23) low or floating grounds both RCA outputs; high connects the two audio channels. Start the DAC with digital silence while muted. The pre-output coupling capacitors settle through 47 kΩ while the relay is muted; start with about 3 s of mute after starting the clocks, then tune the delay from measured transients. For controlled shutdown, drive GPIO23 low and verify that the relay has released before stopping the clocks or removing power. A sudden unplug can still produce a pop if the analog rail falls before the relay releases; test this on the bench.

## PCB and housing handoff

- **Board:** 78 × 56 mm, nominal 1.6 mm thick. Four **Ø3.2 mm non-plated** M3 mounting holes, on a **67 × 46 mm** pattern. In top view, relative to the top-left PCB corner (X right, Y down), the centers are (6, 5), (73, 5), (73, 51), and (6, 51). Use printed bosses with faces no larger than Ø7 mm and allow underside clearance for the through-hole connector leads and solder. The [housing datum drawing](mechanical/AirPlay32-housing-datums.svg) shows access directions; the [bare-board STEP](mechanical/AirPlay32-bare-board.step) includes the outline and holes, **not** the components or antenna. Both use the top-left outline corner as datum; CAD Y increases toward the top of the board.
- **Access:** J1 USB-C faces the bottom edge (center X = 28 mm). J2/J3 wire entries face the right edge; route their short shielded leads to external panel RCA jacks. Leave clearance for plugs, ferrules and access to the terminal screws, and make the upward-facing UART, RESET and BOOT reachable with the lid open. Check cutouts against the actual plugs and components before printing.
- **Wi-Fi:** U1's antenna projects **6.04 mm** past the left edge, between Y = 17 and 35 mm. The footprint enforces a four-copper-layer keepout. Keep metal, wiring, foil and metallic-filled print materials away from this end; budget about **15 mm** of clearance from metal around the antenna. Use nylon hardware or plastic retention at the two left standoffs. Compare RSSI with the housing on and off on the assembled board.
- **Routing:** F.Cu carries the DAC differential pairs, local analog feedback and buck switch loop. In1.Cu is a continuous ground reference, In2.Cu carries the main power routes, and both outer layers have stitched ground. U4 senses 3V3_D at C4, away from the DAC inputs. DAC reference and decoupling returns go to the common ground plane. The optional relay and flyback components are in the output area. Select C3/C4/C6/C8 and DAC bypass capacitors for adequate **effective** capacitance at operating bias.
- **Before ordering:** confirm the four-layer stackup and fab capability for the library footprints, including the 0.20 mm plated drill at U1 and 0.15 mm nominal copper gap between adjacent U3 lands. Specify **filled and copper-capped vias in the exposed pads of U3, U4 and U5**, as marked in the PCB. The U1 footprint has intentional off-board silk; check the board-edge clipping in the Gerber viewer. Review USB input protection before release; no ESD or overvoltage protection was added in this layout. No fabrication outputs have been released.
- U5 was imported with `easyeda2kicad` (LCSC C42414591). Its symbol was checked against TI's pin table; pad geometry and exposed-pad stencil apertures were corrected to match TI RGE0024R. U3's imported symbol (C16430) was checked against TI's pin table and uses KiCad's **DGN0008D** footprint. U2 uses the standard OPA1656 SOIC-8 footprint. Drawings are in `datasheets/`.
- **Probe pads:** TP1–TP5 are VBUS, 5V_SW, 5V_OPA, 3V3_D and 3V3_A; TP7–TP9 are DAC-side BCLK, LRCK and DIN. TP6, TP10 and TP11 are nearby power, I²S and analog grounds.

## Verification (KiCad 10)

Use KiCad 10 with its standard symbol and footprint libraries. For a fresh installation, choose the built-in libraries in KiCad's first-run setup before running ERC. On Ubuntu, if those libraries are missing, install `kicad-symbols`, `kicad-footprints`, and `kicad-templates` from the same package source as KiCad.

```sh
/usr/bin/python3 tests/check_schematic.py
/usr/bin/python3 tests/check_layout.py
```

Both checks require KiCad's `pcbnew` bindings. The schematic check uses the standard footprints in `/usr/share/kicad/footprints` (override with `KICAD_FOOTPRINT_DIR`). In a headless Linux session, use `xvfb-run -a` before each command if KiCad does not run without a display.

Verified with KiCad 10.0.9: **0 ERC violations; all 82 footprint assignments and both BOMs passed. PCB DRC: 0 errors, 0 unconnected items, and 0 schematic parity issues.** The two remaining DRC warnings are from the standard U1 antenna outline crossing the PCB edge on silkscreen. No hardware testing was performed.

### First power-up after fabrication

1. With the amplifier unplugged, check for rail shorts. Apply current-limited 5 V using an appropriate USB-C source or bench breakout (do not drive a second source in parallel).
2. Scope inrush and rail droop during startup, active Wi-Fi, and relay switching with the intended adapter and cable. Compare TP1, TP2 and TP3 to locate any voltage drop. Allow margin above **4.5 V minimum at U2**; the supply circuit is unchanged pending this measurement. Verify both 3.3 V rails, reset, and UART loading.
3. Run I²S test firmware. Verify clocks and channel mapping, then measure DC, full-scale level, clipping, and noise at both outputs into 10 kΩ. Test plug-in, unplug, and rapid reconnect with both assembly options before connecting the amplifier. Compare the measured level with the amplifier's rated input sensitivity before changing gain.
