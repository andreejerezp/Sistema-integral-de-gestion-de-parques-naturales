from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from .connection import engine


def get_user_by_username(username: str) -> dict | None:
    query = text("""
        SELECT u.idUsuario, u.idTrabajador, u.nombreUsuario,
               u.passwordHash, u.activo
        FROM USUARIO AS u
        WHERE u.nombreUsuario = :username
        LIMIT 1
    """)
    with engine.connect() as conn:
        row = conn.execute(query, {"username": username}).mappings().first()
    return dict(row) if row else None


def get_user_roles(user_id: int) -> list[str]:
    query = text("""
        SELECT ra.nombreRol
        FROM USUARIO_ROL AS ur
        INNER JOIN ROL_ACCESO AS ra
            ON ra.idRolAcceso = ur.idRolAcceso
        WHERE ur.idUsuario = :user_id
        ORDER BY ra.nombreRol
    """)
    with engine.connect() as conn:
        rows = conn.execute(query, {"user_id": user_id}).scalars().all()
    return list(rows)


def list_workers_without_user() -> list[dict]:
    query = text("""
        SELECT t.idTrabajador, t.nombre
        FROM TRABAJADOR AS t
        LEFT JOIN USUARIO AS u ON u.idTrabajador = t.idTrabajador
        WHERE u.idUsuario IS NULL
        ORDER BY t.nombre, t.idTrabajador
    """)
    with engine.connect() as conn:
        rows = conn.execute(query).mappings().all()
    return [dict(row) for row in rows]


def list_access_roles() -> list[str]:
    query = text("SELECT nombreRol FROM ROL_ACCESO ORDER BY nombreRol")
    with engine.connect() as conn:
        return list(conn.execute(query).scalars().all())


def create_user_with_role(worker_id: int, username: str, password_hash: str, role_name: str) -> int:
    try:
        with engine.begin() as conn:
            role_id = conn.execute(
                text("SELECT idRolAcceso FROM ROL_ACCESO WHERE nombreRol = :role"),
                {"role": role_name},
            ).scalar_one_or_none()
            if role_id is None:
                raise ValueError(f"No existe el rol de acceso '{role_name}'.")
            result = conn.execute(
                text("""
                    INSERT INTO USUARIO (idTrabajador, nombreUsuario, passwordHash, activo)
                    VALUES (:worker_id, :username, :password_hash, 1)
                """),
                {
                    "worker_id": worker_id,
                    "username": username,
                    "password_hash": password_hash,
                },
            )
            user_id = int(result.lastrowid)
            conn.execute(
                text("""
                    INSERT INTO USUARIO_ROL (idUsuario, idRolAcceso)
                    VALUES (:user_id, :role_id)
                """),
                {"user_id": user_id, "role_id": role_id},
            )
            return user_id
    except IntegrityError as exc:
        raise ValueError(
            "No se pudo crear la cuenta. Verifica que el trabajador no tenga otra cuenta "
            "y que el nombre de usuario no esté ocupado."
        ) from exc
