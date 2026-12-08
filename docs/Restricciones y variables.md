# Variables, Universos y Base de Reglas Mamdani

## 1. Variables de Entrada (Antecedentes)

### A. Densidad Vehicular Propia — Universo $[0, 100]$ (%)
* **Baja / Fluido:** `trapezoidal(x, 0, 0, 20, 35)`
* **Media / Moderado:** `triangular(x, 25, 50, 75)`
* **Alta / Congestionado:** `gaussiana(x, 85, 12)`

### B. Espera Acumulada en el Modelo de Zona — Universo $[0, 10]$ (ciclos)
* **Poca:** `trapezoidal(e, 0, 0, 1, 3)`
* **Moderada:** `triangular(e, 2, 4, 6)`
* **Crítica:** `trapezoidal(e, 5, 7, 10, 10)`

### C. Densidad en Semáforos Adyacentes — Universo $[0, 100]$ (%)
* **Libre:** `trapezoidal(a, 0, 0, 35, 60)`
* **Saturado:** `trapezoidal(a, 55, 75, 100, 100)`

## 2. Variable de Salida (Consecuente)

### Duración de Luz Verde — Universo $[5, 50]$ (segundos)
* **Corta:** `trapezoidal(y, 5, 5, 12, 22)`
* **Media:** `triangular(y, 18, 28, 38)`
* **Larga:** `trapezoidal(y, 32, 40, 50, 50)`

## 3. Base de Reglas Lingüísticas Mamdani
* **R1:** SI Densidad es *Baja* Y Espera es *Poca* ENTONCES Duración es *Corta*.
* **R2:** SI Densidad es *Baja* Y Espera es *Crítica* ENTONCES Duración es *Media*.
* **R3:** SI Densidad es *Media* Y Adyacente es *Libre* ENTONCES Duración es *Media*.
* **R4:** SI Densidad es *Media* Y Espera es *Crítica* Y Adyacente es *Libre* ENTONCES Duración es *Larga*.
* **R5:** SI Densidad es *Alta* Y Adyacente es *Libre* ENTONCES Duración es *Larga*.
* **R6:** SI Densidad es *Alta* Y Adyacente es *Saturado* ENTONCES Duración es *Media*.
* **R7:** SI Densidad es *Media* Y Adyacente es *Saturado* ENTONCES Duración es *Corta*.