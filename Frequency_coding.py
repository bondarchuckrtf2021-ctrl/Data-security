import string
from collections import Counter

# Most common English words to validate shift results
COMMON_WORDS = ["the", "and", "to", "of", "you", "that", "have", "for", "with", "not", "this", "but", "can"]

def decode_with_shift(text, shift):
    result = []
    for ch in text:
        if ch.isalpha():
            base = ord('A') if ch.isupper() else ord('a')
            result.append(chr((ord(ch) - base - shift) % 26 + base))
        else:
            result.append(ch)
    return "".join(result)

def score_english(text):
    text_lower = text.lower()
    score = 0
    for word in COMMON_WORDS:
        score += text_lower.count(word)  # More English words = better
    return score

def find_best_shift(text):
    best_score = -1
    best_shift = 0
    best_message = text

    for shift in range(26):  # Try all shifts
        decoded = decode_with_shift(text, shift)
        score = score_english(decoded)
        if score > best_score:
            best_score = score
            best_shift = shift
            best_message = decoded

    return best_message

# Main program:
cipher_text = input()
decoded = find_best_shift(cipher_text)
print(decoded)
