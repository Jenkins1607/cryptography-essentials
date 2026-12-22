"""
n = q*(q*k + 1), k in N => 
n = k*q^2 + q

k*q^2 + q - n = 0

D = 1^2 - 4*k*(-n) = 1 + 4kn
q = ( -1 +- sqrt(D) )/2k 
"""
import math

def hack_q(n: int, k: int) -> int:
    """Находит q из уравнения n = q * (k * q + 1)."""
    D = 1 + 4 * k * n
    sqrt_D = math.isqrt(D)

    q = (sqrt_D - 1) // (2 * k)
    
    return q

q_secret = 150_12341241078
n = q_secret * (2 * q_secret + 1)

print("Найденное q:", hack_q(n, k=2))