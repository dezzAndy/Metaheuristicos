from numpy import mean
import math
def PSNR(RMSE):
    return 20 * math.log10(255.0 / RMSE)