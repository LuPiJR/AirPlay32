# AirPlay32 — Prototype A

Wired hardware schematic for an ESP32 stereo **line-level** receiver powered by USB-C. The PCB is configured for four copper layers but has no outline, placement, or routing. There is no receiver firmware or hardware test result in this repository.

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

## PCB/layout handoff

- Use **F.Cu** for primary placement and short signal routes, **In1.Cu** as a continuous GND reference, **In2.Cu** for local power distribution, and **B.Cu** for secondary routing and stitched ground. Keep the antenna keep-out clear on all four layers. Confirm the physical stackup with the fabricator before routing.
- The TPS62162 provides 3V3_D for the ESP32 and DAC I/O. Route its switch loop tightly, sense at C4, and keep it away from the analog output stage. Observe the ESP32 module antenna keep-out and fit C9/C10 near its supply pin.
- The TPS7A4901 provides 3V3_A for the DAC and output-stage bias. Place the regulator and DAC bypass parts close to their pins. Select C3/C4/C6/C8 and DAC bypass capacitors for adequate **effective** capacitance at the actual DC bias (not just the marked values).
- Tie the DAC corner pads A1–A4, VSSA pins, and exposed pad 25 to the ground plane. Give C20 a short direct return to DAC ground. Follow TI's exposed-pad via and stencil recommendations. Route each DAC differential pair together, place the 0.1% gain resistors close to U2, and keep the analog path away from the buck, I²S clocks, and antenna. Put K1 near J2/J3 and keep the coil and flyback current loop out of the DAC/output return path.
- U5 was imported with `easyeda2kicad` (LCSC C42414591). Its symbol was checked against TI's pin table; its pad geometry and exposed-pad stencil apertures were corrected to match TI RGE0024R. U3's imported symbol (C16430) was checked against TI's pin table; it uses the standard KiCad **DGN0008D** footprint. U2 uses the standard OPA1656 SOIC-8 symbol and footprint. Manufacturer drawings are in `datasheets/`.
- **Probe pads:** TP1–TP5 are VBUS, 5V_SW, 5V_OPA, 3V3_D and 3V3_A; TP7–TP9 are DAC-side BCLK, LRCK and DIN. TP6, TP10 and TP11 are nearby power, I²S and analog grounds. Put TP3 and TP11 by U2 for a short scope ground; place I²S pads on the route or with minimal stubs.
- Confirm chassis, amplifier connector, and mounting dimensions, and review USB input protection before placement. Once the board is routed, run PCB DRC and review the fabrication outputs separately.

## Verification (KiCad 10)

Use KiCad 10 with its standard symbol and footprint libraries. For a fresh installation, choose the built-in libraries in KiCad's first-run setup before running ERC. On Ubuntu, if those libraries are missing, install `kicad-symbols`, `kicad-footprints`, and `kicad-templates` from the same package source as KiCad.

```sh
kicad-cli sch erc --exit-code-violations -o /tmp/AirPlay32-erc.rpt AirPlay32.kicad_sch
/usr/bin/python3 tests/check_schematic.py
```

The Python check requires KiCad's `pcbnew` bindings and looks for standard footprints in `/usr/share/kicad/footprints` (override with `KICAD_FOOTPRINT_DIR`). It re-runs ERC and checks pin/pad assignments, critical nets, both assembly BOMs, and the PCB layer count.

Verified with KiCad 10.0.9: **0 ERC errors and 0 warnings; all 82 footprint assignments passed**. PCB DRC still reports the missing `Edge.Cuts` outline because layout has not started. No hardware testing was performed.

### First power-up after fabrication

1. With the amplifier unplugged, check for rail shorts. Apply current-limited 5 V using an appropriate USB-C source or bench breakout (do not drive a second source in parallel).
2. Scope inrush and rail droop during startup, active Wi-Fi, and relay switching with the intended adapter and cable. Compare TP1, TP2 and TP3 to locate any voltage drop. Allow margin above **4.5 V minimum at U2**; the supply circuit is unchanged pending this measurement. Verify both 3.3 V rails, reset, and UART loading.
3. Run I²S test firmware. Verify clocks and channel mapping, then measure DC, full-scale level, clipping, and noise at both outputs into 10 kΩ. Test plug-in, unplug, and rapid reconnect with both assembly options before connecting the amplifier. Compare the measured level with the amplifier's rated input sensitivity before changing gain.
