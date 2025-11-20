def caesar_shift_encode(message, n):
    result = ""
    for i, c in enumerate(message):
        shift = (ord(c) - ord('A') + n + i) % 26
        result += chr(shift + ord('A'))
    return result

def caesar_shift_decode(message, n):
    result = ""
    for i, c in enumerate(message):
        shift = (ord(c) - ord('A') - (n + i)) % 26
        result += chr(shift + ord('A'))
    return result

def apply_rotor(message, rotor):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return ''.join(rotor[alphabet.index(c)] for c in message)

def apply_rotor_reverse(message, rotor):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return ''.join(alphabet[rotor.index(c)] for c in message)


def enigma(encode_or_decode, n, rotor1, rotor2, rotor3, message):
    if encode_or_decode == "ENCODE":
        # Step 1 – Caesar shift
        step1 = caesar_shift_encode(message, n)
        # Step 2 – Rotors
        step2 = apply_rotor(step1, rotor1)
        step3 = apply_rotor(step2, rotor2)
        step4 = apply_rotor(step3, rotor3)
        return step4

    elif encode_or_decode == "DECODE":
        # Reverse order for decoding
        step1 = apply_rotor_reverse(message, rotor3)
        step2 = apply_rotor_reverse(step1, rotor2)
        step3 = apply_rotor_reverse(step2, rotor1)
        step4 = caesar_shift_decode(step3, n)
        return step4

    else:
        return "Invalid operation"

# ------------------------------
# Input example
# ------------------------------
encode_or_decode = input().strip()
n = int(input().strip())
rotor1 = input().strip()
rotor2 = input().strip()
rotor3 = input().strip()
message = input().strip()

print(enigma(encode_or_decode, n, rotor1, rotor2, rotor3, message))
