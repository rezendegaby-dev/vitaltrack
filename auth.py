import hashlib
import database as db


def hash_password(password: str) -> str:
    salt = "vitaltrack_salt_2024"
    return hashlib.sha256(f"{salt}{password}".encode()).hexdigest()


def register(username, email, password, height_cm,
             age=25, sex="No especificado", activity_level="Sedentario",
             diet_pref="Sin preferencia", target_weight=None, target_weeks=12):
    if db.get_user_by_username(username):
        return False, "El nombre de usuario ya está en uso."
    if db.get_user_by_email(email):
        return False, "El email ya está registrado."
    if len(username) < 3:
        return False, "El usuario debe tener al menos 3 caracteres."

    password_hash = hash_password(password)
    db.create_user(username, email, password_hash, height_cm,
                   age, sex, activity_level, diet_pref, target_weight, target_weeks)
    return True, f"¡Cuenta creada exitosamente para {username}!"


def login(username, password):
    user = db.get_user_by_username(username)
    if not user:
        return None
    if user["password_hash"] == hash_password(password):
        return user
    return None
