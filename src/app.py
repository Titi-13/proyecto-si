from pathlib import Path
import json

from membresia import graficar_conjuntos_zona
from motor_mamdani import SistemaDifusoMamdani


class AgenteZonaMamdani:
    """
    Agente basado en modelo gobernado por el Sistema Difuso Mamdani
    con enclavamiento de seguridad en cruces y coordinación de ejes compatibles.
    """

    TIEMPO_AMBAR_SEG = 3.0
    TIEMPO_TODO_ROJO_SEG = 2.0

    def __init__(self, carpeta_salidas: Path = Path("docs")):
        self.motor_mamdani = SistemaDifusoMamdani()
        self.carpeta_salidas = Path(carpeta_salidas)
        self.carpeta_salidas.mkdir(parents=True, exist_ok=True)
        self.modelo_zona = {
            "ciclos_espera": {},
            "tiempo_verde_acumulado": {},
            "ultimo_estado_luz": {},
            "historial_densidad_global": [],
        }

    def percibir(self, datos_zona: dict) -> dict:
        semaforos = datos_zona.get("semaforos", {})
        percepcion_semaforos = {}
        densidades = []

        for sem_id, info in semaforos.items():
            densidad = float(info.get("densidad", 0.0))
            estado_previo = self.modelo_zona["ultimo_estado_luz"].get(
                sem_id, info.get("estado_luz", "rojo")
            )
            percepcion_semaforos[sem_id] = {
                "ubicacion": info.get("ubicacion", sem_id),
                "cruce_id": info.get("cruce_id", sem_id),
                "densidad": densidad,
                "estado_luz": estado_previo,
                "adyacentes": list(info.get("adyacentes", [])),
                "conflictos": list(info.get("conflictos", [])),
                "eje_compatible": list(info.get("eje_compatible", [])),
            }
            densidades.append(densidad)

        densidad_global = round(sum(densidades) / len(densidades), 2) if densidades else 0.0
        return {
            "nombre_zona": datos_zona.get("zona", "Zona delimitada"),
            "semaforos": percepcion_semaforos,
            "densidad_global": densidad_global,
        }

    def _tiene_conflicto_con_activos(self, sem_id: str, semaforos: dict, activos: set) -> bool:
        conflictos_propios = set(semaforos[sem_id].get("conflictos", []))
        for activo in activos:
            conflictos_del_activo = set(semaforos[activo].get("conflictos", []))
            if activo in conflictos_propios or sem_id in conflictos_del_activo:
                return True
        return False

    def _asignar_verdes_con_ejes_y_conflictos(self, ordenados: list, semaforos: dict) -> set:
        seleccionados_verde = set()
        bloqueados_por_conflicto = set()

        for sem_id, _ in ordenados:
            if sem_id in seleccionados_verde or sem_id in bloqueados_por_conflicto:
                continue

            if self._tiene_conflicto_con_activos(sem_id, semaforos, seleccionados_verde):
                bloqueados_por_conflicto.add(sem_id)
                continue

            seleccionados_verde.add(sem_id)
            bloqueados_por_conflicto.update(semaforos[sem_id].get("conflictos", []))

            for companero_eje in semaforos[sem_id].get("eje_compatible", []):
                if companero_eje not in semaforos:
                    continue
                if companero_eje in seleccionados_verde or companero_eje in bloqueados_por_conflicto:
                    continue
                if self._tiene_conflicto_con_activos(companero_eje, semaforos, seleccionados_verde):
                    continue

                seleccionados_verde.add(companero_eje)
                bloqueados_por_conflicto.update(
                    semaforos[companero_eje].get("conflictos", [])
                )

        return seleccionados_verde

    def decidir(self, percepcion: dict) -> dict:
        semaforos = percepcion.get("semaforos", {})
        inferencias = {}
        entradas_guardadas = {}

        for sem_id, info in semaforos.items():
            densidad = info["densidad"]
            espera = self.modelo_zona["ciclos_espera"].get(sem_id, 0)
            verde_acumulado = self.modelo_zona["tiempo_verde_acumulado"].get(sem_id, 0.0)

            densidades_ady = [
                semaforos.get(ady, {}).get("densidad", 0.0) for ady in info["adyacentes"]
            ]
            max_adyacente = max(densidades_ady) if densidades_ady else 0.0

            entradas_guardadas[sem_id] = {
                "densidad": densidad,
                "ciclos_espera": espera,
                "densidad_adyacente": max_adyacente,
            }

            resultado_mamdani = self.motor_mamdani.inferir(
                densidad=densidad,
                ciclos_espera=espera,
                densidad_adyacente=max_adyacente,
            )

            duracion = resultado_mamdani["duracion_seg"]
            if verde_acumulado >= 60.0:
                duracion = max(8.0, round(duracion * 0.65, 2))

            prioridad = duracion + (espera * 4.0)

            inferencias[sem_id] = {
                "ubicacion": info["ubicacion"],
                "cruce_id": info["cruce_id"],
                "duracion_mamdani": duracion,
                "prioridad": round(prioridad, 2),
                "fuzificacion": resultado_mamdani["fuzificacion"],
                "consecuentes": resultado_mamdani["consecuentes"],
            }

        ordenados = sorted(
            inferencias.items(),
            key=lambda item: item[1]["prioridad"],
            reverse=True,
        )

        seleccionados_verde = self._asignar_verdes_con_ejes_y_conflictos(ordenados, semaforos)

        ordenes = {}
        for sem_id, datos_inf in inferencias.items():
            info = semaforos[sem_id]
            duracion = datos_inf["duracion_mamdani"]
            estado_anterior = info["estado_luz"]

            if sem_id in seleccionados_verde:
                luz = "verde"
                hubo_cambio_fase = any(
                    semaforos.get(rival, {}).get("estado_luz") == "verde"
                    for rival in info["conflictos"]
                )
                transicion = (
                    f"Despeje previo: {self.TIEMPO_AMBAR_SEG}s ámbar + {self.TIEMPO_TODO_ROJO_SEG}s todo-rojo"
                    if hubo_cambio_fase
                    else "Sin cambio de fase conflictiva"
                )
            else:
                luz = "rojo"
                duracion = max(8.0, round(duracion * 0.5, 2))
                transicion = (
                    f"Cierre seguro: {self.TIEMPO_AMBAR_SEG}s ámbar -> ROJO"
                    if estado_anterior == "verde"
                    else "En espera segura (enclavado)"
                )

            ordenes[sem_id] = {
                "ubicacion": datos_inf["ubicacion"],
                "cruce_id": datos_inf["cruce_id"],
                "luz": luz,
                "duracion_seg": duracion,
                "seguridad_cruce": transicion,
                "fuzificacion_densidad": datos_inf["fuzificacion"]["densidad"],
                "consecuentes_mamdani": datos_inf["consecuentes"],
            }

        self._verificar_seguridad_cruce(semaforos, ordenes)

        decision = {
            "zona": percepcion["nombre_zona"],
            "densidad_global": percepcion["densidad_global"],
            "ordenes": ordenes,
            "_entradas_mamdani": entradas_guardadas,
        }
        self._actualizar_modelo(percepcion, ordenes)
        return decision

    @staticmethod
    def _verificar_seguridad_cruce(semaforos: dict, ordenes: dict) -> None:
        for sem_id, orden in ordenes.items():
            if orden["luz"] != "verde":
                continue
            for rival in semaforos[sem_id].get("conflictos", []):
                if ordenes.get(rival, {}).get("luz") == "verde":
                    raise RuntimeError(
                        f"FALLO DE SEGURIDAD EN CRUCE: {sem_id} y {rival} quedaron en VERDE simultáneamente."
                    )

    def _actualizar_modelo(self, percepcion: dict, ordenes: dict) -> None:
        self.modelo_zona["historial_densidad_global"].append(percepcion["densidad_global"])
        for sem_id, orden in ordenes.items():
            self.modelo_zona["ultimo_estado_luz"][sem_id] = orden["luz"]
            if orden["luz"] == "verde":
                self.modelo_zona["ciclos_espera"][sem_id] = 0
                self.modelo_zona["tiempo_verde_acumulado"][sem_id] = round(
                    self.modelo_zona["tiempo_verde_acumulado"].get(sem_id, 0.0) + orden["duracion_seg"],
                    2,
                )
            else:
                self.modelo_zona["ciclos_espera"][sem_id] = (
                    self.modelo_zona["ciclos_espera"].get(sem_id, 0) + 1
                )
                self.modelo_zona["tiempo_verde_acumulado"][sem_id] = 0.0

    def accionar(self, decision: dict, etiqueta_escenario: str = "escenario") -> None:
        print(
            f"\n=== ZONA: {decision['zona']} | Densidad Global: {decision['densidad_global']}% ==="
        )
        for sem_id, orden in decision["ordenes"].items():
            print(
                f"  • [{orden['cruce_id']}] {sem_id} ({orden['ubicacion']}): "
                f"{orden['luz'].upper()} ({orden['duracion_seg']}s) | "
                f"{orden['seguridad_cruce']} | "
                f"Membresía={orden['fuzificacion_densidad']}"
            )

        ordenes_items = list(decision["ordenes"].items())
        if ordenes_items and decision.get("_entradas_mamdani"):
            sem_top, _ = max(ordenes_items, key=lambda item: item[1]["duracion_seg"])
            ent = decision["_entradas_mamdani"][sem_top]
            ruta_img = self.carpeta_salidas / f"inferencia_{etiqueta_escenario}_{sem_top}.png"
            self.motor_mamdani.graficar_inferencia(
                densidad=ent["densidad"],
                ciclos_espera=ent["ciclos_espera"],
                densidad_adyacente=ent["densidad_adyacente"],
                guardar_ruta=str(ruta_img),
            )

    def ejecutar_ciclo(self, datos_zona: dict, etiqueta_escenario: str = "escenario") -> dict:
        percepcion = self.percibir(datos_zona)
        decision = self.decidir(percepcion)
        self.accionar(decision, etiqueta_escenario=etiqueta_escenario)
        return decision


if __name__ == "__main__":
    raiz_proyecto = Path(__file__).resolve().parent.parent
    carpeta_docs = raiz_proyecto / "docs"
    ruta_datos = raiz_proyecto / "data" / "datos_prueba_zona.json"

    graficar_conjuntos_zona(guardar_ruta=str(carpeta_docs / "funciones_membresia_zona.png"))

    if ruta_datos.exists():
        with ruta_datos.open("r", encoding="utf-8") as archivo:
            contenido = json.load(archivo)

        agente = AgenteZonaMamdani(carpeta_salidas=carpeta_docs)
        for escenario in contenido.get("escenarios", []):
            esc_id = escenario.get("id", "escenario")
            print(f"\n>>> Escenario: {esc_id} — {escenario.get('descripcion', '')}")
            agente.ejecutar_ciclo(
                {"zona": contenido.get("zona", "Zona"), "semaforos": escenario["semaforos"]},
                etiqueta_escenario=esc_id,
            )
    else:
        print(f"No se encontró el archivo de datos en: {ruta_datos}")