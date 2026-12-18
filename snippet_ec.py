# Toy Bitcoin-style key pair on y^2 = x^3 + 7 over a 17-element field
P, G = 17, (15, 13)                # field prime and generator point

def add(A, B):                     # elliptic curve point addition
    if A is None: return B
    if B is None: return A
    if A[0] == B[0] and (A[1] + B[1]) % P == 0: return None
    s = (3 * A[0] ** 2 * pow(2 * A[1], -1, P) if A == B
         else (B[1] - A[1]) * pow(B[0] - A[0], -1, P)) % P
    x = (s * s - A[0] - B[0]) % P
    return (x, (s * (A[0] - x) - A[1]) % P)

def mul(k, A):                     # public key Q = kG
    R = None
    for _ in range(k): R = add(R, A)
    return R

k = 11                             # private key (real keys: 256 bits)
Q = mul(k, G)                      # public key, visible once coins are spent
k_hat = next(j for j in range(1, 18) if mul(j, G) == Q)   # the attack
print("public key:", Q, "| recovered private key:", k_hat)
