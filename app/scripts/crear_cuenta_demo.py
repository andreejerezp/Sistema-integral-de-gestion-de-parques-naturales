from getpass import getpass

import bcrypt

from db.seguridad_dao import (
    create_user_with_role,
    list_access_roles,
    list_workers_without_user,
)


def main() -> None:
    print("=== Crear cuenta de demostración — Parques Naturales ===")
    workers = list_workers_without_user()
    if not workers:
        print("No hay trabajadores disponibles sin cuenta de usuario.")
        return

    print("\nTrabajadores disponibles:")
    for worker in workers:
        print(f"  {worker['idTrabajador']}: {worker['nombre']}")

    try:
        worker_id = int(input("\nID del trabajador: ").strip())
    except ValueError:
        print("El ID debe ser un número.")
        return

    if worker_id not in {int(w["idTrabajador"]) for w in workers}:
        print("El trabajador seleccionado no está disponible.")
        return

    username = input("Nombre de usuario: ").strip()
    if not username:
        print("El nombre de usuario es obligatorio.")
        return

    roles = list_access_roles()
    if not roles:
        print("No hay roles de acceso. Ejecuta primero sql/03_autenticacion.sql.")
        return

    print("\nRoles disponibles:")
    for role in roles:
        print(f"  - {role}")
    role_name = input("Rol que se asignará: ").strip()
    if role_name not in roles:
        print("El rol indicado no existe.")
        return

    password = getpass("Contraseña: ")
    confirmation = getpass("Repite la contraseña: ")
    if len(password) < 10:
        print("Usa una contraseña de al menos 10 caracteres.")
        return
    if password != confirmation:
        print("Las contraseñas no coinciden.")
        return

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt(rounds=12),
    ).decode("utf-8")

    try:
        user_id = create_user_with_role(
            worker_id=worker_id,
            username=username,
            password_hash=password_hash,
            role_name=role_name,
        )
        print(f"Cuenta creada correctamente. ID de usuario: {user_id}")
    except ValueError as exc:
        print(f"No se pudo crear la cuenta: {exc}")


if __name__ == "__main__":
    main()
