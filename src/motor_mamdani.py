import matplotlib
import matplotlib.pyplot as plt
import numpy as np

from membresia import gaussiana, trapezoidal, triangular
from op_estandar import interseccion_min, union_max


class SistemaDifusoMamdani:
    """
    Implementación completa del Modelo Difuso Mamdani para la regulación
    coordinada de semáforos en una zona.
    """

    def __init__(self):
        # Universos del discurso
        self.univ_densidad = np.linspace(0, 100, 501)
        self.univ_espera = np.linspace(0, 10, 201)
        self.univ_adyacente = np.linspace(0, 100, 501)
        self.univ_duracion = np.linspace(5, 50, 451)

        # Conjuntos difusos de salida (Duración de luz verde en segundos)
        self.salida_corta = trapezoidal(self.univ_duracion, 5, 5, 12, 22)
        self.salida_media = triangular(self.univ_duracion, 18, 28, 38)
        self.salida_larga = trapezoidal(self.univ_duracion, 32, 40, 50, 50)

    def fuzificar(self, densidad: float, ciclos_espera: float, densidad_adyacente: float) -> dict:
        """
        Etapa 1 Mamdani: Convierte entradas nítidas en grados de pertenencia [0, 1].
        """
        d_val = float(np.clip(densidad, 0.0, 100.0))
        e_val = float(np.clip(ciclos_espera, 0.0, 10.0))
        a_val = float(np.clip(densidad_adyacente, 0.0, 100.0))

        mu_densidad = {
            "baja": float(trapezoidal(d_val, 0, 0, 20, 35)),
            "media": float(triangular(d_val, 25, 50, 75)),
            "alta": float(gaussiana(d_val, 85, 12)),
        }

        mu_espera = {
            "poca": float(trapezoidal(e_val, 0, 0, 1, 3)),
            "moderada": float(triangular(e_val, 2, 4, 6)),
            "critica": float(trapezoidal(e_val, 5, 7, 10, 10)),
        }

        mu_adyacente = {
            "libre": float(trapezoidal(a_val, 0, 0, 35, 60)),
            "saturado": float(trapezoidal(a_val, 55, 75, 100, 100)),
        }

        return {
            "densidad": mu_densidad,
            "espera": mu_espera,
            "adyacente": mu_adyacente,
        }

    def evaluar_reglas(self, grados: dict) -> dict:
        """
        Etapa 2 Mamdani: Evalúa la base de reglas lingüísticas usando
        intersección mínima (AND) y unión máxima (OR).
        """
        d = grados["densidad"]
        e = grados["espera"]
        a = grados["adyacente"]

        reglas = {
            "R1_baja_poca_corta": float(interseccion_min(d["baja"], e["poca"])),
            "R2_baja_critica_media": float(interseccion_min(d["baja"], e["critica"])),
            "R3_media_libre_media": float(interseccion_min(d["media"], a["libre"])),
            "R4_media_critica_libre_larga": float(
                interseccion_min(interseccion_min(d["media"], e["critica"]), a["libre"])
            ),
            "R5_alta_libre_larga": float(interseccion_min(d["alta"], a["libre"])),
            "R6_alta_saturado_media": float(interseccion_min(d["alta"], a["saturado"])),
            "R7_media_saturado_corta": float(interseccion_min(d["media"], a["saturado"])),
        }

        activacion_consecuentes = {
            "corta": max(reglas["R1_baja_poca_corta"], reglas["R7_media_saturado_corta"]),
            "media": max(
                reglas["R2_baja_critica_media"],
                reglas["R3_media_libre_media"],
                reglas["R6_alta_saturado_media"],
            ),
            "larga": max(reglas["R4_media_critica_libre_larga"], reglas["R5_alta_libre_larga"]),
        }

        return {"reglas": reglas, "consecuentes": activacion_consecuentes}

    def implicar_y_agregar(self, consecuentes: dict) -> np.ndarray:
        """
        Etapa 3 Mamdani: Recorta los conjuntos de salida (implicación min)
        y los une en una sola curva difusa resultante (agregación max).
        """
        recorte_corta = np.minimum(consecuentes["corta"], self.salida_corta)
        recorte_media = np.minimum(consecuentes["media"], self.salida_media)
        recorte_larga = np.minimum(consecuentes["larga"], self.salida_larga)

        agregada = union_max(union_max(recorte_corta, recorte_media), recorte_larga)
        return agregada

    def defuzificar_centroide(self, curva_agregada: np.ndarray) -> float:
        """
        Etapa 4 Mamdani: Calcula el centroide de la curva agregada para obtener
        un valor nítido en segundos.
        """
        area = float(np.sum(curva_agregada))
        if area == 0.0:
            return 15.0
        centroide = float(np.sum(self.univ_duracion * curva_agregada) / area)
        return round(centroide, 2)

    def inferir(self, densidad: float, ciclos_espera: float, densidad_adyacente: float) -> dict:
        """
        Ejecuta el flujo Mamdani completo de extremo a extremo.
        """
        grados = self.fuzificar(densidad, ciclos_espera, densidad_adyacente)
        eval_reglas = self.evaluar_reglas(grados)
        curva_agregada = self.implicar_y_agregar(eval_reglas["consecuentes"])
        duracion_seg = self.defuzificar_centroide(curva_agregada)

        return {
            "duracion_seg": duracion_seg,
            "fuzificacion": {
                k: {sub_k: round(sub_v, 3) for sub_k, sub_v in v.items()}
                for k, v in grados.items()
            },
            "consecuentes": {
                k: round(v, 3) for k, v in eval_reglas["consecuentes"].items()
            },
            "curva_agregada": curva_agregada,
        }

    def graficar_inferencia(
        self,
        densidad: float,
        ciclos_espera: float,
        densidad_adyacente: float,
        guardar_ruta: str = "docs/inferencia_mamdani_ejemplo.png",
    ) -> None:
        """
        Genera una gráfica con la curva difusa agregada y el centroide calculado.
        """
        resultado = self.inferir(densidad, ciclos_espera, densidad_adyacente)
        curva = resultado["curva_agregada"]
        centroide = resultado["duracion_seg"]

        plt.figure(figsize=(9, 4.5))
        plt.plot(self.univ_duracion, self.salida_corta, "--", alpha=0.5, label="Salida: Corta")
        plt.plot(self.univ_duracion, self.salida_media, "--", alpha=0.5, label="Salida: Media")
        plt.plot(self.univ_duracion, self.salida_larga, "--", alpha=0.5, label="Salida: Larga")
        plt.fill_between(self.univ_duracion, curva, alpha=0.35, color="tab:blue", label="Área agregada Mamdani")
        plt.plot(self.univ_duracion, curva, color="tab:blue", linewidth=2)
        plt.axvline(centroide, color="tab:red", linestyle="-.", linewidth=2, label=f"Centroide = {centroide}s")

        plt.title(
            f"Inferencia Mamdani (Densidad={densidad}%, Espera={ciclos_espera}, Adyacente={densidad_adyacente}%)"
        )
        plt.xlabel("Duración de Luz Verde (segundos)")
        plt.ylabel("Grado de Pertenencia μ(y)")
        plt.ylim(-0.05, 1.1)
        plt.grid(True, linestyle="--", alpha=0.4)
        plt.legend()
        plt.tight_layout()

        if guardar_ruta:
            plt.savefig(guardar_ruta, dpi=300)
            print(f"Gráfica Mamdani guardada en: {guardar_ruta}")

        if matplotlib.get_backend().lower() != "agg":
            plt.show()
        else:
            plt.close()


if __name__ == "__main__":
    mamdani = SistemaDifusoMamdani()
    res = mamdani.inferir(densidad=82.0, ciclos_espera=2, densidad_adyacente=45.0)
    print("Duración inferida (centroide):", res["duracion_seg"], "s")
    print("Fuzificación:", res["fuzificacion"])
    print("Consecuentes:", res["consecuentes"])
    mamdani.graficar_inferencia(densidad=82.0, ciclos_espera=2, densidad_adyacente=45.0)