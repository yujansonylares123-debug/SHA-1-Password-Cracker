import hashlib

# Caches sencillitas para no leer los archivos muchas veces
_passwords_cache = None
_salts_cache = None


def _load_passwords():
    global _passwords_cache
    if _passwords_cache is None:
        with open("top-10000-passwords.txt", "r", encoding="utf-8") as f:
            _passwords_cache = [line.strip() for line in f if line.strip()]
    return _passwords_cache


def _load_salts():
    global _salts_cache
    if _salts_cache is None:
        with open("known-salts.txt", "r", encoding="utf-8") as f:
            _salts_cache = [line.strip() for line in f if line.strip()]
    return _salts_cache


def crack_sha1_hash(hash, use_salts=False):
    """
    Intenta encontrar la contraseña original a partir de su hash SHA-1.

    - hash: string con el hash SHA-1 en hex (ej: '5baa61e4...').
    - use_salts: si es True, combina cada contraseña con todos los salts
      (salt+password y password+salt) antes de hashearla.

    Devuelve:
    - La contraseña en texto plano si se encuentra.
    - "PASSWORD NOT IN DATABASE" si no se encuentra.
    """
    target_hash = hash.lower()
    passwords = _load_passwords()

    # Caso sin salts
    if not use_salts:
        for password in passwords:
            candidate_hash = hashlib.sha1(password.encode("utf-8")).hexdigest()
            if candidate_hash == target_hash:
                return password

        return "PASSWORD NOT IN DATABASE"

    # Caso con salts
    salts = _load_salts()

    for password in passwords:
        pw_bytes = password.encode("utf-8")
        for salt in salts:
            salt_bytes = salt.encode("utf-8")

            # salt + password
            cand1 = hashlib.sha1(salt_bytes + pw_bytes).hexdigest()
            if cand1 == target_hash:
                return password

            # password + salt
            cand2 = hashlib.sha1(pw_bytes + salt_bytes).hexdigest()
            if cand2 == target_hash:
                return password

    return "PASSWORD NOT IN DATABASE"
