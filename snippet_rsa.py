# Toy RSA: the private key falls out once n is factored
p, q = 61, 53                      # secret primes (real keys: 1,024 bits each)
n, e = p * q, 17                   # public key (n, e)
d = pow(e, -1, (p - 1) * (q - 1))  # private exponent
m = 1234                           # message, for example a payment order
c = pow(m, e, n)                   # encrypt: c = m^e mod n
assert pow(c, d, n) == m           # owner decrypts with d

# Attacker sees only (n, e, c). Trial division stands in for Shor's algorithm
f = next(k for k in range(2, n) if n % k == 0)
d_hat = pow(e, -1, (f - 1) * (n // f - 1))
print("factors:", f, n // f, "| recovered key:", d_hat, "| plaintext:", pow(c, d_hat, n))
