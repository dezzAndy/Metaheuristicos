import numpy as np

def otsu_threshold(image):
    """Calcula el umbral óptimo mediante el método de Otsu."""
    # 1. Calcular histograma y probabilidades
    hist, _ = np.histogram(image.ravel(), bins=256, range=(0, 256))
    total_pixels = image.size
    
    # 2. Inicializar variables
    sum_total = np.sum(np.arange(256) * hist)
    sum_background = 0
    weight_background = 0
    max_variance = 0
    optimal_threshold = 0

    # 3. Iterar sobre todos los umbrales posibles
    for t in range(256):
        weight_background += hist[t]
        weight_foreground = total_pixels - weight_background
        
        if weight_background == 0 or weight_foreground == 0:
            continue
            
        sum_background += t * hist[t]
        mean_background = sum_background / weight_background
        mean_foreground = (sum_total - sum_background) / weight_foreground
        
        # Calcular varianza entre clases
        variance_between = weight_background * weight_foreground * (mean_background - mean_foreground) ** 2
        
        if variance_between > max_variance:
            max_variance = variance_between
            optimal_threshold = t
            
    return optimal_thresholdg