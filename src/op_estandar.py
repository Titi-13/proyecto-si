import numpy as np


def _a_arreglo(valor):
    return np.asarray(valor, dtype=float)


# --- Operaciones estándar de lógica difusa ---
def union_max(a, b):
    """Unión estándar: max(A, B)."""
    return np.round(np.maximum(_a_arreglo(a), _a_arreglo(b)), 4)


def interseccion_min(a, b):
    """Intersección estándar: min(A, B)."""
    return np.round(np.minimum(_a_arreglo(a), _a_arreglo(b)), 4)


def complemento(a):
    """Complemento estándar: 1 - A."""
    return np.round(1.0 - _a_arreglo(a), 4)


def diferencia_estandar(a, b):
    """Diferencia difusa A - B: min(A, 1 - B)."""
    return interseccion_min(a, complemento(b))


# --- Operaciones algebraicas / probabilísticas y acotadas ---
def union_probabilistica(a, b):
    """Unión algebraica / probabilística: A + B - (A * B)."""
    arr_a, arr_b = _a_arreglo(a), _a_arreglo(b)
    return np.round(arr_a + arr_b - (arr_a * arr_b), 4)


def interseccion_algebraica(a, b):
    """Intersección algebraica / producto: A * B."""
    return np.round(_a_arreglo(a) * _a_arreglo(b), 4)


def suma_acotada(a, b):
    """Suma acotada: min(1, A + B)."""
    return np.round(np.minimum(1.0, _a_arreglo(a) + _a_arreglo(b)), 4)


def diferencia_acotada(a, b):
    """Diferencia acotada: max(0, A - B)."""
    return np.round(np.maximum(0.0, _a_arreglo(a) - _a_arreglo(b)), 4)


if __name__ == "__main__":
    A = [0.20, 0.70, 1.00, 0.40]
    B = [0.60, 0.50, 0.30, 0.00]

    print("A:", A)
    print("B:", B)
    print("Unión estándar (max):       ", union_max(A, B))
    print("Intersección estándar (min):", interseccion_min(A, B))
    print("Complemento de A:           ", complemento(A))
    print("Diferencia A - B:           ", diferencia_estandar(A, B))
    print("Unión probabilística:       ", union_probabilistica(A, B))
    print("Intersección algebraica:    ", interseccion_algebraica(A, B))
    print("Suma acotada:               ", suma_acotada(A, B))
    print("Diferencia acotada:         ", diferencia_acotada(A, B))