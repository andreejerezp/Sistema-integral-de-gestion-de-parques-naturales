from datetime import date
from db.dashboard_dao import (
    list_dashboard_parques, list_dashboard_areas, get_dashboard_date_range, q1_areas_visitantes,
    q2_inventario_tipos, q3_excursion_evaluaciones, q4_utilizacion_capacidad,
)


def obtener_filtros_dashboard():
    return list_dashboard_parques()


def obtener_rango_fechas_dashboard():
    return get_dashboard_date_range()


def obtener_areas_dashboard(num_correlativo=None):
    return list_dashboard_areas(num_correlativo)


def obtener_pregunta1(inicio: date, fin: date, parque=None):
    if inicio > fin:
        raise ValueError("La fecha inicial no puede ser posterior a la fecha final.")
    return q1_areas_visitantes(inicio, fin, parque)


def obtener_pregunta2(parque=None, area=None):
    if area is None:
        return q2_inventario_tipos(parque)
    area_parque, area_numero = area
    return q2_inventario_tipos(parque, area_parque, area_numero)


def obtener_pregunta3(inicio: date, fin: date, parque=None):
    if inicio > fin:
        raise ValueError("La fecha inicial no puede ser posterior a la fecha final.")
    return q3_excursion_evaluaciones(inicio, fin, parque)


def obtener_pregunta4(inicio: date, fin: date, parque=None):
    if inicio > fin:
        raise ValueError("La fecha inicial no puede ser posterior a la fecha final.")
    return q4_utilizacion_capacidad(inicio, fin, parque)
