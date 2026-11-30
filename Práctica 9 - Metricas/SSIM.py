from numpy import mean, cov, var
def MSE(I1, I2):
    mu1 = mean(I1)
    mu2 = mean(I2)
    sigma1 = var(I1)
    sigma2 = var(I2)
    sigma12 = cov(I1, I2)
    sigma12 = sigma12(1,2)

    L = 255
    C1 = (0.01 * L) ** 2
    C2 = (0.03 * L) ** 2

    val = ((2 * mu1*mu2 + C1) * (2*sigma12 + C2)) / ((mu1 ** 2 + mu2 ** 2 + C1) * (sigma1 + sigma2 + C2))