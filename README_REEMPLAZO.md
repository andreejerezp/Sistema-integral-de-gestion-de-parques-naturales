# Dashboard Video 8.2 — archivos para Codespaces

## Reemplazar/agregar

1. Reemplazar `app/main.py` por el `app/main.py` incluido.
2. Agregar `app/db/dashboard_dao.py`.
3. Agregar `app/services/dashboard_service.py`.

No reemplazar ni modificar `connection.py`, `operaciones_dao.py`, `operaciones_service.py`, `seguridad_dao.py` ni `seguridad_service.py`.
No ejecutar scripts DDL, no borrar ni recrear la base de datos y no eliminar volúmenes Docker.

## Preguntas y criterios

- P1: cuenta visitantes únicos con `INSCRIPCION.asistencia = 'Asistio'`, agrupados por área y período. Excluye `Pendiente`, `No asistio` y `Cancelada`.
- P2: consulta `INVENTARIO_ESPECIE`, vincula `AREA` y `PARQUE_NATURAL`, clasifica mediante `VEGETAL`, `ANIMAL` y `MINERAL`; especies sin subtipo se muestran como `Sin clasificar`. Cuenta especies distintas y suma ejemplares inventariados.
- P3: cuenta visitantes asistentes por excursión y calcula el promedio de `EVALUACION.calificacion` de las evaluaciones registradas. Incluye tabla de detalle y dispersión.
- P4: utilización efectiva usa solo `Asistio`; ocupación registrada usa `Pendiente` + `Asistio`. `No asistio` y `Cancelada` no cuentan. Capacidad se agrega una vez por excursión para evitar duplicaciones por joins.

Los filtros temporales aplican a la fecha de `EXCURSION`. P2 usa filtros de parque y área, ya que el inventario no tiene fecha de registro; `fechaUltimoMonitoreo` no se interpreta como fecha de inventario.

## Ejecutar

Desde la raíz del repositorio:

```bash
docker compose up -d --build app
docker compose logs --tail=80 app
```

La compilación sintáctica de Python se realizó antes de empaquetar. No se ejecutaron las consultas contra tu instancia MySQL ni se validó la interfaz en el contenedor, por lo que se debe revisar el log y probar el dashboard con datos existentes.
