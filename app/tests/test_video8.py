import bcrypt
import pytest
import streamlit as st

import services.seguridad_service as security


def test_authenticate_valid_user(monkeypatch):
    password = "ClaveDemoSegura123!"
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    monkeypatch.setattr(
        security,
        "get_user_by_username",
        lambda username: {
            "idUsuario": 1,
            "idTrabajador": 7,
            "nombreUsuario": "admin.demo",
            "passwordHash": hashed,
            "activo": 1,
        },
    )
    monkeypatch.setattr(security, "get_user_roles", lambda user_id: ["Administrador"])

    result = security.authenticate("admin.demo", password)

    assert result is not None
    assert result["roles"] == ["Administrador"]
    assert "password" not in result
    assert "passwordHash" not in result


def test_authenticate_wrong_password(monkeypatch):
    hashed = bcrypt.hashpw(b"Correcta123!", bcrypt.gensalt()).decode()
    monkeypatch.setattr(
        security,
        "get_user_by_username",
        lambda username: {
            "idUsuario": 1,
            "idTrabajador": 7,
            "nombreUsuario": "admin.demo",
            "passwordHash": hashed,
            "activo": 1,
        },
    )
    assert security.authenticate("admin.demo", "Incorrecta123!") is None


def test_authenticate_unknown_user(monkeypatch):
    monkeypatch.setattr(security, "get_user_by_username", lambda username: None)
    assert security.authenticate("no.existe", "Clave123456!") is None


def test_inactive_user_is_rejected(monkeypatch):
    monkeypatch.setattr(
        security,
        "get_user_by_username",
        lambda username: {
            "idUsuario": 1,
            "idTrabajador": 7,
            "nombreUsuario": "inactivo",
            "passwordHash": bcrypt.hashpw(b"Clave123456!", bcrypt.gensalt()).decode(),
            "activo": 0,
        },
    )
    assert security.authenticate("inactivo", "Clave123456!") is None


def test_require_admin_rejects_readonly(monkeypatch):
    monkeypatch.setattr(st, "session_state", {"auth_user": {"roles": ["Consulta"]}})
    with pytest.raises(PermissionError):
        security.require_admin()


def test_require_admin_accepts_admin(monkeypatch):
    monkeypatch.setattr(st, "session_state", {"auth_user": {"roles": ["Administrador"]}})
    security.require_admin()
