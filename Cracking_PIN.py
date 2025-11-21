import hashlib

def crack(h):
    # Try all 5-digit combinations from 00000 to 99999
    for i in range(100000):
        pin = f"{i:05d}"  # Format number to always be 5 digits (e.g., 00007)
        # Hash the candidate PIN
        if hashlib.md5(pin.encode()).hexdigest() == h:
            return pin
    return None  # In case no match is found