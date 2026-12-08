import matplotlib.pyplot as plt
import numpy as np
import matplotlib


def triangular(x, a, b, c):
    """
    Función de membresía triangular definida por los puntos a, b y c.
    """
    x_arr = np.asarray(x, dtype=float)
    y = np.zeros_like(x_arr, dtype=float)

    if b != a:
        asc = (x_arr > a) & (x_arr <= b)
        y[asc] = (x_arr[asc] - a) / (b - a)

    if c != b:
        desc = (x_arr > b) & (x_arr < c)
        y[desc] = (c - x_arr[desc]) / (c - b)

    if a == b:
        y = np.where(x_arr == a, 1.0, y)
    if b == c:
        y = np.where(x_arr == b, 1.0, y)

    return np.clip(y, 0.0, 1.0)


def trapezoidal(x, a, b, c, d):
    """
    Función de membresía trapezoidal definida por los puntos a, b, c y d.
    """
    x_arr = np.asarray(x, dtype=float)
    y = np.zeros_like(x_arr, dtype=float)

    if b != a:
        asc = (x_arr > a) & (x_arr < b)
        y[asc] = (x_arr[asc] - a) / (b - a)

    meseta = (x_arr >= b) & (x_arr <= c)
    y[meseta] = 1.0

    if d != c:
        desc = (x_arr > c) & (x_arr < d)
        y[desc] = (d - x_arr[desc]) / (d - c)

    return np.clip(y, 0.0, 1.0)


def gaussiana(x, media, sigma):
    """
    Función de membresía gaussiana definida por media y sigma (> 0).
    """
    if sigma <= 0:
        raise ValueError("El parámetro 'sigma' debe ser mayor que 0.")
    x_arr = np.asarray(x, dtype=float)
    y = np.exp(-0.5 * ((x_arr - media) / sigma) ** 2)
    return np.clip(y, 0.0, 1.0)


def graficar_conjuntos_zona(guardar_ruta: str = "docs/funciones_membresia_zona.png"):
    """
    Grafica los conjuntos del universo [0, 100] de Densidad Vehicular.
    """
    universo_x = np.linspace(0, 100, 500)

    mu_baja = trapezoidal(universo_x, a=0, b=0, c=20, d=35)
    mu_media = triangular(universo_x, a=25, b=50, c=75)
    mu_alta = gaussiana(universo_x, media=85, sigma=12)

    plt.figure(figsize=(9, 5))
    plt.plot(universo_x, mu_baja, label="Baja / Fluido — trapezoidal(x, 0, 0, 20, 35)", linewidth=2)
    plt.plot(universo_x, mu_media, label="Media / Moderado — triangular(x, 25, 50, 75)", linewidth=2)
    plt.plot(universo_x, mu_alta, label="Alta / Congestionado — gaussiana(x, 85, 12)", linewidth=2)

    plt.title("Funciones de Membresía — Densidad Vehicular de la Zona")
    plt.xlabel("Densidad Vehicular (Universo [0, 100])")
    plt.ylabel("Grado de pertenencia μ(x)")
    plt.xlim(0, 100)
    plt.ylim(-0.05, 1.1)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()

    if guardar_ruta:
        plt.savefig(guardar_ruta, dpi=300)
        print(f"Gráfica guardada en: {guardar_ruta}")

    if matplotlib.get_backend().lower() != "agg":
        plt.show()
    else:
        plt.close()


if __name__ == "__main__":
    graficar_conjuntos_zona()