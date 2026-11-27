import bcrypt
import streamlit as st

from db.seguridad_dao import get_user_by_username, get_user_roles

ROLE_ADMIN = "Administrador"
ROLE_READONLY = "Consulta"


def authenticate(username: str, password: str) -> dict | None:
    """Authenticate credentials; never put the password in session state."""
    clean_username = (username or "").strip()
    if not clean_username or not password:
        return None

    user = get_user_by_username(clean_username)
    if not user or not bool(user["activo"]):
        return None

    stored_hash = user["passwordHash"]
    if isinstance(stored_hash, str):
        stored_hash = stored_hash.encode("utf-8")

    try:
        valid = bcrypt.checkpw(password.encode("utf-8"), stored_hash)
    except (ValueError, TypeError):
        return None

    if not valid:
        return None

    roles = get_user_roles(int(user["idUsuario"]))
    if not roles:
        return None

    return {
        "idUsuario": int(user["idUsuario"]),
        "idTrabajador": int(user["idTrabajador"]),
        "nombreUsuario": user["nombreUsuario"],
        "roles": roles,
    }


def is_admin() -> bool:
    session_user = st.session_state.get("auth_user")
    return bool(session_user and ROLE_ADMIN in session_user.get("roles", []))


def require_admin() -> None:
    """Server-side authorization guard for every write operation."""
    if not is_admin():
        raise PermissionError("No tienes permisos para realizar esta operación.")


def logout() -> None:
    st.session_state.pop("auth_user", None)
