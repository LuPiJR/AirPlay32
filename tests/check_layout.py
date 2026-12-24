#!/usr/bin/env python3
"""Check AirPlay32 layout, board/schematic parity, and mechanical datums.

Run with KiCad 10's Python bindings, e.g. /usr/bin/python3 tests/check_layout.py.
"""

import json
from pathlib import Path
import subprocess
import tempfile

import pcbnew as pcb

PROJECT = Path(__file__).resolve().parents[1]
BOARD = PROJECT / "AirPlay32.kicad_pcb"
DATUM = (40, 40)
COPPER = {pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.B_Cu}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def mm(vector):
    return tuple(round(pcb.ToMM(v), 4) for v in (vector.x, vector.y))


def main():
    board = pcb.LoadBoard(str(BOARD))
    require(board.GetCopperLayerCount() == 4, "Expected a four-layer board")
    require(mm(board.GetDesignSettings().GetAuxOrigin()) == DATUM, "Drill datum moved")
    edges = [item for item in board.GetDrawings() if item.GetLayer() == pcb.Edge_Cuts]
    require(len(edges) == 1 and edges[0].GetShape() == pcb.SHAPE_T_RECT
            and mm(edges[0].GetStart()) == DATUM and mm(edges[0].GetEnd()) == (118, 96),
            "Expected a 78 × 56 mm rectangular outline")

    for ref, pos in {"H1": (46, 45), "H2": (113, 45), "H3": (113, 91), "H4": (46, 91)}.items():
        fp = board.FindFootprintByReference(ref)
        require(fp is not None and mm(fp.GetPosition()) == pos, f"{ref} mounting center moved")
        pads = list(fp.Pads())
        require(len(pads) == 1 and pads[0].GetAttribute() == pcb.PAD_ATTRIB_NPTH
                and mm(pads[0].GetDrillSize()) == (3.2, 3.2), f"{ref}: expected a Ø3.2 mm NPTH")

    esp = board.FindFootprintByReference("U1")
    keepouts = [zone for zone in esp.Zones() if zone.GetIsRuleArea()]
    require(mm(esp.GetPosition()) == (49.7, 66) and esp.GetOrientationDegrees() == 90,
            "ESP32 antenna no longer at the specified edge")
    require(len(keepouts) == 1 and set(keepouts[0].GetLayerSet().Seq()) == COPPER,
            "Missing all-layer antenna keepout")
    tracks = [track for track in board.GetTracks() if not isinstance(track, pcb.PCB_VIA)]
    require(all(track.GetLayer() != pcb.In1_Cu for track in tracks), "In1.Cu must remain a GND plane")
    require({track.GetNetname() for track in tracks if track.GetLayer() == pcb.In2_Cu}
            == {"/3V3_D", "/5V_SW", "/VBUS"}, "In2.Cu should carry only the main power routes")
    plane, = [zone for zone in board.Zones() if zone.GetLayer() == pcb.In1_Cu]
    require(plane.GetNetname() == "/GND" and plane.GetFilledPolysList(pcb.In1_Cu).OutlineCount() == 1,
            "In1.Cu GND plane is not filled as one copper region")

    with tempfile.TemporaryDirectory() as work:
        report = Path(work) / "drc.json"
        subprocess.run(["kicad-cli", "pcb", "drc", "--refill-zones", "--schematic-parity",
                        "--format", "json", "-o", report, BOARD], check=True)
        drc = json.loads(report.read_text())
    require(not drc["unconnected_items"] and not drc["schematic_parity"],
            "PCB has unconnected items or disagrees with the schematic")
    # The unmodified standard ESP32 footprint draws silk across the left board edge.
    # Review clipping at plot/fab handoff; reject other warnings.
    expected = [violation for violation in drc["violations"]
                if violation["type"] == "silk_edge_clearance" and violation["severity"] == "warning"
                and any("Segment of U1 on F.Silkscreen" in item["description"]
                        for item in violation["items"])]
    unexpected = [violation for violation in drc["violations"] if violation not in expected]
    require(not unexpected and len(expected) <= 2, json.dumps(drc["violations"], indent=2))
    print(f"Validated outline, mounts, antenna keepout and ground plane. DRC: 0 errors, "
          f"0 unconnected items, {len(expected)} expected antenna silkscreen warnings.")


if __name__ == "__main__":
    main()
