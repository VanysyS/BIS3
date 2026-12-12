import random
import os
import struct

# Перетворює рядок '123' у масив [3, 2, 1]
def to_bigint(s):
    return [int(char) for char in reversed(str(s))]


# Перетворює масив [3, 2, 1] назад у рядок '123'
def to_string(bigint):
    # Якщо число вийшло пустим або з нулів на кінці
    while len(bigint) > 1 and bigint[-1] == 0:
        bigint.pop()

    result = ""

    # Проходимо по масиву з кінця до початку (від старших розрядів до молодших), перший -1, щоб дійти до 0-го індексу
    # другий -1 для того, щоб цикл рухався назад
    for i in range(len(bigint) - 1, -1, -1):
        # Цифра перетворюється в текст та додається в резалт
        result += str(bigint[i])

    return result


# Додавання
def add_bigints(a, b):
    result = []
    carry = 0
    max_len = max(len(a), len(b))

    for i in range(max_len):
        digit_a = a[i] if i < len(a) else 0
        digit_b = b[i] if i < len(b) else 0

        total = digit_a + digit_b + carry
        result.append(total % 10)
        carry = total // 10

    if carry > 0:
        result.append(carry)

    return result

print(f"Додавання:", to_string(add_bigints(to_bigint("1248"), to_bigint("3569"))))

# Множення
def multiply_bigints(a, b):
    # Якщо одне з чисел нуль, результат одразу нуль
    if (len(a) == 1 and a[0] == 0) or (len(b) == 1 and b[0] == 0):
        return [0]

    result = [0] * (len(a) + len(b))

    for i in range(len(a)):
        carry = 0

        for j in range(len(b)):
            total = result[i + j] + (a[i] * b[j]) + carry
            result[i + j] = total % 10
            carry = total // 10

        if carry > 0:
            result[i + len(b)] += carry

    while len(result) > 1 and result[-1] == 0:
        result.pop()

    return result

print(f"Множення:", to_string(multiply_bigints(to_bigint("623"), to_bigint("144"))))

# Зведення в квадрат
def square_bigint(a):
    return multiply_bigints(a, a)
print(f"Квадрат:", to_string(square_bigint(to_bigint("235554"))))

# Порівняння
# Повертає: 1 якщо a > b, -1 якщо a < b, 0 якщо a == b
def compare_bigints(a, b):
    # Якщо різна кількість цифр, більше те, де їх більше
    if len(a) != len(b):
        return 1 if len(a) > len(b) else -1

    for i in range(len(a) - 1, -1, -1):
        if a[i] != b[i]:
            return 1 if a[i] > b[i] else -1
    return 0

print(f"Порівняння:", compare_bigints(to_bigint("1440"), to_bigint("1080")))

# Віднімання
# Передбачається, що a >= b
def subtract_bigints(a, b):
    result = []
    borrow = 0

    for i in range(len(a)):
        digit_b = b[i] if i < len(b) else 0
        diff = a[i] - digit_b - borrow

        if diff < 0:
            diff += 10
            borrow = 1
        else:
            borrow = 0

        result.append(diff)

    while len(result) > 1 and result[-1] == 0:
        result.pop()

    return result

print(f"Віднімання:", to_string(subtract_bigints(to_bigint("1000"), to_bigint("110"))))

# Знаходження залишку
def mod_bigints(a, b):
    if compare_bigints(a, b) < 0:
        return a.copy()

    remainder = [0]

    for i in range(len(a) - 1, -1, -1):
        # Якщо залишок складається лише з одного нуля, прибираємо його перед зносом цифри
        if len(remainder) == 1 and remainder[0] == 0:
            remainder = []

        remainder.insert(0, a[i])

        # Видаляємо нулі в старших розрядах, якщо вони з'явилися
        while len(remainder) > 1 and remainder[-1] == 0:
            remainder.pop()

        # Поки залишок >= дільнику, віднімаємо дільник
        while compare_bigints(remainder, b) >= 0:
            remainder = subtract_bigints(remainder, b)

    return remainder

print(f"Залишок:", to_string(mod_bigints(to_bigint("663"), to_bigint("220"))))

# Перевірка на непарність
def is_odd(a):
    return a[0] % 2 == 1

# Перевірка на 0
def is_zero(a):
    return len(a) == 1 and a[0] == 0

# Цілочисельне ділення на 2
def divide_by_2(a):
    result = [0] * len(a)
    rem = 0

    for i in range(len(a) - 1, -1, -1):
        val = a[i] + rem * 10
        result[i] = val // 2
        rem = val % 2

    while len(result) > 1 and result[-1] == 0:
        result.pop()

    return result

# Швидке дискретне потенціювання
def fast_mod_exp(base, exp, mod):
    # Результат починається з 1
    result = [1]

    # Спочатку беремо залишок від самої бази, щоб не тягнути величезне число
    base = mod_bigints(base, mod)

    # Поки показник степеня > 0
    while not is_zero(exp):

        # Якщо поточний показник непарний (останній біт = 1)
        if is_odd(exp):
            result = multiply_bigints(result, base)
            result = mod_bigints(result, mod)

        # Ділимо показник на 2
        exp = divide_by_2(exp)

        # Якщо показник ще не нуль, зводимо базу у квадрат для наступного кроку
        if not is_zero(exp):
            base = square_bigint(base)
            base = mod_bigints(base, mod)

    return result

# Обгортка для зручного виклику
def fast_mod_exp_int(base_int, exp_int, mod_int):
    res_big = fast_mod_exp(to_bigint(base_int), to_bigint(exp_int), to_bigint(mod_int))
    return int(to_string(res_big))

# Тест Ферма на простоту з k ітераціями.
def fermat_primality_test(n, k=10):
    if n <= 1: return False
    if n <= 3: return True
    if n % 2 == 0: return False

    n_big = to_bigint(str(n))
    n_minus_1_big = to_bigint(str(n - 1))
    one_big = [1]

    for _ in range(k):
        a = random.randint(2, n - 2)
        a_big = to_bigint(str(a))

        # ШДП
        res_big = fast_mod_exp(a_big, n_minus_1_big, n_big)

        # compare_bigints повертає 0, якщо масиви рівні
        if compare_bigints(res_big, one_big) != 0:
            return False

    return True

# Генерує випадкове просте число заданої довжини у десяткових знаках.
def generate_large_prime(digits=50):
    lower_bound = 10 ** (digits - 1)
    upper_bound = 10 ** digits - 1

    while True:
        # Генеруємо випадкове непарне число
        number = random.randint(lower_bound, upper_bound)
        if number % 2 == 0:
            number += 1

        if fermat_primality_test(number, k=20):
            return number

# Алгоритм Евкліда повертає (НСД, x, y) такі, що ax + by = НСД(a, b)
def extended_gcd(a, b):
    if a == 0:
        return b, 0, 1
    gcd, x1, y1 = extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd, x, y

# Знаходить закриту експоненту
def mod_inverse(e, phi):
    gcd, x, _ = extended_gcd(e, phi)
    if gcd != 1:
        raise ValueError("Оберненого елемента не існує (e та phi не взаємно прості).")
    return x % phi

# Генерує відкритий та закритий ключі RSA заданої довжини.
def generate_rsa_keys(key_digits):
    # Розділяємо загальну довжину модуля n між простими числами p та q
    p_digits = key_digits // 2
    q_digits = key_digits - p_digits

    # Мінімальний поріг для коректної роботи з байтами (n має бути > 255)
    p_digits = max(2, p_digits)
    q_digits = max(2, q_digits)

    print(f"\n[1/3] Генерація простого числа p ({p_digits} знаків)...")
    p = generate_large_prime(p_digits)

    print(f"[2/3] Генерація простого числа q ({q_digits} знаків)...")
    q = generate_large_prime(q_digits)
    while q == p:
        q = generate_large_prime(q_digits)

    n = p * q
    phi = (p - 1) * (q - 1)
    e = 65537
    # Якщо раптом phi ділиться на 65537 (або n занадто мале), підбираємо інше непарне e
    while extended_gcd(e, phi)[0] != 1:
        e = random.randrange(3, phi, 2)

    print("[3/3] Обчислення закритої експоненти d за розширеним алгоритмом Евкліда...")
    d = mod_inverse(e, phi)

    public_key = (e, n)
    private_key = (d, n)
    return public_key, private_key

def get_block_sizes(n: int) -> tuple[int, int, int]:
    """
    Повертає:
      L     — безпечний розмір вхідного блока у бітах (гарантує m < n),
      k_in  — розмір вхідного блока у байтах,
      k_out — розмір зашифрованого блока у байтах.
    """
    l_mod = n.bit_length()
    L = l_mod - 1
    k_in = L // 8
    if k_in < 1:
        raise ValueError(f"Модуль n={n} занадто малий (потрібно n >= 256, тобто L >= 8 біт).")
    k_out = (l_mod + 7) // 8
    return L, k_in, k_out


def rsa_encrypt_file_blocks(in_path: str, out_path: str, public_key: tuple[int, int]) -> None:
    e, n = public_key
    L, k_in, k_out = get_block_sizes(n)

    with open(in_path, "rb") as f:
        data = f.read()

    orig_len = len(data)
    # Записуємо у заголовок точну довжину вихідного файлу (8 байтів, big-endian)
    out_buffer = bytearray(struct.pack(">Q", orig_len))

    for i in range(0, orig_len, k_in):
        chunk = data[i:i + k_in]
        # Доповнюємо останній блок нулями праворуч до k_in байтів
        if len(chunk) < k_in:
            chunk = chunk + b"\x00" * (k_in - len(chunk))

        m = int.from_bytes(chunk, "big")
        c = fast_mod_exp_int(m, e, n)
        out_buffer.extend(c.to_bytes(k_out, "big"))

    with open(out_path, "wb") as f:
        f.write(out_buffer)


def rsa_decrypt_file_blocks(in_path: str, out_path: str, private_key: tuple[int, int]) -> None:
    d, n = private_key
    L, k_in, k_out = get_block_sizes(n)

    with open(in_path, "rb") as f:
        raw = f.read()

    if len(raw) < 8:
        raise ValueError("Пошкоджений зашифрований файл: відсутній заголовок довжини.")

    (orig_len,) = struct.unpack(">Q", raw[:8])
    ciphertext = raw[8:]

    if len(ciphertext) % k_out != 0:
        raise ValueError("Розмір шифротексту не кратний розміру блока k_out.")

    decrypted_bytes = bytearray()
    for i in range(0, len(ciphertext), k_out):
        c_bytes = ciphertext[i:i + k_out]
        c = int.from_bytes(c_bytes, "big")
        m = fast_mod_exp_int(c, d, n)
        decrypted_bytes.extend(m.to_bytes(k_in, "big"))

    # Відрізаємо зайві нулі останнього блока за збереженою довжиною
    with open(out_path, "wb") as f:
        f.write(decrypted_bytes[:orig_len])

if __name__ == "__main__":
    print("=== КРИПТОСИСТЕМА RSA ===")
    while True:
        try:
            key_len = int(input("Введіть довжину бази ключа n (кількість десяткових знаків, напр. 16 або 20): "))
            if key_len < 4:
                print("Для коректного шифрування байтів довжина бази має бути не менше 4 знаків.")
                continue
            break
        except ValueError:
            print("Будь ласка, введіть ціле число.")

    # Генерація та виведення ключів
    pub_key, priv_key = generate_rsa_keys(key_len)

    print("\n" + "=" * 50)
    print("ЗГЕНЕРОВАНІ КЛЮЧІ RSA:")
    print(f"Відкритий ключ (e, n):\n  e = {pub_key[0]}\n  n = {pub_key[1]}")
    print(f"\nЗакритий ключ (d, n):\n  d = {priv_key[0]}\n  n = {priv_key[1]}")
    print("=" * 50 + "\n")

    # Запит імен файлів
    src_file = input("Введіть ім'я вихідного файлу для шифрування (наприклад, input.txt): ").strip()
    if not os.path.exists(src_file):
        # Автоматично створюємо файл
        sample_text = "Тестове повідомлення для перевірки алгоритму."
        with open(src_file, "w", encoding="utf-8") as f:
            f.write(sample_text)
        print(f"Файл '{src_file}' не знайдено, створено автоматично з тестовим текстом.")

    enc_file = input("Введіть ім'я файлу для запису зашифрованої інформації (наприклад, encrypted.txt): ").strip()
    dec_file = input("Введіть ім'я файлу для розшифрованого тексту (наприклад, decrypted.txt): ").strip()

    # Шифрування
    print(f"\nШифрування файлу '{src_file}' -> '{enc_file}'...")
    rsa_encrypt_file_blocks(src_file, enc_file, pub_key)
    print("Шифрування завершено успішно.")

    # Розшифрування
    print(f"Розшифрування файлу '{enc_file}' -> '{dec_file}'...")
    rsa_decrypt_file_blocks(enc_file, dec_file, priv_key)
    print("Розшифрування завершено успішно.")

    # Перевірка достовірності результатів
    with open(src_file, "rb") as f1, open(dec_file, "rb") as f2:
        original_content = f1.read()
        decrypted_content = f2.read()

    print("\n=== ПЕРЕВІРКА ДОСТОВІРНОСТІ ===")
    if original_content == decrypted_content:
        print("[Успіх] Вміст розшифрованого файлу повністю збігається з вихідним!")
        print(f"Текст повідомлення: {decrypted_content.decode('utf-8', errors='replace')}")
    else:
        print("[Помилка] Файли відрізняються!")