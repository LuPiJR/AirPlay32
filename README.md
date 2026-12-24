# AirPlay32 — Prototype A

Wired hardware schematic for an ESP32 stereo **line-level** receiver powered by USB-C. The PCB file is still an empty layout; there is no receiver firmware or hardware test result in this repository.

## Connections

- **J1, power:** Use a regulated 5 V USB-C wall adapter rated **1.5 A or more**, with a short, low-resistance cable. J1 is a fixed-5 V sink with a separate 5.1 kΩ pull-down on each CC pin, not a USB data port or PD sink. The circuit does not measure source current advertisement, so use the specified supply, not an arbitrary host port. Verify at least **4.5 V at U2 pin 8** during Wi-Fi transmit bursts (the op-amp's minimum supply); allow margin above this.
- **J2/J3, audio:** Left/right line out. The PCB footprints are two-pin screw terminals for **off-board RCA jacks**. Terminal 1 goes to RCA center; terminal 2 goes to shell. Use short shielded leads and an amplifier input of at least 10 kΩ. Do not connect a speaker or headphones directly. Expected full scale is approximately **1.12 Vrms unloaded** (2 Vrms differential × 5.62 kΩ / 10 kΩ).
- **J4, programming:** Pin 1 GND, pin 2 ESP32 TX, pin 3 ESP32 RX. Use a **3.3 V logic** UART adapter, cross RX/TX, and power the board from USB-C. Hold BOOT, tap RESET, then release BOOT to enter the serial loader.
- **Firmware pinout:** ESP32 GPIO26 = BCLK, GPIO27 = LRCK, GPIO25 = DOUT. The DAC is strapped as an I²S target, 32-bit stereo slots, differential line-out. The ESP32 must provide 64 × Fs BCLK. Leave clocks stopped at startup until the DAC rails and mode pins have settled for at least 2 ms.

## PCB/layout handoff

- The TPS62162 provides 3V3_D for the ESP32 and DAC I/O. Route its switch loop tightly, sense at C4, and keep it away from the analog output stage. Observe the ESP32 module antenna keep-out and fit C9/C10 near its supply pin.
- The TPS7A4901 provides 3V3_A for the DAC and output-stage bias. Place the regulator and DAC bypass parts close to their pins. Select C3/C4/C6/C8 and DAC bypass capacitors for adequate **effective** capacitance at the actual DC bias (not just the marked values).
- Use a continuous ground plane. Tie the DAC corner pads A1–A4, VSSA pins, and exposed pad 25 to ground. Give C20 a short direct return to DAC ground. Follow TI's exposed-pad via and stencil recommendations. Place the 0.1% gain resistors close to U2 and avoid routing the line outputs near the buck or antenna.
- U5 was imported with `easyeda2kicad` (LCSC C42414591). Its symbol was checked against TI's pin table; its pad geometry and exposed-pad stencil apertures were corrected to match TI RGE0024R. U3's imported symbol (C16430) was checked against TI's pin table; it uses the standard KiCad **DGN0008D** footprint. U2 uses the standard OPA1656 SOIC-8 symbol and footprint. Manufacturer drawings are in `datasheets/`.
- Confirm chassis and amplifier connector fit, add usable rail probe points, and review USB input protection for the intended enclosure before fabrication. Once placed and routed, run PCB DRC and review the fabrication outputs separately.

## Verification

```sh
kicad-cli sch erc --exit-code-violations AirPlay32.kicad_sch
/usr/bin/python3 tests/check_schematic.py
```

The second command requires KiCad's `pcbnew` Python bindings, configured standard KiCad libraries, and their footprints under `/usr/share/kicad/footprints` (override with `KICAD_FOOTPRINT_DIR`). It re-runs ERC, loads every assigned footprint, compares every symbol pin set with its footprint pad set, and checks key power, boot, I²S, and stereo nets. Verified with KiCad 9.0.8: **0 ERC errors and 0 warnings; 64 footprint assignments passed**. This is a schematic check, not a PCB DRC or an electrical test.

### First power-up after fabrication

1. With the amplifier unplugged, check for rail shorts. Apply current-limited 5 V using an appropriate USB-C source or bench breakout (do not drive a second source in parallel).
2. Measure 5V_SW, 3V3_D, 3V3_A and 5V_OPA; scope inrush and rail droop during startup and active Wi-Fi. Verify reset and UART loading.
3. Run I²S test firmware. Verify clocks and channel mapping, then measure DC, output level, clipping, noise and turn-on/off transients at both RCA outputs into 10 kΩ before connecting the amplifier.
