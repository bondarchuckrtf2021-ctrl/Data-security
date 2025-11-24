import sys
import math

def baby_step_giant_step(a, b, mod):

    a %= mod
    b %= mod
    if b == 1:
        return 0  # a^0 == 1 mod mod

    m = int(math.ceil(math.sqrt(mod)))  # step size

    # Store a^j -> j for j in [0, m-1]
    baby = {}
    cur = 1
    for j in range(m):
        if cur not in baby:  # keep smallest j if collisions
            baby[cur] = j
        cur = (cur * a) % mod

    # compute a^{-m} modulo mod (using Fermat's little theorem for inverse)
    am = pow(a, m, mod)
    try:
        inv_am = pow(am, mod - 2, mod)
    except ValueError:
        # fallback - shouldn't happen given prime mod in problem statement
        inv_am = pow(am, -1, mod)

    gamma = b
    for i in range(m + 1):
        if gamma in baby:
            x = i * m + baby[gamma]
            return x
        gamma = (gamma * inv_am) % mod

    return None

def main():
    data = sys.stdin.read().strip().split()
    if len(data) < 3:
        print("Input error", file=sys.stderr)
        return
    G, H, Q = map(int, data[:3])
    x = baby_step_giant_step(G, H, Q)
    if x is None:
        # Problem statement implies solution exists; but print something if not
        print("No solution")
    else:
        print(x)

if __name__ == "__main__":
    main()
