from datetime import date
from sqlalchemy import text
from .connection import engine


def get_dashboard_date_range() -> dict:
    """Obtiene el rango real de fechas de las excursiones registradas."""
    sql = text("SELECT MIN(fecha) AS fecha_minima, MAX(fecha) AS fecha_maxima FROM EXCURSION")
    with engine.connect() as conn:
        row = conn.execute(sql).mappings().one()
        return dict(row)


def list_dashboard_parques() -> list[dict]:
    sql = text("SELECT numCorrelativo, nombre FROM PARQUE_NATURAL ORDER BY nombre")
    with engine.connect() as conn:
        return [dict(r) for r in conn.execute(sql).mappings().all()]


def list_dashboard_areas(num_correlativo: int | None = None) -> list[dict]:
    sql = text("""
        SELECT a.numCorrelativo, a.numInterno, a.nombre AS nombreArea,
               p.nombre AS nombreParque
        FROM AREA a
        JOIN PARQUE_NATURAL p ON p.numCorrelativo = a.numCorrelativo
        WHERE (:parque IS NULL OR a.numCorrelativo = :parque)
        ORDER BY p.nombre, a.nombre
    """)
    with engine.connect() as conn:
        return [dict(r) for r in conn.execute(sql, {"parque": num_correlativo}).mappings().all()]


def q1_areas_visitantes(fecha_inicio: date, fecha_fin: date, parque: int | None = None) -> list[dict]:
    sql = text("""
        SELECT p.nombre AS parque, a.nombre AS area,
               a.numCorrelativo, a.numInterno,
               COUNT(DISTINCT i.idVisitante) AS visitantes
        FROM AREA a
        JOIN PARQUE_NATURAL p ON p.numCorrelativo = a.numCorrelativo
        JOIN EXCURSION e ON e.numCorrelativo = a.numCorrelativo AND e.numInterno = a.numInterno
        JOIN INSCRIPCION i ON i.numCorrelativo = e.numCorrelativo
             AND i.numInterno = e.numInterno AND i.codigoExcursion = e.codigoExcursion
        WHERE e.fecha BETWEEN :inicio AND :fin
          AND i.asistencia = 'Asistio'
          AND (:parque IS NULL OR p.numCorrelativo = :parque)
        GROUP BY p.nombre, a.nombre, a.numCorrelativo, a.numInterno
        ORDER BY visitantes DESC, p.nombre, a.nombre
    """)
    with engine.connect() as conn:
        return [dict(r) for r in conn.execute(sql, {"inicio": fecha_inicio, "fin": fecha_fin, "parque": parque}).mappings().all()]


def q2_inventario_tipos(parque: int | None = None, area_parque: int | None = None, area_numero: int | None = None) -> list[dict]:
    sql = text("""
        SELECT p.nombre AS parque, a.nombre AS area,
               CASE WHEN v.idEspecie IS NOT NULL THEN 'Vegetal'
                    WHEN an.idEspecie IS NOT NULL THEN 'Animal'
                    WHEN m.idEspecie IS NOT NULL THEN 'Mineral'
                    ELSE 'Sin clasificar' END AS tipoEspecie,
               COUNT(DISTINCT ie.idEspecie) AS especies,
               COALESCE(SUM(ie.cantidadInventario), 0) AS ejemplares
        FROM INVENTARIO_ESPECIE ie
        JOIN AREA a ON a.numCorrelativo = ie.numCorrelativo AND a.numInterno = ie.numInterno
        JOIN PARQUE_NATURAL p ON p.numCorrelativo = a.numCorrelativo
        JOIN ESPECIE es ON es.idEspecie = ie.idEspecie
        LEFT JOIN VEGETAL v ON v.idEspecie = es.idEspecie
        LEFT JOIN ANIMAL an ON an.idEspecie = es.idEspecie
        LEFT JOIN MINERAL m ON m.idEspecie = es.idEspecie
        WHERE (:parque IS NULL OR p.numCorrelativo = :parque)
          AND (:area_parque IS NULL OR a.numCorrelativo = :area_parque)
          AND (:area_numero IS NULL OR a.numInterno = :area_numero)
        GROUP BY p.nombre, a.nombre, tipoEspecie
        ORDER BY p.nombre, a.nombre, tipoEspecie
    """)
    with engine.connect() as conn:
        return [dict(r) for r in conn.execute(sql, {"parque": parque, "area_parque": area_parque, "area_numero": area_numero}).mappings().all()]


def q3_excursion_evaluaciones(fecha_inicio: date, fecha_fin: date, parque: int | None = None) -> list[dict]:
    sql = text("""
        SELECT p.nombre AS parque, a.nombre AS area, e.codigoExcursion,
               e.fecha, e.modalidad, e.capacidad,
               COUNT(DISTINCT CASE WHEN i.asistencia = 'Asistio' THEN i.idVisitante END) AS visitantes,
               AVG(ev.calificacion) AS evaluacionPromedio,
               COUNT(DISTINCT ev.idInscripcion) AS evaluaciones
        FROM EXCURSION e
        JOIN AREA a ON a.numCorrelativo = e.numCorrelativo AND a.numInterno = e.numInterno
        JOIN PARQUE_NATURAL p ON p.numCorrelativo = a.numCorrelativo
        LEFT JOIN INSCRIPCION i ON i.numCorrelativo = e.numCorrelativo
             AND i.numInterno = e.numInterno AND i.codigoExcursion = e.codigoExcursion
        LEFT JOIN EVALUACION ev ON ev.idInscripcion = i.idInscripcion
        WHERE e.fecha BETWEEN :inicio AND :fin
          AND (:parque IS NULL OR p.numCorrelativo = :parque)
        GROUP BY p.nombre, a.nombre, e.numCorrelativo, e.numInterno,
                 e.codigoExcursion, e.fecha, e.modalidad, e.capacidad
        ORDER BY e.fecha DESC, p.nombre, a.nombre, e.codigoExcursion
    """)
    with engine.connect() as conn:
        return [dict(r) for r in conn.execute(sql, {"inicio": fecha_inicio, "fin": fecha_fin, "parque": parque}).mappings().all()]


def q4_utilizacion_capacidad(fecha_inicio: date, fecha_fin: date, parque: int | None = None) -> list[dict]:
    sql = text("""
        WITH por_excursion AS (
            SELECT e.numCorrelativo, e.numInterno, e.codigoExcursion,
                   e.capacidad,
                   SUM(CASE WHEN i.asistencia = 'Asistio' THEN 1 ELSE 0 END) AS asistencias,
                   SUM(CASE WHEN i.asistencia IN ('Pendiente', 'Asistio') THEN 1 ELSE 0 END) AS ocupacionRegistrada
            FROM EXCURSION e
            LEFT JOIN INSCRIPCION i ON i.numCorrelativo = e.numCorrelativo
                 AND i.numInterno = e.numInterno AND i.codigoExcursion = e.codigoExcursion
            WHERE e.fecha BETWEEN :inicio AND :fin
            GROUP BY e.numCorrelativo, e.numInterno, e.codigoExcursion, e.capacidad
        )
        SELECT p.nombre AS parque, a.nombre AS area,
               COUNT(*) AS excursiones,
               SUM(pe.capacidad) AS capacidadTotal,
               SUM(pe.asistencias) AS asistencias,
               SUM(pe.ocupacionRegistrada) AS ocupacionRegistrada,
               ROUND(100.0 * SUM(pe.asistencias) / NULLIF(SUM(pe.capacidad), 0), 2) AS utilizacionEfectivaPct,
               ROUND(100.0 * SUM(pe.ocupacionRegistrada) / NULLIF(SUM(pe.capacidad), 0), 2) AS ocupacionRegistradaPct
        FROM por_excursion pe
        JOIN AREA a ON a.numCorrelativo = pe.numCorrelativo AND a.numInterno = pe.numInterno
        JOIN PARQUE_NATURAL p ON p.numCorrelativo = a.numCorrelativo
        WHERE (:parque IS NULL OR p.numCorrelativo = :parque)
        GROUP BY p.nombre, a.nombre
        ORDER BY utilizacionEfectivaPct DESC, p.nombre, a.nombre
    """)
    with engine.connect() as conn:
        return [dict(r) for r in conn.execute(sql, {"inicio": fecha_inicio, "fin": fecha_fin, "parque": parque}).mappings().all()]
