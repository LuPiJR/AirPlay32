# Living Engineering Document

Start a circuit walkthrough with **one continuous, zoomable schematic canvas**. Redraw it in signal-flow order so a reader can trace a path from source to destination and see what changes along the way. KiCad is the authority for connectivity, not for where to place symbols on the canvas.

Copy the [project brief](living-engineering-document-brief.md) for the next circuit and open the [AirPlay32 example](airplay32-walkthrough-brief.md#run-the-canvas). Match its layout and controls; use the new circuit’s own topology and annotations.

**First feedback build:** one signal path, its power supply above it, plots on both, and a short component table below. Start with one HTML file with inline SVG, CSS and JavaScript. Keep the canvas usable when opened directly; add a small local launcher when the original schematic or datasheet links need serving.

## Build the first walkthrough

### 1. Establish the design baseline

Record the design revision, assembly variant, and operating state. Export the KiCad netlist and use it to identify pins and nets; check the variant BOM for fitted parts and the PCB for physical locations. Gather datasheets and any available firmware, simulation or captures. Datasheets describe rated device behavior under stated conditions, not measured board performance.

**Done when:** Each artifact is marked reviewed or unavailable, and conflicts that affect the chosen path are resolved or visibly marked unknown. Distinguish what the design shows, what is inferred, and what has been tested on hardware.

### 2. Pick a path and redraw it on one canvas

Choose one reader question and trace a named source to a named destination. Trace the relevant supply from input through switching, regulation, filtering or bias to the loads. Include the branches, returns, feedback and controls that explain the chosen behavior; mark meaningful omissions and off-board interfaces.

- **Lay out for flow.** Place power and bias across the top and the signal path beneath, usually reading left to right. Draw continuous signal wires where practical, even across KiCad label or sheet breaks. Use matching, highlightable rail labels at the supply and loads to avoid long crossings. Use junction dots and distinguish crossings from joins.
- **Preserve topology.** Move symbols and reroute drawn wires freely; keep each electrical connection, reference, pin number, net name, value, polarity and fitted variant tied to the source. Link the original schematic as a reference.
- **Keep one view.** Provide **Fit all**, pan, zoom and wire or net selection. Start at Fit all when legible; on narrow screens, start close enough to read the power input. Offer focus shortcuts for power or signal when dense. These move the camera on the same canvas.

**Done when:** Fit all shows the supply and entire signal path. Selecting a rail highlights it at the supply and at the loads shown. Every drawn connection, branch and variant-dependent part resolves against the design baseline.

### 3. Put behavior on the canvas

Attach small plots **beside the actual wires or pins they explain**. Match the names and colors on the drawing; use dashed leaders for annotations and solid lines for electrical connections.

- **Signal plots:** Pair before and after at the stages that transform the signal. Use timing or state plots for digital paths.
- **Power plots:** Show what a flat DC label hides: startup or soft-start, a switching node versus its filtered rail, bias settling, or droop during a load change. Choose examples that apply to the circuit. With no capture or model, start with illustrative shapes and label timing and amplitude as not to scale.

Reveal additional detail about the same selected point without replacing the schematic:

| View | What it reveals |
| --- | --- |
| Conceptual | Shape, direction and cause/effect; emphasize what changes between stages. |
| Engineering | Units, scales, reference nodes and operating conditions; add relevant values, timing, limits, tolerances or equations where supported. |
| Troubleshooting | Where and how to measure, what normal looks like, and how an abnormal observation narrows the next check. |

Align time windows when comparing related traces. Use shared vertical scales when judging level or gain; label independently scaled and normalized plots explicitly. Label accessible controls and distinguish signals by text or line style as well as color.

**Done when:** A reader can see what changed at each annotated stage without leaving the diagram, and each plotted trace carries a [provenance label](#trace-provenance).

### 4. Explain the key components below the canvas

Use a short table: **Component (reference, part, and datasheet) | Configuration on this board | Why this configuration is used**. Pick the parts that transform the signal or determine the behavior being explained. Describe concrete settings, topology or values and connect them to their purpose here. Leave routine parts to their schematic labels unless they explain a design choice. Qualify an inferred rationale as an inference.

**Done when:** Every row answers both “how is it wired or configured here?” and “what does that achieve in this circuit?” and points to its supporting source.

### 5. Close the loop from diagram to bench

After the first canvas is readable, link the selected stage, component or net to the PCB and back if a layout is available. Highlight the actual footprint, pad or route; distinguish copper and fitted parts from annotations. Account for board side and assembly variant. If a node has no practical test access, mark it and offer an alternative only if it answers the same question.

Write at least one diagnostic sequence for the chosen path: **symptom → safe first check → expected result → next check for each outcome**. Specify the board state, instrument and probe connection, including the reference potential. For floating, differential or hazardous nodes, specify a verified safe measurement method or omit the live procedure. For example, an earth-referenced scope ground clip is not a suitable reference for a floating switching node.

**Done when:** A reader can locate at least one real measurement point and its reference on the board, reproduce the measurement setup, and choose a next check from the observed result. If no safe access exists, mark the bench workflow blocked rather than inventing a point.

### 6. Verify, show, then extend

Try **fit canvas → trace a signal → follow a rail to its load → compare two plots → explain one component’s configuration**. Check pan, zoom and selection with a keyboard and on a narrow screen. Resolve every displayed anchor and check numeric claims against their sources and conditions. If bench coverage is included, locate a probe and walk through a diagnostic check.

Share the runnable preview and ask where the reader lost the path or which transformation was unclear. Add simulation, controls, fault scenarios or broader coverage when they answer a question from that review.

**Done when:** The first walkthrough works in the browser, the run instructions and evidence links work, and the brief records feedback and any blocked checks.

## Trace provenance

Label traces where the reader sees them. A single graph may show several sources; label each series.

| Label | Required evidence or context |
| --- | --- |
| **Illustrative** | What the shape or relationship represents; label normalization when used. It is not a prediction of board behavior. |
| **Calculated** | Equation or behavioral model, inputs and assumptions, and the conditions where the result applies. |
| **Simulated** | Simulator, model version, analysis settings and operating conditions; identify deviations from the actual circuit. |
| **Measured** | Capture source, board revision/variant, operating conditions, instrument/probe setup and reference. |

Use the same metadata to explain limits on numeric readouts. Keep datasheet ratings distinct from nominal calculated values and from observations on a particular board. Show missing evidence as missing. For overlays, use compatible nodes, references, units and operating conditions; disclose any time alignment, rescaling or other processing.

## Keep it current

Separate **design connectivity**, **canvas geometry**, **annotations/models**, and **PCB locations**. Extract design IDs and connectivity from KiCad when practical; key authored geometry and annotations to sheet paths, references, pins or nets. The KiCad sheet layout, the canvas layout, and physical board coordinates serve different purposes. Keep these distinctions even when the preview ships as a single file.

On a design or variant change, regenerate extracted data or recheck affected hand-authored mappings. Flag unresolved annotations, revalidate any affected models and diagnostic expectations, and keep captures attached to the revisions that produced them. Update the baseline in the brief after the checks, not just because the design files changed.
