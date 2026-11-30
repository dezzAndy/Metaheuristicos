import numpy as np

def 

def evaluateF(X, F_index):
    # Asegurarnos de que X sea un arreglo de NumPy
    X = np.asarray(X)
    
    # MATLAB trata los vectores automáticamente como matrices 1xN. 
    # En Python, si X es un vector individual (1D), lo convertimos a 2D (1 fila).
    if X.ndim == 1:
        X = X.reshape(1, -1)
        is_single_agent = True
    else:
        is_single_agent = False
        
    N, dim = X.shape
    fitness = np.zeros(N)
    
    for i in range(N):
        # L es la posición del agente número 'i'
        L = X[i, :]
        
        # Cálculo de la función objetivo para el agente número 'i'
        # (Asume que test_functions está definida en otro lugar)
        fitness[i] = test_functions(L, F_index, dim)
        
    # Si evaluamos un solo agente, regresamos el valor escalar en lugar de un arreglo de tamaño 1
    if is_single_agent:
        return fitness[0]
        
    return fitness

def ABC(F_index, Np, MaxGeneration, dim):
    # 1. Definición de la función objetivo y límites (Debe estar definida externamente)
    low, up, dim = test_functions_range(F_index, dim)
    
    # 2. Configuración de parámetros del algoritmo ABC
    N_Obs = Np                           # Número de Abejas Observadoras
    a = 1.0                              # Coeficiente de Aceleración (Límite Superior)
    limit = round(0.6 * Np * dim)        # No. de intentos (Criterio de Abandono)
    trial = np.zeros(Np)                 # Inicializar contador de intentos
    
    # 3. Inicialización de la población inicial de soluciones
    X = initialization(dim, Np, up, low)
    fitness = evaluateF(X, F_index)      # Evaluar costo de la función (espera recibir toda la matriz X)
    
    # 4. Almacenar en memoria la mejor solución actual
    minFitness = np.min(fitness)
    indexMin = np.argmin(fitness)
    bestX = X[indexMin, :].copy()
    
    bestFitness = np.zeros(MaxGeneration + 1)
    bestFitness[0] = minFitness
    
    # 5. Evaluar la calidad de las fuentes de alimento
    F = EvaluarCalidad(fitness, fitness)
    
    # 6. Inicio del proceso iterativo del algoritmo ABC
    for it in range(MaxGeneration):
        
        # --- 1. Abejas Empleadas ---
        for i in range(Np):
            # Seleccionar aleatoriamente una solución 'r' (diferente a 'i')
            j = [idx for idx in range(Np) if idx != i]
            r = np.random.choice(j)
            
            # Definir Coeficiente de Aceleración (Distribución uniforme entre -1 y 1)
            phi = a * np.random.uniform(-1, 1, dim)
            
            # Definir la nueva posición de la Abeja Obrera
            v_i = X[i, :] + phi * (X[i, :] - X[r, :])
            
            # Evaluar el fitness de la nueva solución candidata
            f_vi = evaluateF(v_i, F_index) 
            
            # Evaluar la calidad de la nueva fuente de alimento
            F_vi = EvaluarCalidad(f_vi, fitness)
            
            # Comparar fuentes de alimento
            if F_vi >= F[i]:
                X[i, :] = v_i
                fitness[i] = f_vi
                F[i] = F_vi
                trial[i] = 0
            else:
                trial[i] += 1
                
        # --- 2. Abejas Observadoras ---
        # Calcular Probabilidades de selección
        P = F / np.sum(F)
        
        for m in range(N_Obs):
            # Seleccionar una fuente de alimento (Selección por Ruleta)
            C = np.cumsum(P)
            valid_indices = np.where(np.random.rand() <= C)[0]
            
            # Escudo por si la ruleta falla por redondeos de coma flotante o si sum(F)==0
            if len(valid_indices) == 0:
                i = np.random.randint(Np)
            else:
                i = valid_indices[0]
                
            # Seleccionar aleatoriamente una solución 'r' (diferente a 'i')
            j = [idx for idx in range(Np) if idx != i]
            r = np.random.choice(j)
            
            # Definir Coeficiente de Aceleración
            phi = a * np.random.uniform(-1, 1, dim)
            
            # Definir la nueva posición de la Abeja Observadora
            v_i = X[i, :] + phi * (X[i, :] - X[r, :])
            
            # CORRECCIÓN 1: Faltaba evaluar la nueva posición
            f_vi = evaluateF(v_i, F_index)
            
            # Evaluar la calidad de la nueva fuente de alimento
            F_vi = EvaluarCalidad(f_vi, fitness)
            
            # Comparar fuentes de alimento
            if F_vi >= F[i]:
                X[i, :] = v_i
                fitness[i] = f_vi
                F[i] = F_vi
                trial[i] = 0
            else:
                trial[i] += 1
                
        # --- 3. Abejas Exploradoras ---
        for i in range(Np):
            if trial[i] >= limit:
                # Se genera una nueva solución inicial (asumiendo que initialization devuelve matriz, sacamos el 1er elemento)
                X[i, :] = initialization(dim, 1, up, low)[0]
                
                # CORRECCIÓN 2: Evaluar la nueva posición X[i,:], no la vieja v_i
                fitness[i] = evaluateF(X[i, :], F_index)
                
                # Evaluar calidad de la nueva fuente de alimento
                F[i] = EvaluarCalidad(fitness[i], fitness)
                
                # Reiniciar contador de intentos
                trial[i] = 0
                
        # --- Verificar límites ---
        X = findrange(X, low, up)
        fitness = evaluateF(X, F_index)
        F = EvaluarCalidad(fitness, fitness)
        
        # --- Registro de la mejor solución global ---
        minFitness = np.min(fitness)
        indexMin = np.argmin(fitness)
        
        if minFitness < bestFitness[it]:
            bestX = X[indexMin, :].copy()
            bestFitness[it + 1] = minFitness
        else:
            bestFitness[it + 1] = bestFitness[it]
            
    return bestX, bestFitness

def EvaluarCalidad(f, fitness):
    """
    CORRECCIÓN 3: Prevenir división por cero si toda la población tiene el mismo fitness
    """
    # np.asarray asegura que funcione tanto para números individuales (f_vi) como para arreglos
    f = np.asarray(f)
    max_f = np.max(fitness)
    min_f = np.min(fitness)
    
    if max_f == min_f:
        return np.ones_like(f, dtype=float) # Todas las fuentes tienen la misma calidad si convergen
    else:
        return (f - max_f) / (min_f - max_f)