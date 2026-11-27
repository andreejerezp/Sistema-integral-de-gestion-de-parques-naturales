-- ============================================================
-- Caso 1: Sistema Integral de Gestión de Parques Naturales
-- Autenticación del PMV - decisión de diseño aprobada
-- MySQL 8.4
--
-- Este script NO elimina ni modifica tablas existentes.
-- Puede ejecutarse más de una vez: crea las tablas si faltan
-- e inserta los roles demostrativos sin duplicarlos.
-- ============================================================

USE caso1_ParquesNaturales;

-- 1. Cuentas de acceso a la aplicación.
-- Un trabajador puede tener como máximo una cuenta.
CREATE TABLE IF NOT EXISTS USUARIO (
    idUsuario INT NOT NULL AUTO_INCREMENT,
    idTrabajador INT NOT NULL,
    nombreUsuario VARCHAR(80) NOT NULL,
    passwordHash VARCHAR(255) NOT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1,
    PRIMARY KEY (idUsuario),
    CONSTRAINT uq_usuario_trabajador UNIQUE (idTrabajador),
    CONSTRAINT uq_usuario_nombre UNIQUE (nombreUsuario),
    CONSTRAINT chk_usuario_activo CHECK (activo IN (0, 1)),
    CONSTRAINT fk_usuario_trabajador
        FOREIGN KEY (idTrabajador)
        REFERENCES TRABAJADOR (idTrabajador)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Roles propios de la aplicación.
-- Se mantienen separados de ROL, que representa roles laborales.
CREATE TABLE IF NOT EXISTS ROL_ACCESO (
    idRolAcceso INT NOT NULL AUTO_INCREMENT,
    nombreRol VARCHAR(80) NOT NULL,
    PRIMARY KEY (idRolAcceso),
    CONSTRAINT uq_rol_acceso_nombre UNIQUE (nombreRol)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Relación N:M entre cuentas y roles de acceso.
CREATE TABLE IF NOT EXISTS USUARIO_ROL (
    idUsuario INT NOT NULL,
    idRolAcceso INT NOT NULL,
    PRIMARY KEY (idUsuario, idRolAcceso),
    CONSTRAINT fk_usuario_rol_usuario
        FOREIGN KEY (idUsuario)
        REFERENCES USUARIO (idUsuario)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT fk_usuario_rol_rol_acceso
        FOREIGN KEY (idRolAcceso)
        REFERENCES ROL_ACCESO (idRolAcceso)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Roles demostrativos requeridos por seguridad_service.py.
-- INSERT IGNORE evita duplicarlos si el script se ejecuta otra vez.
INSERT IGNORE INTO ROL_ACCESO (nombreRol)
VALUES ('Administrador'), ('Consulta');

-- 5. Verificación rápida de las estructuras y roles creados.
SHOW TABLES LIKE 'USUARIO';
SHOW TABLES LIKE 'ROL_ACCESO';
SHOW TABLES LIKE 'USUARIO_ROL';

SELECT idRolAcceso, nombreRol
FROM ROL_ACCESO
ORDER BY idRolAcceso;
