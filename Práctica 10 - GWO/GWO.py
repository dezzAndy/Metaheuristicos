"""
Inicializar poblacion
evaluar fitness de cada lobo
identificar
    alfa
    beta 
    gamma
mientras criterio de parada != 1
    Actualizar a (criterio de decaimineto, de 2 a 0)
    Para cada lobo
        Calcular A1, A2, A3
        Calcular C1, C2, C3
        Calcular X1 (alfa)
        Calcular X2 (beta)
        Calcular X3 (gamma)

Actualizar posicion
    X = (X1 + X2 + X3) / 3
evaluar fitness
actualizar alfa, beta, gamma
retorna alfa
"""
import numpy as np

def GWO(func, bounds, pop_size):
    