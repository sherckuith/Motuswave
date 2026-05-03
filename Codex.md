# Guía de Desarrollo para MotusWave Desktop (Claude / Codex)

Esta guía documenta el contexto científico, arquitectónico y el estado actual de **MotusWave Desktop**. Está diseñada para que asistentes de IA senior puedan continuar el desarrollo manteniendo el rigor científico y la excelencia técnica requerida.

## 1. Persona y Perfil del Desarrollador
El desarrollador de MotusWave actúa como un **Arquitecto Senior de Software Científico**, experto en:
- **Python y PySide6:** Para una UI robusta y profesional.
- **Procesamiento de Señales:** ObsPy, NumPy, SciPy (filtros, FFT, correlación).
- **Geofísica e Ingeniería Sísmica:** HVSR/Nakamura, MASW, Vs30, ondas superficiales.
- **Visualización Científica:** PyQtGraph (fondos blancos, alta fidelidad, exportación técnica).

## 2. Contexto Científico y Profesional
MotusWave Desktop no es una herramienta experimental; es la evolución de una metodología validada durante una década:
- **Origen:** Aplicada desde el terremoto de 2016 en Ecuador (Esmeraldas, Pedernales).
- **Validación:** Probada en ~100 sitios con ~300 registros, comparada contra MASW (24 canales), Downhole y Crosshole con un **95% de similitud** en condiciones óptimas.
- **Objetivo:** Automatizar el procesamiento técnico (antes en MATLAB V2.25) para generar informes profesionales en minutos.

## 3. Metodologías Soportadas
La arquitectura debe estar preparada para tres pilares:
- **A. HVSR / Nakamura:** Vibración ambiental (30 min) para período fundamental. Criterios SESAME 2004.
- **B. RAASW (Radial Active Array Surface-Wave Method):** Metodología activa radial propia. 
    - *Configuración:* DAS04 fijo (referencia/fuente) y DAS03 móvil (receptor triaxial).
    - *Operativa:* 10 golpes por punto, intervalo de 15s, martillo de 10lb.
    - *Cálculos:* Detección de golpes, tiempos de viaje, correlación cruzada, velocidad aparente robusta.
- **C. Vs30 / Perfil Interpretativo:** Integración de resultados para clasificación de suelos.

## 4. Estado Actual (Fase 2 Finalizada - Estabilización y UI)
Hemos completado la base operativa y el sistema de visualización científica:

### Cambios Recientes y Mejoras
- **Visualización Profesional:**
    - **Fondo Blanco:** Implementado en `WaveformView` para capturas de informes técnicos.
    - **Gráficos Apilados:** Cada canal tiene su panel independiente, sincronizados en tiempo (eje X).
    - **Colores Científicos:** `EHZ` (Verde), `ENZ/ENN/ENE` (Rojo).
- **Lógica de Importación Inteligente:**
    - **Corte y Unión (Merge):** Los archivos MiniSEED con micro-cortes se "cosen" automáticamente usando interpolación lineal para reconstruir señales continuas.
    - **Ordenamiento:** Los canales se muestran siempre en orden: `EHZ`, `ENE`, `ENN`, `ENZ`.
- **Conversión a Unidades Reales:** Las señales ya no muestran "counts" genéricos. Se escalan dinámicamente a **mm/s** (Velocidad) y **g** (Aceleración) usando los factores de calibración de los perfiles DAS03/DAS04.
- **Procesamiento en Lote (Batch):** Los filtros aplicados a un canal de aceleración se propagan automáticamente a los otros dos canales del mismo tipo de señal.
- **UI Desplegable:** Paneles laterales y de metadatos colapsables para permitir análisis a pantalla completa.

### Arquitectura Técnica
- **Modelos:** Pydantic para persistencia en archivos `.motus` (formato ZIP/JSON).
- **Headless Check:** El código es robusto pero requiere ejecutarse dentro del entorno virtual para cargar correctamente el plugin `cocoa` en macOS.

## 5. Guía de Inicio Rápido (Despliegue)
Para trabajar en este proyecto, sigue estrictamente:

```bash
# 1. Carpeta del proyecto
cd "/Users/Rattio/Documents/New project/motuswave"

# 2. Activar entorno virtual
source .venv/bin/activate

# 3. Reinstalación de seguridad (Si falla el plugin cocoa)
pip install --force-reinstall PySide6==6.7.3

# 4. Ejecución
python -m motuswave
```

## 6. Reglas de Oro para Futuros Cambios
1. **Unidades:** Siempre trabajar con unidades físicas SI antes de escalar para visualización.
2. **Batching:** Si una operación afecta a un eje triaxial, debe afectar a los tres.
3. **Estética:** Mantener el fondo blanco y alta legibilidad de fuentes en las gráficas.
4. **RAASW:** Nunca confundir con MASW multicanal clásico; mantener la nomenclatura radial secuencial.
