# AirPlay32 · From I²S to left line out

**Prototype A · default assembly.** Follow a sample from the ESP32 to J2, then use the same path to investigate a silent output.

## Run the canvas

Open the [single-file HTML canvas](schematic-flow-prototype.html) in a browser to use the drawing and controls. To also serve the original KiCad schematic and datasheet links, run this from the repository root with Python 3 and `kicad-cli` on your `PATH`:

```sh
python3 docs/schematic-flow-prototype.py
```

Open <http://localhost:8765/>. Select a wire to highlight its path, then pan or zoom to inspect it. Use **Fit all** to return to the whole circuit. Compare the plots on either side of C12 to see what the coupling capacitor changes. Use **Zoom to power** to trace the USB-C supply, inspect the startup and switching plots, and select a rail to highlight it at its loads. The table below the canvas explains the key components and how they are configured.

The static diagram, PCB locator and bench notes below are supporting material.

## System overview

- **Audio:** Wi-Fi receiver firmware (intended, not supplied) → ESP32 **U1** → I²S → stereo DAC **U5** → dual op-amp **U2** → AC coupling → **J2 left** and **J3 right** → external amplifier. This walkthrough follows only the **left** branch.
- **Power:** USB-C **J1** → load switch **U6** → `/5V_SW`. Buck **U4** makes `/3V3_D` for U1 and U5 I/O; LDO **U3** makes `/3V3_A` for U5 analog power. **R23–C21/C22** filter `/5V_SW` to `/5V_OPA` for U2.
- **Control and service:** **J4** is the UART header; **SW1/SW2** are reset/boot. The optional mute relay **K1** is not fitted in this build. **R33/R34** bypass it, so there is no firmware-controlled mute in the default assembly.

## Follow the signal

Start with the three wires at **①**. At **②**, the audio is the difference between the two plotted DAC voltages. **③** turns that difference into one ground-referenced signal with a DC bias. **④** blocks the bias so the settled output can swing around ground.

![Annotated left-channel path: I²S timing, differential DAC voltage, biased op-amp voltage and ground-centered line output](airplay32-left-signal.svg)

### Engineering detail

The circuit is on the root schematic sheet (`/`). Numbers below are schematic pin or physical pad numbers, not ESP32 GPIO numbers unless marked GPIO. See the [PCB locator](#pcb-locator) for the corresponding probe and component locations.

| Stage | Verified schematic connections | What to expect in the example |
| --- | --- | --- |
| ① I²S reaches the DAC | **U1.11** (GPIO26) → R26 → `/I2S_BCLK` → **U5.2**, **TP7**. **U1.12** (GPIO27) → R27 → `/I2S_LRCK` → **U5.3**, **TP8**. **U1.10** (GPIO25) → R28 → `/I2S_DIN` → **U5.5**, **TP9**. Each series resistor is 33 Ω. | With standard I²S, 32-bit stereo slots and the example setting of 48 kHz, **LRCK = 48 kHz** and **BCLK = 64 × 48 kHz = 3.072 MHz** (calculated). A falling LRCK edge marks the left slot; its MSB is sampled on the second rising BCLK edge after that transition. The diagram shows an excerpt, not a whole frame. |
| ② DAC reconstructs both channels | **U5.20** `/DAC_LP` → R13; **U5.19** `/DAC_LM` → R14. **U5.21/22** are the separate right pair. | The left audio voltage is `/DAC_LP − /DAC_LM`, not either pin alone. Both legs are biased; their audio swings are opposite. TI specifies a **nominal 2 Vrms differential full-scale** output for this mode at 3.3 V analog supply. |
| ③ Op-amp subtracts and biases | R13/R14 (10 kΩ) take the DAC legs to `/L_PLUS` (**U2.3**) and `/L_MINUS` (**U2.2**). R15 ties `/L_PLUS` to `/VBIAS`; R16 and R17 shunt the inputs to ground; R31 feeds `/L_AMP` (**U2.1**) back to `/L_MINUS`. R15–R17 and R31 are 5.62 kΩ. | Ideal matched-network result: `V(L_AMP) = V(VBIAS) + 0.562 × [V(DAC_LP) − V(DAC_LM)]`. `/VBIAS` comes from R24/R25/C23; **2.2 V** is the unloaded divider value, not a test limit for the node in circuit. |
| ④ Coupling removes the DC bias | `/L_AMP` → **R9** (100 Ω) → `/L_AC` → **C12** (10 µF nominal) → `/PRE_L`. **R10** (47 kΩ) returns `/PRE_L` to ground. Fitted **R33** (0 Ω) connects `/PRE_L` to `/RCA_L` at **J2.1**; **J2.2** is ground. | After settling into a 10 kΩ load, the sine is centered near 0 V. **About 1.11 Vrms** for a full-scale 1 kHz sine, calculated using `2 Vrms × 0.562 × (47 kΩ ∥ 10 kΩ) / [100 Ω + (47 kΩ ∥ 10 kΩ)]`. Assumes a nominal DAC level, linear op-amp operation, and negligible C12 reactance versus the load at 1 kHz. Not a bench acceptance band. |

## PCB locator

Top view, USB-C at the bottom, antenna at the left. The colors and stage numbers identify locations, not routed copper. Use the actual KiCad board for trace routing.

![PCB locator marking TP7, TP8 and TP9 beside TP10 ground; the DAC, op-amp and left output are labeled](airplay32-left-pcb.svg)

| Bench access | Top-view location, mm from upper-left PCB corner (X right, Y down) |
| --- | --- |
| **TP9 DIN → TP8 LRCK → TP7 BCLK → TP10 GND**, left to right | Y = 22.20; X = 21.55, 24.35, 27.15, 29.95 respectively |
| **J2.1** left signal and **J2.2** ground | X = 72.45; Y = 43.50 (pin 1), 38.42 (pin 2) |

U5's differential outputs and `/L_AMP` have no dedicated probe pads. The bring-up check below works without probing IC pins. Use J2 or the wired RCA jack to observe the settled analog output; that measurement does not isolate the intervening analog stages by itself.

## Bench check · Left output is silent

**Prerequisites:** A populated default-assembly board, regulated 5 V USB-C power as described in the [board README](../README.md#connections), and test firmware capable of sending a 1 kHz left-only tone at 48 kHz (32-bit stereo slots, known amplitude, right samples zero). Neither the firmware nor a bench capture is included. Check the [first power-up procedure](../README.md#first-power-up-after-fabrication) first. Leave the external amplifier disconnected and attach a 10 kΩ load across J2.1–J2.2 with power off. Start I²S clocks only after the rails and DAC mode pins have settled for at least 2 ms.

1. **Check the DAC's input first.** Reference a 10× scope probe to **TP10**. Check **TP7** for ~3.072 MHz BCLK and **TP8** for ~48 kHz LRCK. With multiple channels and I²S decode, include **TP9** to verify left-slot samples vary and right-slot samples are zero. Data transitions alone do not prove that the correct tone is present.
2. **If the clocks or data are wrong**, check the ESP32's I²S configuration, pin assignment, and whether it is running; power off before checking continuity across R26–R28. If decoding is unavailable, record the slot/data check as unverified.
3. **If I²S is valid**, scope **J2.1** relative to **J2.2** with DC coupling after the output settles. Expect a 1 kHz sine centered near ground, scaled by the transmitted amplitude. If present, check the off-board RCA wiring, amplifier input or source selection. If absent or distorted, check `/3V3_D` at **TP4** and `/3V3_A` at **TP5** against **TP6** ground, and `/5V_OPA` at **TP3** against **TP6**; the OPA1656 needs at least 4.5 V between its supply pins. Power off, confirm R33 is fitted and K1 isn't, then check J2 wiring and the left coupling path. Valid I²S at the test pads does not prove that the DAC or analog stage is working.

For this board, reference the scope ground only to the named board **GND** points, not to either DAC output leg.

## Baseline and evidence

| Source | Status |
| --- | --- |
| [Schematic](../AirPlay32.kicad_sch), [project](../AirPlay32.kicad_pro), XML netlist exported with KiCad 10.0.9 | Reviewed at design commit `cd986c4`; single root sheet. |
| [PCB](../AirPlay32.kicad_pcb) and default BOM exported with KiCad 10.0.9 (`--exclude-dnp`) | Reviewed at `cd986c4`; the locator uses top-side pad positions from the PCB. R33/R34 populated; K1, D1, Q1, R35 and R36 not populated. |
| [TAD5242 datasheet](../datasheets/tad5242.pdf), §§6.3.1, 6.3.2.2, 7.2.3 and §5.5; [OPA1656 datasheet](../datasheets/opa1656.pdf), §§6.3 and 8.3; [board notes](../README.md) | Reviewed for DAC target I²S, startup, nominal output level and op-amp supply floor. U5's MD0–MD6 pins are tied to ground in the design. |
| Firmware, simulation, bench measurements | None available in the repository. All drawn waveforms are **illustrative**; numeric examples marked **calculated** are not measured. |

**Release status:** The prototype's wire selection, pan, zoom and Fit all were exercised in the browser, including keyboard navigation and a narrow viewport. The PCB locator is static; hardware procedure not yet exercised. Right-channel detail, Relay Mute behavior, measured overlays and PCB cross-highlighting are outside this first pass. Use the [playbook](living-engineering-document.md) to start the next circuit.
