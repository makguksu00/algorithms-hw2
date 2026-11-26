ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode(number):
    if type(number) is not int:
        raise TypeError("정수를 입력하세요.")
    if number < 0:
        raise ValueError("0 이상의 정수를 입력하세요.")
    if number == 0:
        return ALPHABET[0]
    digits = []
    while number:
        number, digit = divmod(number, len(ALPHABET))
        digits.append(ALPHABET[digit])
    return "".join(reversed(digits))


def decode(code):
    if not code:
        raise ValueError("코드가 비어 있습니다.")
    number = 0
    for character in code:
        number = number * len(ALPHABET) + ALPHABET.index(character)
    return number
