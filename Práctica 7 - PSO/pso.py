"""
Inicializar población
evaluar población em función objetivo
elegir mejor partícula

while (criterio de paro)
    for (todas las partículas)
    Generar nueva velocidad
    calcular nueva posición
    evaluar función objetivo
    elegir mejor partícula
end for

Actualizar mejor partícula global
end while
"""

import numpy as np
import random
import warnings
import copy
import pandas as pd
import time
from datetime import datetime

import matplotlib
matplotlib.use("Agg", force=True)
import matplotlib.pyplot as plt
import matplotlib.animation as animation

try:
    import plotly.express as px
except ImportError:
    px = None


def calcular_entropia(y):
    """Calcula la entropía de una lista o array de etiquetas."""
    if len(y) == 0:
        return 0
    unique, counts = np.unique(y, return_counts=True)
    probs = counts / len(y)
    # Evitar log(0)
    probs = probs[probs > 0]
    return -np.sum(probs * np.log2(probs))

def entropia_multinivel(y, atributo):
    """
    Calcula la entropía condicional (multinivel) respecto a un atributo.
    y: Etiquetas objetivo
    atributo: Valores del atributo que divide los datos
    """
    total = len(y)
    entropia_total = 0
    
    # Agrupar por valores únicos del atributo
    unique_vals = np.unique(atributo)
    
    for val in unique_vals:
        # Filtrar el subgrupo
        y_sub = y[atributo == val]
        # Calcular la entropía del subgrupo
        ent_sub = calcular_entropia(y_sub)
        # Ponderar por la proporción del subgrupo
        entropia_total += (len(y_sub) / total) * ent_sub
        
    return entropia_total

# Función objetivo que se quiere minimizar
def funcion_objetivo(x_0, x_1):
    """
    Para la región acotada entre −10<=x_0<=0 y −6.5<=x_1<=0 la función tiene
    múltiples mínimos locales y un único minimo global que se encuentra en
    f(−3.1302468,−1.5821422) = −106.7645367
    """
    """
    f = np.sin(x_1) * np.exp(1 - np.cos(x_0)) ** 2 \
        + np.cos(x_0) * np.exp(1 - np.sin(x_1)) ** 2 \
        + (x_0 - x_1) ** 2
    """
    f = entropia_multinivel
    return f


class Particula:
    def __init__(self, n_variables, limites_inf, limites_sup):
        self.n_variables = n_variables
        self.limites_inf = np.asarray(limites_inf, dtype=float)
        self.limites_sup = np.asarray(limites_sup, dtype=float)
        self.posicion = np.random.uniform(self.limites_inf, self.limites_sup)
        self.velocidad = np.zeros(self.n_variables)
        self.mejor_posicion = self.posicion.copy()
        self.mejor_valor = None
        self.valor_actual = None

    def evaluar(self, funcion_objetivo):
        self.valor_actual = funcion_objetivo(*self.posicion)
        if self.mejor_valor is None:
            self.mejor_valor = self.valor_actual
            self.mejor_posicion = self.posicion.copy()
        elif self.valor_actual < self.mejor_valor:
            self.mejor_valor = self.valor_actual
            self.mejor_posicion = self.posicion.copy()
        return self.valor_actual


class Enjambre:
    def __init__(self, n_particulas, n_variables, limites_inf, limites_sup, verbose=False):
        self.n_particulas = n_particulas
        self.n_variables = n_variables
        self.limites_inf = np.asarray(limites_inf, dtype=float)
        self.limites_sup = np.asarray(limites_sup, dtype=float)
        self.verbose = verbose
        self.poblacion = [
            Particula(n_variables, limites_inf, limites_sup)
            for _ in range(n_particulas)
        ]
        self.mejor_posicion_global = None
        self.mejor_valor_global = np.inf
        self.historico_particulas = []
        self.resultados_df = pd.DataFrame(columns=["iteracion", "mejor_valor_enjambre", "mejor_posicion_enjambre"])

    def _es_mejor(self, a, b, optimizacion):
        if optimizacion == "minimizar":
            return a < b
        return a > b

    def optimizar(
        self,
        funcion_objetivo,
        optimizacion="minimizar",
        n_iteraciones=250,
        inercia=0.8,
        reduc_inercia=True,
        inercia_max=0.9,
        inercia_min=0.4,
        peso_cognitivo=1,
        peso_social=2,
        parada_temprana=True,
        rondas_parada=5,
        tolerancia_parada=1e-8,
        verbose=False,
    ):
        self.verbose = verbose
        mejor_valor_prev = None
        rondas_sin_mejora = 0

        for particula in self.poblacion:
            valor = particula.evaluar(funcion_objetivo)
            if self._es_mejor(valor, self.mejor_valor_global, optimizacion):
                self.mejor_valor_global = valor
                self.mejor_posicion_global = particula.posicion.copy()

        for iteracion in range(n_iteraciones):
            if reduc_inercia:
                inercia_actual = inercia_max - (inercia_max - inercia_min) * (iteracion / max(1, n_iteraciones - 1))
            else:
                inercia_actual = inercia

            for particula in self.poblacion:
                r1 = np.random.random(self.n_variables)
                r2 = np.random.random(self.n_variables)

                particula.velocidad = (
                    inercia_actual * particula.velocidad
                    + peso_cognitivo * r1 * (particula.mejor_posicion - particula.posicion)
                    + peso_social * r2 * (self.mejor_posicion_global - particula.posicion)
                )

                particula.posicion = particula.posicion + particula.velocidad
                particula.posicion = np.clip(particula.posicion, self.limites_inf, self.limites_sup)
                valor = particula.evaluar(funcion_objetivo)

                if self._es_mejor(valor, particula.mejor_valor, optimizacion):
                    particula.mejor_valor = valor
                    particula.mejor_posicion = particula.posicion.copy()

                if self._es_mejor(valor, self.mejor_valor_global, optimizacion):
                    self.mejor_valor_global = valor
                    self.mejor_posicion_global = particula.posicion.copy()

            self.historico_particulas.append([p.posicion.copy() for p in self.poblacion])
            fila = {
                "iteracion": iteracion,
                "mejor_valor_enjambre": self.mejor_valor_global,
                "mejor_posicion_enjambre": self.mejor_posicion_global.copy(),
            }
            self.resultados_df = pd.concat(
                [self.resultados_df, pd.DataFrame([fila])],
                ignore_index=True,
            )

            if mejor_valor_prev is None:
                mejor_valor_prev = self.mejor_valor_global
            else:
                if abs(mejor_valor_prev - self.mejor_valor_global) <= tolerancia_parada:
                    rondas_sin_mejora += 1
                else:
                    rondas_sin_mejora = 0
                    mejor_valor_prev = self.mejor_valor_global

            if self.verbose:
                print(f"Iteración {iteracion}: mejor = {self.mejor_valor_global}")

            if parada_temprana and rondas_sin_mejora >= rondas_parada:
                if self.verbose:
                    print(f"Parada temprana en iteración {iteracion}.")
                break

        return self


# Contour plot función objetivo
x_0 = np.linspace(start=-10, stop=0, num=100)
x_1 = np.linspace(start=-6.5, stop=0, num=100)
x_0, x_1 = np.meshgrid(x_0, x_1)
z = funcion_objetivo(x_0, x_1)
plt.contour(x_0, x_1, z, 35, cmap='RdGy')


def main():
    enjambre = Enjambre(
        n_particulas=50,
        n_variables=2,
        limites_inf=[-10, -6.5],
        limites_sup=[0, 0],
        verbose=True,
    )

    enjambre.optimizar(
        funcion_objetivo=funcion_objetivo,
        optimizacion="minimizar",
        n_iteraciones=250,
        inercia=0.8,
        reduc_inercia=True,
        inercia_max=0.9,
        inercia_min=0.4,
        peso_cognitivo=1,
        peso_social=2,
        parada_temprana=True,
        rondas_parada=5,
        tolerancia_parada=10 ** -8,
        verbose=False,
    )

    print("Mejor solución encontrada:")
    print(f"Posición: {enjambre.mejor_posicion_global}")
    print(f"Valor: {enjambre.mejor_valor_global}")

    # Evolución de la optimización
    interactive_backend = plt.get_backend().lower() != "agg"

    if not enjambre.resultados_df.empty and interactive_backend:
        try:
            enjambre.resultados_df['mejor_valor_enjambre'].plot()
            plt.show(block=False)
            plt.close()
        except Exception:
            pass

    # Representación evolución partículas gráfico animado
    if px is not None and interactive_backend:
        try:
            def extraer_posicion(particula):
                return particula.posicion

            lista_df_temp = []
            for i in np.arange(len(enjambre.historico_particulas)):
                posiciones = list(map(extraer_posicion, enjambre.historico_particulas[i]))
                df_temp = pd.DataFrame({"iteracion": i, "posicion": posiciones})
                lista_df_temp.append(df_temp)

            df_posiciones = pd.concat(lista_df_temp)
            df_posiciones[['x_0', 'x_1']] = pd.DataFrame(
                df_posiciones["posicion"].values.tolist(),
                index=df_posiciones.index,
            )

            fig = px.scatter(
                df_posiciones,
                x="x_0",
                y="x_1",
                range_x=[-10, 0],
                range_y=[-6.5, 0],
                animation_frame="iteracion",
            )
            fig.show()
        except Exception:
            pass

    if interactive_backend:
        try:
            fig = plt.figure(figsize=(8, 5))
            plt.xlim(-10, 0)
            plt.ylim(-6.5, 0)

            def animate(i):
                fig.clear()
                plt.xlim(-10, 0)
                plt.ylim(-6.5, 0)
                if i < len(enjambre.historico_particulas):
                    posiciones = np.asarray(enjambre.historico_particulas[i])
                    plt.contour(x_0, x_1, z, 35, cmap='RdGy')
                    plt.scatter(posiciones[:, 0], posiciones[:, 1], s=10)
                return []

            anim = animation.FuncAnimation(fig, animate, frames=len(enjambre.historico_particulas), repeat=True, blit=False)
            plt.show()
        except Exception:
            pass


if __name__ == "__main__":
    main()