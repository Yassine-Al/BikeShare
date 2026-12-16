"""Descente scalaire synthétique, sans accès aux données ou au modèle BikeShare."""
import numpy as np


def gradient_demo(learning_rate, iterations, initial=-4.):
    if not np.isfinite(learning_rate) or not 0 < learning_rate <= 1.2 or not isinstance(iterations,int) or not 1 <= iterations <= 80:
        raise ValueError('Invalid synthetic demonstration parameters.')
    parameters, costs = [float(initial)], [float((initial-3)**2)]
    stopped = False
    for _ in range(iterations):
        candidate = parameters[-1]-learning_rate*2*(parameters[-1]-3)
        cost = float((candidate-3)**2)
        if not np.isfinite(cost) or cost > 1e12:
            stopped = True
            break
        parameters.append(float(candidate))
        costs.append(cost)
    return {'parameters':np.array(parameters),'costs':np.array(costs),'stopped_for_growth':stopped,
        'converged':abs(2*(parameters[-1]-3)) <= 1e-6}
