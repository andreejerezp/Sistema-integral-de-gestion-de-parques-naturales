# DECISIONES DE DISEÑO ADOPTADAS (DD-03 a DD-09)

**Proyecto:** TDFI103 – Bases de Datos, Fase 2  
**Caso:** Caso 1 – Sistema Integral de Gestión de Parques Naturales y Conservación Ambiental  
**Grupo:** Grupo 1  
**Documento base:** `DECISIONES_DISENO.md`

> Este documento contiene las decisiones seleccionadas para las DD-03 a DD-09, priorizando consistencia con el Caso 1, facilidad de implementación, integridad de datos y cumplimiento de los requisitos de Fase 2. Se eliminan las alternativas y los estados pendientes del documento original.


## DD-03: Estructura de claves e integridad en inscripciones, asistencia y evaluaciones

**Decisión adoptada:** Mantener `idInscripcion` como clave primaria y clave foránea de `EVALUACION`, garantizando una relación 1:1 entre inscripción y evaluación. La evaluación solo podrá existir para una inscripción válida y cada inscripción podrá tener como máximo una evaluación. Se aplicarán restricciones para validar calificación y asistencia, según los dominios definidos en el modelo.

**Justificación:** Es la opción más directa y coherente con la regla de negocio de Fase 1 de una evaluación por inscripción. Evita crear un identificador innecesario y facilita las consultas de promedio de evaluación, asistencia y visitantes para los requerimientos SQL.

**Impacto en implementación:** PK/FK en `EVALUACION`, restricciones `NOT NULL` y `CHECK` para valores válidos, y validaciones en el formulario transaccional.


## DD-04: Selección y flujo de la operación del Formulario Transaccional del PMV

**Decisión adoptada:** El formulario transaccional registrará una inscripción de un visitante existente a una excursión existente. Antes de insertar, verificará que el visitante y la excursión existan, que no se duplique la inscripción y que el número de inscritos no supere la capacidad de la excursión. La inscripción se registrará con el estado de asistencia inicial definido por el modelo (por ejemplo, pendiente/no asistió, según los valores permitidos). La operación se ejecutará dentro de una transacción de base de datos.

**Justificación:** La inscripción es una operación central del sistema de parques y se relaciona directamente con visitantes, excursiones, capacidad, asistencia y evaluaciones. Permite demostrar una transacción real con validaciones y manejo de errores, sin introducir una operación ajena al caso.

**Impacto en implementación:** Formulario en Streamlit, consultas parametrizadas, validación de capacidad y duplicidad, y `COMMIT`/`ROLLBACK` ante éxito o error.


## DD-05: Selección de tablas para CRUD y política de eliminación

**Decisión adoptada:** Implementar CRUD sobre `ESPECIE` y `PARQUE_NATURAL`, priorizando las operaciones de creación, consulta y modificación. Para eliminación, se utilizará eliminación física solo cuando el registro no tenga dependencias que la impidan; cuando existan registros relacionados, se evitará eliminar información histórica y se preferirá desactivar el registro mediante un campo de estado si dicho campo se incorpora al modelo final.

**Justificación:** `ESPECIE` y `PARQUE_NATURAL` son entidades centrales del Caso 1 y aparecen como ejemplos apropiados para CRUD. Gestionarlas permite mostrar cambios relevantes en inventarios y datos del parque. La política evita borrar datos que podrían ser necesarios para inscripciones, excursiones, inventarios, proyectos u otras relaciones.

**Impacto en implementación:** El CRUD deberá manejar errores de integridad referencial y, si se adopta desactivación lógica, el modelo relacional y el DDL deberán incluir el atributo de estado correspondiente.


## DD-06: Roles y matriz de permisos del Control de Usuarios del PMV

**Decisión adoptada:** Definir dos roles de acceso al PMV:

- **Administrador:** acceso completo a CRUD, formulario transaccional, dashboard y administración de usuarios/roles.
- **Operador:** acceso al formulario transaccional y dashboard; podrá consultar la información necesaria para registrar inscripciones, pero no administrar usuarios ni realizar cambios de configuración o CRUD de entidades maestras.

Las cuentas del PMV estarán vinculadas al personal cuando corresponda, pero los roles de acceso a la aplicación se mantendrán separados de las funciones operativas que desempeña el trabajador en el parque.

**Justificación:** La separación permite cumplir el requisito de al menos dos roles con permisos diferenciados, mantiene una distinción clara entre funciones laborales y permisos informáticos, y simplifica la implementación y demostración del control de acceso.

**Impacto en implementación:** Autenticación, sesión de usuario, validación de permisos por módulo y datos de usuarios/roles en el poblamiento.


## DD-07: Cuarta pregunta de negocio del Dashboard

**Decisión adoptada:** Incorporar la pregunta: **¿Cómo evoluciona mensualmente la cantidad de visitantes inscritos en excursiones por parque natural durante un período seleccionado?** La visualización será un gráfico de líneas por parque, con filtros de período.

**Justificación:** Esta pregunta permite observar tendencias y comparar parques a través del tiempo, apoyando decisiones sobre planificación de excursiones, recursos y gestión de visitantes. Se diferencia de las tres preguntas de Fase 1, que se enfocan en áreas con más visitantes, distribución de especies y relación entre visitantes y evaluación promedio.

**Impacto en implementación:** Consulta SQL agrupada por mes y parque, filtros de fechas y gráfico de líneas en Plotly. El conteo utilizará inscripciones de visitantes y las reglas de estado acordadas para evitar contabilizar registros que no correspondan.


## DD-08: Estrategia de poblamiento sintético y volúmenes de datos

**Decisión adoptada:** Generar los datos de prueba mediante Python, utilizando Faker y una semilla fija para que el poblamiento sea reproducible. Se utilizarán volúmenes suficientes y distribuciones variadas para que las consultas R1–R12 y el dashboard produzcan resultados útiles, incluyendo períodos con diferencias entre parques y áreas, especies de distintos tipos, proyectos de investigación, trabajadores con más de una función, inscripciones y evaluaciones.

Los volúmenes definitivos por tabla se definirán en el script de poblamiento dentro de los rangos del enunciado oficial, una vez confirmado el modelo relacional final. La generación de datos respetará claves foráneas y restricciones.

**Justificación:** Un poblamiento reproducible facilita el desarrollo, las pruebas, la corrección de errores y la demostración del proyecto. La variedad de datos evita resultados vacíos o demasiado uniformes y permite verificar los doce requerimientos SQL.

**Impacto en implementación:** Script Python de generación/carga, semilla fija, validaciones posteriores de cantidad de registros y ejecución de pruebas para R1–R12.


## DD-09: Distribución de responsabilidades en la Matriz del Equipo

**Decisión adoptada:** Distribuir las 15 actividades de la Fase 2 de forma equilibrada entre los tres integrantes del Grupo 1. Cada integrante tendrá actividades de análisis/modelamiento, implementación o pruebas y documentación. Los cuatro módulos del PMV —formulario transaccional, CRUD, usuarios/roles y dashboard— tendrán responsables principales distintos. Las actividades de integración, revisión final y preparación de defensa se realizarán de manera colaborativa.

**Justificación:** Esta distribución busca cumplir la rúbrica de participación equilibrada, asegurar que cada integrante tenga trabajo verificable en más de una etapa y evitar que una sola persona concentre el desarrollo de todo el PMV. También facilita que cada integrante pueda explicar decisiones y código durante la defensa.

**Impacto en implementación:** La matriz de responsabilidades y las bitácoras individuales deberán reflejar la distribución real del trabajo. Los responsables principales de cada módulo y las tareas concretas se asignarán en la matriz del equipo y se mantendrán consistentes con el trabajo efectivamente realizado.

---

## Criterio de uso

Estas decisiones constituyen la selección recomendada para avanzar con el diseño y la implementación de Fase 2. Si el modelo relacional final obliga a ajustar una decisión (por ejemplo, agregar un atributo de estado para desactivación lógica), el cambio deberá documentarse y mantenerse consistente en el MERE, modelo relacional, DDL, poblamiento, consultas, PMV e informe.
