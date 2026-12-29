## Goal

Design an ESP32-based AirPlay receiver, with one PCB per stereo amplifier. Prioritize stereo audio quality. Use the amplifier already selected for the first prototype.

## Component libraries

- Prefer standard KiCad libraries when they contain a suitable part. Keep global libraries unchanged.
- Import LCSC parts with `easyeda2kicad`. Store custom and imported symbols and footprints in project libraries under `libs/`; reference them in library tables with `${KIPRJMOD}` paths.
- Before using a custom or imported part, verify its symbol pin mapping, footprint dimensions, and pad numbering against the manufacturer datasheet. Save the datasheet in `datasheets/`.
- Get approval before overwriting an existing component.
- Once Git is initialized, commit imported libraries and their library tables together.

## Engineering documentation

- **Schematic canvas:** Use the [Living Engineering Document playbook](docs/living-engineering-document.md) when building or revising an interactive circuit walkthrough.