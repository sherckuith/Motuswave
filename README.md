# MotusWave Desktop

MotusWave Desktop is a professional desktop application for scientific seismic signal post-processing. Fases 1-2 provide the base application, MiniSEED import, waveform visualization, editable metadata, `.motus` project persistence, non-destructive preprocessing, and DAS03/DAS04 synchronization.

The application is designed for later HVSR/Nakamura, RAASW, Vs30, reporting, mapping, interpolation, and packaging work. RAASW is treated as a radial active/sequential method with a fixed DAS04 source/reference and mobile triaxial DAS03 receiver; it is not labeled as classical multichannel MASW.

## Install

```bash
cd "/Users/Rattio/Documents/New project/motuswave"
python3.11 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e ".[dev]"
```

## Run

```bash
python -m motuswave
```

## Test

```bash
pytest
```

## Real Data Smoke Checks

Use `File > Import MiniSEED / Import Files` to import grouped `.mseed` files and RAW Raspberry Shake MiniSEED files without extension. The import dialog includes `All files (*)`; format detection is delegated to ObsPy rather than filename suffixes.

Reference paths used during development:

- `/Users/Rattio/Documents/New project/HVSR/DAS03/mseed DAS03/R2442_005452_123.mseed`
- `/Users/Rattio/Documents/New project/HVSR/DAS04/mseed DAS04/REAEC_212023_121.mseed`
- `/Users/Rattio/Documents/New project/HVSR/DAS03/RAW mseed Shake 3D/AM.R2442.00.EHE.D.2026.121`
- `/Users/Rattio/Documents/New project/HVSR/DAS04/RAW mseed Shake 4D/AM.REAEC.00.ENZ.D.2026.121`

## Project Format

`.motus` files are standard ZIP archives:

```text
project.motus
├── manifest.json
├── project.json
├── data/
└── exports/
```

Fases 1-2 persist imported file paths, edited metadata, detected stations/channels, selected windows, preprocessing history, synchronization results, and visual settings. Fields for HVSR, RAASW, Vs profiles, reports, and exports are reserved.

## Current Status

Implemented in Fases 1-2:

- PySide6 main window with station tree, waveform viewer, metadata, preprocessing, synchronization, and log panels.
- MiniSEED import through ObsPy, including extensionless RAW files.
- Station profiles for DAS03 and DAS04 with editable units/orientation.
- Non-destructive preprocessing and processing history.
- Cross-correlation synchronization.
- `.motus` save/load.
- Unit tests for import, project IO, filters, synchronization, Vs30, and future stubs.

Future phases:

- Fase 3: full HVSR/Nakamura with Konno-Ohmachi and SESAME criteria.
- Fase 4: RAASW shot detection, arrival picking, velocity QC, and polar maps.
- Fase 5: interpreted Vs/Vs30 profiles beyond the base Vs30 formula.
- Fase 6-8: reports, maps/interpolation, and PyInstaller packaging.
