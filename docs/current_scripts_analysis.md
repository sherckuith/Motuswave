# Análisis de Scripts Legacy DAS03/DAS04

Fecha: 2026-05-03

Fuentes analizadas:

- `/Users/Rattio/Documents/New project/HVSR/DAS03/main.py`
- `/Users/Rattio/Documents/New project/HVSR/DAS03/udp_receiver.py`
- `/Users/Rattio/Documents/New project/HVSR/DAS04/main.py`
- `/Users/Rattio/Documents/New project/HVSR/DAS04/udp_receiver.py`

## Arquitectura Actual

Los scripts legacy están diseñados para operación embebida en Raspberry Pi con pantalla HDMI. `main.py` implementa una interfaz Pygame en tiempo real y delega adquisición a `MotorUDP` en `udp_receiver.py`. La lógica de adquisición, conversión, buffers, detección STA/LTA, guardado MiniSEED, visualización, metronomo de golpes y cálculo HVSR preliminar está acoplada.

En MotusWave Desktop esta arquitectura se usa solo como referencia técnica. La nueva aplicación separa UI, modelos, importación, procesamiento, workers y persistencia.

## Diferencias DAS03 vs DAS04

| Tema | DAS03 | DAS04 |
|---|---|---|
| Canales esperados | `EHZ`, `EHN`, `EHE` | `EHZ`, `ENZ`, `ENN`, `ENE` |
| Pistas UI | 3 | 4 |
| HVSR legacy | `EHZ` vertical, `EHN/EHE` horizontales | `ENZ` vertical, `ENN/ENE` horizontales |
| Canal trigger P | `EHZ` | `EHZ` |
| Canal trigger S | `EHN` | `ENN` |
| Resolución UI | pantalla HDMI fullscreen | 640 x 480 |
| Filtro HVSR | bandpass 0.4-40 Hz antes de FFT | no aplica el mismo filtro en el script observado |

## UDP

- Puerto: `8899`
- Host: `0.0.0.0`
- Tamaño de datagrama: `65535`
- Formato de trama:

```text
{'CHANNEL', timestamp, value_1, value_2, ..., value_n}
```

El timestamp se recibe pero el código legacy no lo usa como eje principal de tiempo. Los valores son cuentas enteras convertidas a unidades físicas por divisor de canal.

## Conversión de Unidades

Factores observados:

- `EHZ`: `418580000.0`, interpretado como canal de velocidad de geófono en `m/s`.
- `EHN`, `EHE`, `ENZ`, `ENN`, `ENE`: `427218.0`, interpretados en el legacy como aceleración `m/s^2`.

Estas orientaciones y unidades se migran como valores sugeridos editables, no como supuestos definitivos.

## Frecuencia y Buffers

- Frecuencia nominal: `100 Hz`.
- Buffer circular visual: `deque(maxlen=6000)`, equivalente a 60 segundos.
- Buffer MiniSEED: listas por canal, vaciadas al guardar.
- Intervalo de guardado: cada 6000 muestras del canal `EHZ`.

## Grabación MiniSEED

DAS03 escribe trazas ObsPy a `BytesIO` antes de anexar al archivo y limpia `NaN/Inf`. DAS04 escribe de forma más directa al archivo. Ambos usan:

- network: `AM`
- location: `00`
- sampling_rate: `100.0`
- nombre: `{station}_{HHMMSS}_{julian_day}.mseed`

Los RAW por canal Raspberry Shake no tienen extensión `.mseed`, pero el encabezado binario observado corresponde a registros MiniSEED. MotusWave Desktop debe usar ObsPy para detectar formato y no filtrar por extensión.

## STA/LTA Legacy

El algoritmo usa promedios exponenciales recursivos:

- offset alpha: `0.001`
- STA alpha: `0.02`, aproximado 0.5 s a 100 Hz
- LTA alpha: `0.002`, aproximado 5 s a 100 Hz
- trigger P: `4.0`
- trigger S: `3.5`
- fin evento: `1.5`

La detección S se activa solo si antes hubo P y han pasado más de 0.5 s.

## HVSR Legacy

El cálculo actual es una vista preliminar en tiempo real:

- ventana de 2048 muestras
- remoción de media
- Hanning
- FFT
- `H = sqrt((N^2 + E^2) / 2)`
- `HVSR = H / V`
- interpolación a períodos `0.1-5.0 s`
- acumulación de ventanas y selección de pico

DAS03 agrega bandpass 0.4-40 Hz y suavizado moving average. Este flujo no es todavía un HVSR SESAME completo y se migrará solo como referencia para Fase 3.

## Lógica de Golpes

Los `main.py` incluyen una capa denominada legacy "MASW" con:

- 10 golpes
- intervalo operativo de 15 s
- cronómetro visual
- mensajes de completado

Para MotusWave Desktop esta terminología se corrige: el método con DAS04 fijo y DAS03 móvil se denomina RAASW, no MASW clásico multicanal.

## Visualización Actual

La visualización Pygame dibuja trazas apiladas, panel HVSR, cronómetros, IP, CPU, RAM y temperatura. Esta UI no se migra literalmente. La nueva UI usa PySide6 y PyQtGraph con downsampling visual, selección de ventanas y workers para evitar congelamientos.

## Limitaciones Técnicas Legacy

- UI, adquisición, procesamiento y almacenamiento fuertemente acoplados.
- Parámetros hardcoded.
- No hay modelos de datos serializables ni formato de proyecto.
- No hay pruebas unitarias.
- No hay edición formal de metadatos.
- HVSR no implementa SESAME 2004 completo.
- La lógica de golpe usa nomenclatura MASW aunque el arreglo descrito corresponde a RAASW.

## Migración a Fases 1-2

Se migran ahora:

- perfiles DAS03/DAS04
- lectura MiniSEED agrupada y RAW sin extensión
- metadatos editables
- visualización de trazas
- selección de ventanas
- filtros no destructivos
- sincronización manual/correlación
- persistencia `.motus`

## Fases Posteriores

Quedan como stubs documentados:

- Fase 3: HVSR/Nakamura completo, Konno-Ohmachi, SESAME 2004.
- Fase 4: RAASW completo, detección de golpes, primeras llegadas, velocidades aparentes, QC, mapa polar.
- Fase 5: Vs/Vs30 interpretativo avanzado.
- Fase 6: informes PDF técnicos.
- Fase 7: mapas/interpolación.
- Fase 8: empaquetado multiplataforma.
