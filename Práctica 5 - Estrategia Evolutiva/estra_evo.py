import numpy as np
import matplotlib.pyplot as plt


def inicializacion(UB: float, LB: float, N: int):
    X = np.random.uniform(low=LB, high=UB, size=N)
    return X

"""
    Representación
    - Binaria
    - Entera (secuancia de valores entoros)
    - Real (Punto flotante)
    - Alfabeto
    - Permutacional
    - Basada en Atboles
    - Hibrida

    Selección
    - Elitista
    - Proporcional a fitness
    - Ruleta
    - Escalada
    - Torneo
    - Rango
    - Gaussian
    - Jerarquia

    Tipos de Cruzamiento
    - En un punto
    - En 2 puntos
    - Cruzamiento uniforme
"""


if __name__ == "__main__":
    LB = 0
    UB = 1
    N = 10
    X = inicializacion(UB=UB, LB=LB, N=N)
    plt.scatter()