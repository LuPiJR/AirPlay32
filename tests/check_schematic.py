#!/usr/bin/env python3
"""Run ERC and check footprint assignments, key nets, and mute assembly BOMs.

Use a Python interpreter with KiCad's pcbnew module (e.g. /usr/bin/python3 on
Ubuntu). Set KICAD_FOOTPRINT_DIR if the standard library is installed elsewhere.
"""

import csv
import os
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import pcbnew

PROJECT = Path(__file__).resolve().parents[1]
STD_FOOTPRINTS = Path(os.environ.get("KICAD_FOOTPRINT_DIR", "/usr/share/kicad/footprints"))
BYPASS = {"R33", "R34"}
MUTE = {"K1", "Q1", "D1", "R35", "R36"}
PROBES = dict(enumerate(("VBUS", "5V_SW", "5V_OPA", "3V3_D", "3V3_A", "GND",
                         "I2S_BCLK", "I2S_LRCK", "I2S_DIN", "GND", "GND"), 1))


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def main():
    with tempfile.TemporaryDirectory() as work:
        schematic = PROJECT / "AirPlay32.kicad_sch"
        report = Path(work) / "erc.rpt"
        rc = subprocess.run(["kicad-cli", "sch", "erc", "--exit-code-violations",
                             "-o", report, schematic]).returncode
        require(rc == 0, report.read_text() if report.exists() else f"ERC failed ({rc})")
        netlist = Path(work) / "netlist.xml"
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
                        "-o", netlist, schematic], check=True)
        design = ET.parse(netlist)

        for variant, populated in ((None, BYPASS), ("Relay Mute", MUTE)):
            bom = Path(work) / "bom.csv"
            variant_args = ["--variant", variant] if variant else []
            subprocess.run(["kicad-cli", "sch", "export", "bom", "--exclude-dnp",
                            "--fields", "Reference", "--labels", "Refs", *variant_args,
                            "-o", bom, schematic], check=True)
            with bom.open(newline="") as handle:
                refs = {row["Refs"] for row in csv.DictReader(handle)}
            require(refs & (BYPASS | MUTE) == populated,
                    f"{variant or 'Default'}: incorrect mute/bypass BOM population")
            require(not refs.intersection(f"TP{n}" for n in PROBES),
                    f"{variant or 'Default'}: bare test pads should not appear in assembly BOM")

    pinsets = {(lp.get("lib"), lp.get("part")): {p.get("num") for p in lp.findall("pins/pin")}
               for lp in design.findall("libparts/libpart")}
    components = {}
    footprints = {}
    for comp in design.findall("components/comp"):
        ref = comp.get("ref")
        require(ref not in components, f"Duplicate reference: {ref}")
        components[ref] = comp
        source = comp.find("libsource")
        pins = pinsets[(source.get("lib"), source.get("part"))]
        assigned = comp.findtext("footprint", "")
        require(":" in assigned, f"{ref}: no footprint assigned")
        if assigned not in footprints:
            library, name = assigned.split(":", 1)
            base = PROJECT / "libs" if library == "AirPlay_Parts" else STD_FOOTPRINTS
            folder = base / f"{library}.pretty"
            fp = pcbnew.FootprintLoad(str(folder), name)
            require(fp is not None, f"{ref}: footprint could not be loaded: {assigned}")
            footprints[assigned] = {p.GetNumber() for p in fp.Pads() if p.GetNumber()}
        pads = footprints[assigned]
        require(pads == pins, f"{ref}: schematic-only pins {pins-pads}, footprint-only pads {pads-pins}")

    nets = defaultdict(set)
    for net in design.findall("nets/net"):
        nets[net.get("name").lstrip("/")].update(
            f"{node.get('ref')}.{node.get('pin')}" for node in net.findall("node"))

    def has(net, *members):
        missing = set(members) - nets[net]
        require(not missing, f"{net}: missing {', '.join(sorted(missing))}")

    def only(net, *members):
        has(net, *members)
        extra = nets[net] - set(members)
        require(not extra, f"{net}: unexpected {', '.join(sorted(extra))}")

    def unconnected(*pins):
        for name, members in nets.items():
            if not name.startswith("unconnected-"):
                require(not members.intersection(pins), f"{name}: unexpectedly connected {members.intersection(pins)}")

    only("CC1", "J1.A5", "R1.1")
    only("CC2", "J1.B5", "R2.1")
    has("VBUS", "J1.A4", "J1.A9", "J1.B4", "J1.B9", "U6.1", "U6.3", "C1.1", "C2.1")
    only("SLEW", "U6.4", "C1.2")
    has("5V_SW", "U6.6", "U4.2", "U4.3", "U3.8", "U3.5", "R23.1")
    only("BUCK_SW", "U4.7", "L1.1")
    has("3V3_D", "L1.2", "U4.6", "U1.2", "U5.6", "R7.1", "R8.1")
    has("3V3_A", "U3.1", "U5.23", "R3.1", "R24.1", "C8.1")
    only("AV_FB", "U3.2", "R3.2", "R4.1", "C5.2")
    has("GND", "J1.A1", "J1.A12", "J1.B1", "J1.B12", "J1.SH", "R1.2", "R2.2",
        "U1.1", "U1.15", "U1.38", "U1.39", "U3.4", "U3.9", "U4.1", "U4.4", "U4.5",
        "U4.9", "U5.25", *(f"U5.A{i}" for i in range(1, 5)),
        *(f"U5.{i}" for i in (4, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18)), "J2.2", "J3.2")
    only("DREG", "U5.1", "C18.1", "C19.1")
    only("VREF", "U5.24", "C20.1")
    unconnected("J1.A6", "J1.A7", "J1.A8", "J1.B6", "J1.B7", "J1.B8", "U3.7", "U5.11", "U6.5")
    only("ESP_EN", "U1.3", "SW1.1", "R7.2", "C11.1")
    only("ESP_BOOT", "U1.25", "SW2.1", "R8.2")
    only("ESP_TX", "U1.35", "J4.2")
    only("ESP_RX", "U1.34", "J4.3")
    for sig, pin, resistor, dac in (("BCLK", 11, 26, 2), ("LRCK", 12, 27, 3), ("DOUT", 10, 28, 5)):
        only(f"SRC_{sig}", f"U1.{pin}", f"R{resistor}.1")
        name = {"BCLK": "BCLK", "LRCK": "LRCK", "DOUT": "DIN"}[sig]
        probe = {"BCLK": 7, "LRCK": 8, "DIN": 9}[name]
        only(f"I2S_{name}", f"R{resistor}.2", f"U5.{dac}", f"TP{probe}.1")

    only("DAC_LP", "U5.20", "R13.1")
    only("DAC_LM", "U5.19", "R14.1")
    only("DAC_RP", "U5.21", "R18.1")
    only("DAC_RM", "U5.22", "R19.1")
    has("5V_OPA", "R23.2", "U2.8", "C21.1", "C22.1")
    only("VBIAS", "R24.2", "R25.1", "C23.1", "R15.1", "R20.1")
    only("L_PLUS", "U2.3", "R13.2", "R15.2", "R16.1")
    only("L_MINUS", "U2.2", "R14.2", "R17.1", "R31.1")
    only("R_PLUS", "U2.5", "R18.2", "R20.2", "R21.1")
    only("R_MINUS", "U2.6", "R19.2", "R22.1", "R32.1")
    only("L_AMP", "U2.1", "R31.2", "R9.1")
    only("R_AMP", "U2.7", "R32.2", "R11.1")
    only("L_AC", "R9.2", "C12.1")
    only("R_AC", "R11.2", "C13.1")
    only("PRE_L", "C12.2", "R10.1", "R33.1", "K1.14")
    only("PRE_R", "C13.2", "R12.1", "R34.1", "K1.24")
    only("RCA_L", "J2.1", "R33.2", "K1.11")
    only("RCA_R", "J3.1", "R34.2", "K1.21")
    only("AUDIO_EN", "U1.37", "R35.1")
    only("COIL_LO", "K1.A2", "D1.2", "Q1.3")
    only("Net-(Q1-G)", "R35.2", "Q1.1", "R36.1")
    has("5V_SW", "K1.A1", "D1.1")
    has("GND", "K1.12", "K1.22", "Q1.2", "R36.2")
    for number, net in PROBES.items():
        has(net, f"TP{number}.1")

    board = pcbnew.LoadBoard(str(PROJECT / "AirPlay32.kicad_pcb"))
    require(board.GetCopperLayerCount() == 4, "PCB: expected four copper layers")
    print(f"Validated {len(components)} footprint assignments ({len(footprints)} distinct), "
          "critical nets, both assembly BOMs, and four copper layers.")


if __name__ == "__main__":
    main()
