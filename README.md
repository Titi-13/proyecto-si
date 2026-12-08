# Sistema Inteligente de Semáforos por Zona — Modelo Difuso Mamdani (SSI-Zona)

Sistema inteligente basado en **inferencia difusa tipo Mamdani** para regular y coordinar todos los semáforos dentro de una zona delimitada (Ameca, Jalisco), maximizando la fluidez vehicular y evitando bloqueos en cadena (*spillback*).

## Arquitectura Mamdani del sistema
* **PERCIBE:** Captura densidad vehicular propia, estado actual de luz y carga de semáforos adyacentes en toda la zona.
* **DECIDE (Motor Mamdani):**
  1. **Fuzificación:** Evalúa las entradas mediante funciones de membresía (`trapezoidal`, `triangular`, `gaussiana`).
  2. **Evaluación de Reglas e Implicación:** Aplica reglas `SI-ENTONCES` con operadores difusos (`min` / `max`).
  3. **Agregación y Defuzificación:** Combina las salidas difusas y calcula el **centroide** para obtener la duración óptima de luz verde en segundos.
* **ACCIONA:** Sincroniza y ejecuta los cambios de luces y tiempos en todos los semáforos de la zona.