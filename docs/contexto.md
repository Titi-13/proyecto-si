# CONTEXTO — Sistema Inteligente de Semáforos por Zona (Modelo Mamdani)

## Descripción general
El **SSI-Zona** es un sistema de control inteligente basado en **lógica difusa Mamdani** que observa de manera global todos los semáforos y tramos de una zona urbana delimitada. A partir de la densidad vehicular detectada por cámaras/sensores y del estado interno de espera de cada cruce, el motor Mamdani infiere los tiempos óptimos de fase para mantener el tránsito lo más fluido posible en toda la zona.

## ¿Qué mide el éxito?
* **Fluidez continua en la zona:** Disminución de detenciones innecesarias y mejora en el avance coordinado entre semáforos consecutivos.
* **Reducción de congestión y tiempos de espera:** Equilibrio de carga entre cruces saturados y cruces con menor demanda.
* **Prevención de atascos en cadena** Limitación automática del flujo hacia semáforos adyacentes cuya densidad ya es alta.