# Metodología Científica Inicial

## HVSR / Nakamura

HVSR estima el período fundamental del suelo usando vibración ambiental triaxial. El flujo previsto para Fase 3 incluye registros de aproximadamente 30 minutos, remoción de offset, corrección de línea base, detrend, anti-trigger STA/LTA, ventanas Hanning, FFT, suavizado Konno-Ohmachi, cálculo de componentes horizontales y verticales, promedio geométrico/logarítmico, desviación estándar, frecuencia pico `f0`, período `T0 = 1/f0`, criterios tipo SESAME 2004 y selección manual final del pico.

Las relaciones previstas incluyen:

- `NS/V`
- `EO/V`
- `HC/V`
- `H = sqrt((N^2 + E^2) / 2)`
- `HVSR = H / V`

## SESAME 2004

Los criterios SESAME se implementarán como control de calidad para evaluar confiabilidad y claridad del pico. En Fases 1-2 solo se reservan modelos y contratos.

## Konno-Ohmachi

El suavizado Konno-Ohmachi se reserva para Fase 3 como suavizado logarítmico adecuado para espectros HVSR. La función existe como contrato para evitar acoplar el diseño futuro a la UI.

## RAASW

RAASW significa Radial Active Array Surface-Wave Method, en español Método Radial Activo de Ondas Superficiales. Es una metodología activa radial/secuencial basada en una estación fuente/referencia fija DAS04 y una estación receptora móvil triaxial DAS03.

Configuración típica:

- DAS04 fijo en el vértice del arreglo.
- DAS04 registra el impacto del martillo como referencia temporal.
- DAS03 triaxial se ubica sucesivamente en puntos receptores.
- 10 golpes por punto.
- intervalo operativo cercano a 15 s.
- distancia típica cercana a 30 m, registrada exactamente por punto.
- azimut, coordenadas opcionales, superficie y notas por punto.
- martillo de 10 lb elevado aproximadamente 1.5 m.

El procesamiento futuro calculará detección de golpes, primera llegada en receptor, tiempo de viaje, correlación cruzada, velocidad aparente por golpe, velocidad robusta por punto, desviación estándar, coeficiente de variación, golpes aceptados/rechazados, rotación radial/transversal y mapa polar.

## RAASW vs MASW

RAASW no debe denominarse MASW clásico cuando se usa un DAS04 fijo y un DAS03 móvil. MASW convencional multicanal emplea un arreglo simultáneo de múltiples canales. RAASW es radial/secuencial y produce velocidades aparentes radiales e interpretaciones geofísicas dependientes de adquisición, calibración y control de calidad.

RAASW ha sido calibrado históricamente contra MASW, Downhole y Crosshole, pero no sustituye automáticamente a un MASW convencional en todos los escenarios. Sus resultados deben interpretarse como velocidades aparentes radiales y modelos interpretativos salvo que exista calibración local suficiente o integración con métodos complementarios.

## Vs30

Vs30 se calcula desde un modelo de capas con:

```text
Vs30 = 30 / sum(h_i / Vs_i)
```

La suma debe cubrir exactamente los primeros 30 m. Las capas pueden provenir de RAASW, MASW, Downhole, Crosshole, correlaciones o interpretación manual. MotusWave debe conservar el origen de cada capa y diferenciar datos medidos, estimados e interpretativos.

## Limitaciones y Control de Calidad

Las principales fuentes de diferencia frente a métodos convencionales incluyen ruido ambiental, golpes mal ejecutados, señal débil, mala sincronización temporal, calibración insuficiente y errores de adquisición. Todo producto interpretativo debe conservar advertencias técnicas y trazabilidad de metadatos.
