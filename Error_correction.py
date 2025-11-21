# Good Luck!

def encode(text):
    result = []
    for char in text:
        # ASCII ➜ 8-bit binary
        binary = format(ord(char), '08b')
        # triple every bit
        tripled = ''.join(bit * 3 for bit in binary)
        result.append(tripled)
    return ''.join(result)

def decode(binary_string):
    # Split into groups of 3 bits
    triples = [binary_string[i:i+3] for i in range(0, len(binary_string), 3)]
    
    # correct bit errors – take majority vote
    corrected_bits = [
        '1' if triple.count('1') > triple.count('0') else '0'
        for triple in triples
    ]

    # Join corrected bits into a bitstring
    bits = ''.join(corrected_bits)

    # Split into bytes (8 bits)
    bytes_ = [bits[i:i+8] for i in range(0, len(bits), 8)]

    # convert to characters
    decoded_text = ''.join(chr(int(byte, 2)) for byte in bytes_)
    return decoded_text