"""
    Diferencial Evolution
        El algoritmo de evolucion diferencial es un metodo de optimizacion numerica que busca la
        mejor solucion a un problema matematico mejorando iterativamente una poblacion de
        soluciones candidatas mediante operaciones inspiradas en la evoulcion biologica.
"""

import numpy as np
import matplotlib.pyplot as plt
import cv2

def ackley(x, a=20, b=0.2, c=2 * np.pi):
    """
    Función Ackley para d dimensiones.
    Mínimo global en x = [0, 0, ..., 0] con f(x) = 0.
    """
    d = len(x)
    sum_sq = np.sum(x**2)
    sum_cos = np.sum(np.cos(c * x))
    
    term1 = -a * np.exp(-b * np.sqrt(sum_sq / d))
    term2 = -np.exp(sum_cos / d)
    
    return term1 + term2 + a + np.e

def rosenbrock(x):
    """
    Función de Rosenbrock en D dimensiones.
    Mínimo global en x = [1, 1, ..., 1] con f(x) = 0.
    """
    return np.sum(100.0 * (x[1:] - x[:-1]**2)**2 + (1 - x[:-1])**2)

def differential_evolution(func, bounds, pop_size=50, F=0.8, CR=0.7, max_iters=1000):
    """
    Algoritmo de Evolución Diferencial para minimización.
    
    Parámetros:
    - func: Función objetivo a minimizar.
    - bounds: Lista de tuplas (min, max) para cada dimensión.
    - pop_size: Tamaño de la población (agentes).
    - F: Factor de mutación (típicamente entre 0.5 y 1.0).
    - CR: Probabilidad de cruzamiento (típicamente entre 0.5 y 0.9).
    - max_iters: Número máximo de generaciones.
    """
    # Configuración de límites y dimensiones
    bounds = np.array(bounds)
    dim = len(bounds)
    min_b, max_b = bounds[:, 0], bounds[:, 1]
    
    # 1. Inicializar población aleatoria dentro de los límites
    pop = min_b + np.random.rand(pop_size, dim) * (max_b - min_b)
    fitness = np.apply_along_axis(func, 1, pop)
    
    # Rastrear la mejor solución global
    best_idx = np.argmin(fitness)
    best_vector = pop[best_idx]
    best_fitness = fitness[best_idx]

    history = [best_fitness]
    
    # Bucle principal de evolución
    for _ in range(max_iters):
        for i in range(pop_size):
            # 2. Seleccionar 3 individuos aleatorios distintos al actual (a, b, c)
            idxs = [idx for idx in range(pop_size) if idx != i]
            a, b, c = pop[np.random.choice(idxs, 3, replace=False)]
            
            # 3. Mutación: Crear vector donante y mantenerlo dentro de los límites
            mutant = np.clip(a + F * (b - c), min_b, max_b)
            
            # 4. Cruzamiento (Crossover): Recombinación binomial
            cross_points = np.random.rand(dim) < CR
            # Asegurar que al menos una dimensión provenga del mutante
            if not np.any(cross_points):
                cross_points[np.random.randint(0, dim)] = True
                
            trial = np.where(cross_points, mutant, pop[i])
            
            # 5. Selección: Reemplazo si el vector de prueba es mejor
            trial_fitness = func(trial)
            if trial_fitness > fitness[i]:
                pop[i] = trial
                fitness[i] = trial_fitness
                
                # Actualizar el mejor global si es necesario
                if trial_fitness > best_fitness:
                    best_vector = trial
                    best_fitness = trial_fitness

        history.append(best_fitness)

    return best_vector, best_fitness, history


def otsu(imagen, umbral):
    cv2.colorChange()

# ==========================================
# Ejemplo de uso
# ==========================================

if __name__ == "__main__":
    # Parámetros del problema
    limites_2d = [(-100, 100), (-100, 100)]
    max_generaciones = 1000
    
    # Ejecución
    mejor_sol, mejor_fit, historial = differential_evolution(
        func=rosenbrock,
        bounds=limites_2d,
        pop_size=50,
        F=0.5,
        CR=0.6,
        max_iters=max_generaciones
    )
    
    # ==========================================
    # GENERACIÓN DEL GRÁFICO CON MATPLOTLIB
    # ==========================================
    plt.figure(figsize=(9, 5))
    
    # Trazar la curva de convergencia
    plt.plot(historial, color='#1f77b4', linewidth=2, label='Mejor Fitness f(x)')
    
    # Personalización visual
    plt.title('Curva de Convergencia: Evolución Diferencial (Ackley 2D)', fontsize=13, fontweight='bold')
    plt.xlabel('Generación', fontsize=11)
    plt.ylabel('Valor de la Función Objetivo $f(x)$', fontsize=11)
    
    # Escala logarítmica para ver la precisión a niveles de 1e-15
    plt.yscale('log')
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend(loc='upper right', fontsize=10)
    
    plt.tight_layout()
    plt.show()
