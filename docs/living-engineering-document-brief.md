# Living Engineering Document — project brief

Copy this brief into the target project and update the [playbook link](living-engineering-document.md) for its new location. Replace placeholders with links, identifiers or explicit gaps. Add rows as coverage grows.

## Design baseline

- **Board / revision / design commit:** …
- **Assembly variant and operating state:** …
- **Audience and question this release answers:** …

| Artifact | Revision or link | Status / gap |
| --- | --- | --- |
| Schematic and connectivity export | … | … |
| PCB layout and variant BOM | … | … |
| Datasheets and design notes | … | … |
| Firmware, simulation or captures | … | … |

## First schematic canvas

- **Reader entry:** [canvas URL or run command]
- **Signal path:** [source] → [stages] → [destination]
- **Power path:** [input] → [supply stages and named rails] → [loads]
- **Operating conditions and exclusions:** [control, load, firmware, variant, or omitted stages]
- **First walkthrough:** [signal and rail to trace, where to zoom, and which plots to compare]
- **Supporting references:** [original schematic and optional block overview]

| Stage or rail | Schematic anchors (sheet / ref / pin / net) | PCB anchor / access | Plot purpose, provenance and source |
| --- | --- | --- | --- |
| … | … | … | … |

## Key components

| Ref / part / datasheet | Configuration on this board | Why it is used this way / evidence |
| --- | --- | --- |
| … | … | … |

## Bench check

- **Symptom:** …
- **Setup:** [board state, load, instrument, probe point and reference; access limitations]
- **Normal result:** [signal or range, conditions and evidence link]
- **If normal:** [next check]
- **If abnormal:** [next check and what it distinguishes]

## Release record

- **Connectivity checked against:** [design revision, variant and result]
- **Canvas walkthrough:** [fit, pan/zoom, signal selection, keyboard and narrow-screen result]
- **Reader feedback:** [where the path or a transformation was unclear]
- **Open gaps:** [unverified claims, missing measurements, blocked or deferred paths]
