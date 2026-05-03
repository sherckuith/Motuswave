# Manual de Despliegue y Pruebas - MotusWave Desktop

Este documento contiene la guía rápida de comandos necesarios para instalar, desplegar y ejecutar MotusWave Desktop en un entorno de desarrollo local.

## Guía Rápida de Ejecución

Para iniciar la aplicación o solucionar problemas relacionados con el entorno o fallos de la librería gráfica (como el error de plugin "cocoa" en macOS), ejecuta las siguientes instrucciones en tu terminal:

```bash
# 1. Asegúrate de estar en la carpeta del proyecto
cd "/Users/Rattio/Documents/New project/motuswave"

# 2. Reactiva el entorno virtual (CRÍTICO)
source .venv/bin/activate

# 3. Fuerza una reinstalación limpia de la librería gráfica por si se corrompió
pip install --force-reinstall PySide6==6.7.3

# 4. Inicia la aplicación
python -m motuswave
```

---

## Solución de Problemas Frecuentes (Troubleshooting)

### Error: `Could not find the Qt platform plugin "cocoa"`
- **Causa:** Se está ejecutando el comando fuera del entorno virtual activo, por lo que el sistema intenta usar el Python global de macOS, el cual no tiene la versión correcta de `PySide6`.
- **Solución:** Ejecutar `source .venv/bin/activate` en la terminal antes de iniciar la aplicación. Si el problema persiste dentro del entorno virtual, ejecutar el Paso 3 de la guía rápida.

### Error de "No module named motuswave"
- **Causa:** El paquete no está instalado en modo desarrollo o el entorno virtual no está activo.
- **Solución:** Activar el entorno (`source .venv/bin/activate`) y ejecutar `pip install -e ".[dev]"`.

### Inconsistencia en importación de archivos
- **Causa:** Importaciones de archivos corrompidos o formato MiniSEED defectuoso.
- **Solución:** Revisar el registro detallado en la pestaña "Log" (Panel de Análisis) dentro de la aplicación.
