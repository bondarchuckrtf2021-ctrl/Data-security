def scanner(qr):
    """
    Decode a version-1 (21x21) QR code using mask 0 and byte mode, ECC level H.
    qr: list of 21 lists of 21 ints (0 = white, 1 = black)
    returns: decoded ASCII string
    """
    n = len(qr)  # Should be 21

    # Function modules for version 1 (finder areas + separators/format + timing lines)
    def is_function_module(r, c):
        # The 3 finder areas (including separators & format area) occupy 9x9 blocks in corners
        if (r < 9 and c < 9) or (r < 9 and c >= n - 8) or (r >= n - 8 and c < 9):
            return True
        # Timing patterns (row 6 and column 6, 0-based)
        if r == 6 or c == 6:
            return True
        return False

    bits_list = []
    col = n - 1
    upward = True

    # Read columns in pairs from right to left, skipping column 6 (timing)
    while col > 0:
        if col == 6:
            col -= 1  # skip the vertical timing column

        # Row iteration direction toggles each pair
        rows = range(n - 1, -1, -1) if upward else range(n)
        for r in rows:
            for c in (col, col - 1):
                # Safety for invalid index (shouldn't happen in valid 21x21)
                if c < 0 or c >= n:
                    continue
                if is_function_module(r, c):
                    continue
                bit = qr[r][c]
                # Mask 0: if (x+y)%2 == 0 invert the module when reading
                if (r + c) % 2 == 0:
                    bit ^= 1
                bits_list.append(str(bit))
        col -= 2
        upward = not upward

    bits = ''.join(bits_list)

    # For version 1 and this kata we only need the beginning of the stream.
    # First 4 bits: mode (0100 byte mode). Next 8 bits: length.
    # Then length * 8 bits: the payload bytes.
    if len(bits) < 12:
        return ""

    mode = bits[0:4]
    # Ensure we're in byte mode (kata promises it)
    # Parse length (8 bits)
    length = int(bits[4:12], 2)

    start = 12
    end = start + length * 8
    # If not enough bits, truncate gracefully
    payload_bits = bits[start:end]
    message_chars = []
    for i in range(0, len(payload_bits), 8):
        byte = payload_bits[i:i+8]
        if len(byte) < 8:
            break
        message_chars.append(chr(int(byte, 2)))

    return ''.join(message_chars)
