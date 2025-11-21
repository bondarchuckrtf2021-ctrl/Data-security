m1 = input().strip()
m2 = input().strip()
m3 = input().strip()

# Convert hex to bytes
b1 = bytes.fromhex(m1)
b2 = bytes.fromhex(m2)
b3 = bytes.fromhex(m3)

# XOR all three byte sequences
clear = bytes(a ^ b ^ c for a, b, c in zip(b1, b2, b3))

# Convert to ASCII text and print
print(clear.decode('ascii'))
