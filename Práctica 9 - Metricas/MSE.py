from numpy import mean, array
def MSE(I1, I2):
    y_true = array(I1)
    y_pred = array(I2)

    return mean((y_true - y_pred) ** 2)