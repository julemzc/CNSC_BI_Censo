#!/usr/bin/env python
# coding: utf-8

# #### Librerias
from src.Funciones import fConsultaScript

# Entidades de SIEP
def SiepEntidades(conx):
  query =r"""
  SELECT en.id, en.nit, en.entidad, m.id_municipio siep_dane, m.municipio siep_municipio, d.departamento siep_departamento
  FROM usrentidades.entidades en
  LEFT JOIN usrentidades.municipios m ON (en.id_municipio = m.id_municipio)
  LEFT JOIN usrentidades.departamentos d ON (m.id_departamento = d.id_departamento );
  """
  df = fConsultaScript(conx()[0],query)
  return df

def SimoDenominaciones(conx):
  query =r"""
  SELECT de.id denominacion_id, 
  de.nombre denominacion, 
  de.codigo, 
  nivel.nombre nivel, 
  te.nombre tipo_entidad, 
  te.id tipo_entidad_id
  FROM fcd2.denominacion de 
  INNER JOIN fcd2.nivel ON (de.nivel_id = nivel.id)
  INNER JOIN fcd2.tipo_entidad te ON (de.tipo_entidad_id = te.id)
  """
  df = fConsultaScript(conx()[0],query)
  return df


# Discapacidades de usuarios
def SimoDiscapacidades(conx):
  query = r"""
  SELECT DISTINCT ON (ub.identificacion::int8) identificacion::int8,
  ub.id simo_ub_id,
  ci.genero simo_genero,
  ef.nombre simo_nivel_educación,
  CASE WHEN dc1.ciudadano_id IS NOT NULL THEN 1 END pcd_Psicosocial,
  CASE WHEN dc3.ciudadano_id IS NOT NULL THEN 1 END pcd_Intelectual,
  CASE WHEN dc4.ciudadano_id IS NOT NULL THEN 1 END pcd_Auditiva,
  CASE WHEN dc5.ciudadano_id IS NOT NULL THEN 1 END pcd_Visual,
  CASE WHEN dc6.ciudadano_id IS NOT NULL THEN 1 END pcd_Física,
  CASE WHEN dc7.ciudadano_id IS NOT NULL THEN 1 END pcd_Múltiple,
  CASE WHEN dc8.ciudadano_id IS NOT NULL THEN 1 END pcd_Sordoceguera,
  string_agg(di.descripcion, '-' ORDER BY di.id) discapacidades
  FROM usuario_base ub
  INNER JOIN ciudadano ci ON (ub.id = ci.id)
  LEFT JOIN nivel_educacion_formal ef ON (ci.nivel_educacion_id = ef.id)
  LEFT JOIN discapacidad_ciudadano dc ON ub.id = dc.ciudadano_id
  LEFT JOIN discapacidad di ON (dc.discapacidad_id = di.id)
  LEFT JOIN discapacidad_ciudadano dc1 ON ub.id = dc1.ciudadano_id AND dc1.discapacidad_id = 1
  LEFT JOIN discapacidad_ciudadano dc3 ON ub.id = dc3.ciudadano_id AND dc3.discapacidad_id = 3
  LEFT JOIN discapacidad_ciudadano dc4 ON ub.id = dc4.ciudadano_id AND dc4.discapacidad_id = 4
  LEFT JOIN discapacidad_ciudadano dc5 ON ub.id = dc5.ciudadano_id AND dc5.discapacidad_id = 5
  LEFT JOIN discapacidad_ciudadano dc6 ON ub.id = dc6.ciudadano_id AND dc6.discapacidad_id = 6
  LEFT JOIN discapacidad_ciudadano dc7 ON ub.id = dc7.ciudadano_id AND dc7.discapacidad_id = 7
  LEFT JOIN discapacidad_ciudadano dc8 ON ub.id = dc8.ciudadano_id AND dc8.discapacidad_id = 8
  WHERE identificacion NOT LIKE '%INHABILITADO%'AND length(identificacion) < 11
  GROUP BY 1,2,3,4,5,6,7,8,9,10,11
  ORDER BY ub.identificacion::int8, ub.id desc
  """
  df = fConsultaScript(conx()[0],query)  
  return df

# Datos del Censo
def CensoArchivo(conx):
  query = r"""
SELECT cns.*, CASE WHEN calf_persona_censo_fcd >0.9 THEN '1.Idéntico' WHEN calf_persona_censo_fcd >0.7 THEN '2.Coincide'
  WHEN calf_persona_censo_fcd >0.5 THEN '3.Revisar' WHEN calf_persona_censo_fcd >0.3 THEN '4.Dudoso'
  ELSE '5.NO coincide' END simil_persona_censo_fcd
FROM (
  SELECT
  c.nombre censo,
  c.id censo_id,
  en.nit::varchar censo_nit,
  en.nombre censo_entidad,
  ten.nombre censo_tipo_entidad,
  se.id servidor_id,
  se.identificacion,
  regexp_replace(se.nombre,'[\n\r\t\s,;|]+', ' ', 'g') censo_nombres,
  regexp_replace(se.apellidos,'[\n\r\t\s,;|]+', ' ', 'g') censo_apellidos,
  regexp_replace(se.denominacion,'[\n\r\t\s,;|]+', ' ', 'g') censo_denominacion, 
  regexp_replace(se.codigo,'[\n\r\t\s,;|]+', ' ', 'g') censo_codigo,
  se.grado censo_grado,
  en.id entidad_id,
  le.dane_entidad,
  le.municipio_entidad,
  le.departamento_entidad,
  pe.id fcd_persona_id,
  regexp_replace(pe.primer_nombre||' '||pe.segundo_nombre,'\s+', ' ', 'g') fcd_persona_nombres,
  regexp_replace(pe.primer_apellido||' '||pe.segundo_apellido,'\s+', ' ', 'g') fcd_persona_apellidos,
  sx.nombre fcd_genero,
  pe.fecha_nacimiento fcd_fecha_nacimiento,
  EXTRACT(YEAR FROM AGE(CASE WHEN c.id = 1 THEN '2024-06-01'::date ELSE '2025-04-01'::date END, pe.fecha_nacimiento)) fcd_edad,
  doc.descripcion fcd_estado_documento,
  fcd2.word_similarity(upper(fcd2.elimina_caraespe(se.nombre||' '||se.apellidos)), fcd2.elimina_caraespe(pe.primer_nombre||' '||pe.segundo_nombre||' '||pe.primer_apellido||' '||pe.segundo_apellido)) calf_persona_censo_fcd
  FROM censo.servidor se
  INNER JOIN censo.archivo ar ON (se.archivo_id = ar.id AND ar.entidad_id <> 6588)
  INNER JOIN censo.censo c ON (ar.censo_id= c.id)
  LEFT JOIN fcd2.persona pe ON (se.identificacion = pe.numero_documento_identificacion)
  LEFT JOIN fcd2.sexo sx ON (pe.sexo_id = sx.id)
  LEFT JOIN fcd2.estado_documento_rnec doc ON (pe.estado_documento_rnec_id = doc.id)
  LEFT JOIN fcd2.entidad en ON (en.id = CASE WHEN ar.entidad_id = 6529 THEN 4304 ELSE ar.entidad_id END)
  LEFT JOIN (
    SELECT DISTINCT ON (le1.entidad_id) entidad_id, lm.coddane_municipio dane_entidad, lm.nombmunicipio municipio_entidad, upper(lm.nombdepto) departamento_entidad
    FROM fcd2.localizador_entidad le1
    LEFT JOIN fcd2.vw_lugar_municipio lm ON (le1.lugar_id = lm.idmunicipio)
    WHERE le1.tipo_localizador_id = 5
    ) le ON (en.id = le.entidad_id)
  LEFT JOIN fcd2.tipo_entidad ten ON (en.tipo_entidad_id = ten.id)
  WHERE se.es_correcto = 'S'
) cns
  """
  df = fConsultaScript(conx()[0],query)
  return df


def vw_ultima_anotacion_rpca(conx):
  query=r"""
SELECT *
FROM (
  SELECT 
  rpca.*,
  row_number() OVER (PARTITION BY rpca.numero_identificacion ORDER BY rpca.mi_fuente, rpca.fecha_anotacion DESC, tramite_id_rpca DESC) AS rn
  FROM (
    SELECT --simo4
    numero_identificacion,
    td.abreviatura AS tipo_identificacion,
    0 AS mi_fuente,
    'RPCA-CNSC' AS fuente,
    tr.id AS tramite_id_rpca,
    CASE WHEN fen.entidad_madre_id IS NULL THEN fen.id ELSE fen.entidad_madre_id END AS fcd_entidad_id,
    en.nit::varchar AS nit,
    upper(regexp_replace(en.nombre, '[\n\r\t,;“”]+', ' ', 'g')) AS entidad,
    NULL AS seccional,
    COALESCE(fen.tipo_entidad_id,-1) tipo_entidad_id,
    te.nombre tipo_entidad,
    btrim(sp.primer_apellido || '') AS primer_apellido,
    COALESCE(sp.segundo_apellido, '') AS segundo_apellido,
    btrim((sp.primer_nombre || ' ') || COALESCE(sp.segundo_nombre, '')) AS nombres,
    tr.nivel,
    tr.denominacion AS empleo,
    tr.codigo,
    tr.grado,
    tr.numero_radicado AS radicado,
    tr.fecha_radicado,
    ta.id AS tipo_anotacion_id,
    ta.nombre AS tipo_anotacion,
    regexp_replace(ts.nombre, '[\n\r\t,;“”]+', ' ', 'g') AS tipo_solicitud,
    tc.nombre AS tipo_concepto,
    re.fecha_resolucion,
    re.numero_resolucion,
    an.fecha_anotacion
    FROM rpca.tramite tr
    LEFT JOIN ( --inner
      SELECT DISTINCT ON (anotacion.tramite_id) anotacion.tramite_id,
      anotacion.id,
      anotacion.fecha_anotacion
      FROM rpca.anotacion
      GROUP BY anotacion.tramite_id, anotacion.id, anotacion.fecha_anotacion
      ORDER BY anotacion.tramite_id, anotacion.id DESC
    ) an ON tr.id = an.tramite_id
    LEFT JOIN rpca.entidad en ON tr.entidad_id = en.id
    LEFT JOIN fcd2.entidad fen ON en.entidad_maestra = fen.id
    LEFT JOIN fcd2.tipo_entidad te ON (fen.tipo_entidad_id = te.id)
    LEFT JOIN rpca.servidor_publico sp ON tr.servidor_publico_id = sp.id
    LEFT JOIN fcd2.tipo_documento_identificacion td ON sp.tipo_identificacion_id = td.id
    LEFT JOIN rpca.tipo_solicitud ts ON tr.tipo_solicitud_id = ts.id
    LEFT JOIN rpca.tipo_concepto tc ON tr.tipo_concepto_id = tc.id
    JOIN rpca.tipo_anotacion ta ON ts.tipo_anotacion_id = ta.id AND ta.id <> 4
    LEFT JOIN (
      SELECT DISTINCT ON (rt.tramite_id) rt.tramite_id,
      re_1.fecha_resolucion,
      re_1.numero_resolucion
      FROM rpca.resolucion_tramite rt
      JOIN rpca.resolucion re_1 ON rt.resolucion_id = re_1.id
      ORDER BY rt.tramite_id, re_1.fecha_resolucion DESC
      ) re ON tr.id = re.tramite_id
    WHERE tr.tipo_concepto_id = 1
  UNION
  SELECT  --simo1
  vr.cedula::bigint AS mi_cedula,
  'CC' AS tipodoc,
  CASE vr.fuente WHEN 'RPCA-CNSC' THEN 0 WHEN 'CNSC' THEN 1 WHEN 'DAFP' THEN 2 WHEN 'CONTRALORIA' THEN 3 WHEN 'EXTINTAS' THEN 4 END AS mi_fuente,
  vr.fuente,
  vr.id_rpca_fuente,
  CASE WHEN fen.entidad_madre_id IS NOT NULL THEN fen.entidad_madre_id ELSE COALESCE(fen.id,-1) END AS fcd_entidad_id,
  CASE WHEN fcd_entidad_id IS NULL THEN vr.nit ELSE fen.nit::varchar END AS nit,
  CASE WHEN fcd_entidad_id IS NULL THEN btrim(upper(upper(regexp_replace(vr.nombre_entidad, '[\n\r\t,;“”]+', ' ', 'g')))) ELSE upper(regexp_replace(fen.nombre, '[\n\r\t,;“”]+', ' ', 'g')) END AS nombre_entidad,
  vr.nombre_seccional,
  CASE WHEN fcd_entidad_id IS NULL THEN CASE WHEN vr.nombre_entidad ILIKE 'SECRETA' AND vr.nombre_entidad ILIKE 'EDUCAC' THEN 16 ELSE -1 END ELSE COALESCE(fen.tipo_entidad_id,-1) END AS tipo_entidad_id,
  te.nombre tipo_entidad,
  btrim(upper(vr.primer_apellido)) AS primer_apellido,
  COALESCE(upper(vr.segundo_apellido), '') AS segundo_apellido,
  btrim(upper(vr.nombres)) AS nombres,
  vr.nombre_nivel,
  btrim(upper(vr.nombre_empleo)) AS nombre_empleo,
  vr.codigo_empleo,
  vr.grado_empleo,
  vr.radicado,
  vr.fecha_radicado::date AS fecha_radicado,
  CASE WHEN COALESCE(upper(nombre_tipotramite),'') IN ('CANCELADA','CANCELACION',
  'CANCELACIÓN POR MUERTE','RETIRO','RETIRO POR NOMB. ORDIN,PROV,TRAB.OF','RETIRO POR REVOCATORIA DEL NOMBRAMIENTO','RETIRO POR CLAUSURA DEFINITIVA DEL ESTABLECIMIENTO','RETIRO POR SUPRESION DEL EMPLEO',
  'RETIRO POR ABANDONO DEL CARGO','RETIRO ACUERDO 031','RETIRO POR EDAD','RETIRO POR DESTITUCION','RETIRO POR INVALIDEZ','RETIRO POR JUBILACION','RETIRO POR RENUNCIA','RETIRO POR PENSION','RETIRO POR INSUBSISTENCIA',
  'RETIRO POR PENSION DE INVALIDEZ ABSOLUTA','CANCELACIÓN DEL REGISTRO','RETIRO POR MUERTE','CANCELACIÓN','CALIF. INSATISF. RES. 331/95') THEN 3 
  WHEN COALESCE(upper(nombre_tipotramite),'') IN ('INSCRIPCIÓN','INSCRIPCIÓN EN CARRERA ADMINISTRATIVA','INSCRIPCION POR DECRETO 583/84 REQUISITOS MANUAL ESPECIF','INSCRIPCION POR REQUISITOS MANUAL ESPECIFICO LEY 61/87',
  'INSCRIPCION','INSCRIPCION POR ESCALAFON SIN DEFINIR MODO','INSCRIPCION POR CONCURSO ART. 42 DCTO. 2400/68','INSCRIPCION POR ACUERDO 12/87','INSCRIPCION ORDINARIA','INSCRIPCIÓN EXTRAORDINARIA','INSCRIPCIÓN ORDINARIA',
  'INSCRIPCION POR ANTIG. 5 O MAS ANOS SERV.ENTID.LEY 61/87','INSCRIPCION POR REQUISITOS DEL MANUAL GENERAL LEY 61/87','INSCRIPCION POR DECRETO 583/84 REQUISITOS MANUAL GENERAL','INSCRIPCION POR DCTO.583/84 COMPENSACION ESTUDIOS EXPERI',
  'INSCRIPCION POR DCTO.583/84 COMPENSACION POR ANTIGUEDAD','INSCRIPCION POR COMPENSAC. ESTUDIOS Y EXPER. LEY 61/87','INSCRIPCION EXTRAORDINARIA','INSCRIPCION POR PRUEBAS SELECCION DASC LEY 61/87','INSCRIPCION POR VALIDACION DEL CURSO',
  'INSCRIPCION POR EGRESADO ESAP','INSCRIPCION POR DCTO.583/84 COMPENSA. ESTUD.CURSOS CAPA.','INSCRIPCION DISTRITO','INSCRIPCIÓN POR SENTENCIA JUDICIAL','EXTRAORDINARIA','ORDINARIA') THEN 1
  WHEN COALESCE(upper(nombre_tipotramite),'') IN ('ACTUALIZACIÓN POR INCORPORACIÓN','ACTUALIZACIÓN POR ASCENSO EVALUACIÓN SSEMI','ACTUALIZACIÓN POR AJUSTE DE NOMENCLATURA','ACTUALIZACION POR INCORPORACION',
  'ACTUALIZACIÓN POR ASCENSO','ACTUALIZACION ORDINARIA','ACTUALIZACIÓN','ACTUALIZACIÓN POR AJUSTE ESCALA SALARIAL','ACTUALIZACION POR INCORPORACION A LA PLANTA DE PERSONAL','ACTUALIZACION POR CONCURSO',
  'ACTUALIZACION','CARRERA ADMINISTRATIVA','ACTUALIZACION POR ASCENSO MEJOR EMPLEADO','ACTUALIZACIÓN POR CONCURSO','ACTUALIZACIÓN POR SENTENCIA JUDICIAL','ACTUALIZACIÓN POR REINCORPORACIÓN',
  'ACTUALIZACIÓN POR MODIFICACIÓN DE PLANTA','CARRERA ORDINARIA','ORD.','CARRERA EXTRORDINARIA','ACTUALIZACION POR TRASLADO DENTRO DE LA MISMA ENTIDAD','ACTUALIZACIÓN POR TRASLADO','SE ACTUALIZA',
  'ACTUALIZACION POR REVINCULACION') THEN 2
  WHEN COALESCE(upper(nombre_tipotramite),'') LIKE '%CORREC%' THEN 6 ELSE -1 END tipo_anotacion_id,
  btrim(upper(vr.nombre_tipotramite)) AS nombre_tipotramite,
  NULL AS tipo_solicitud,
  vr.estado_tramite,
  vr.fecha_resolucion::date AS fecha_resolucion,
  vr.numero_resolucion,
  COALESCE(vr.fecha_resolucion, vr.fecha_aprobacion_registro, '1900-01-01 00:00:00'::timestamp without time zone)::date AS mi_fecha
  FROM rpca.vista_rpca_completa vr
  LEFT JOIN fcd2.entidad fen ON (vr.fcd_entidad_id = fen.id)
  LEFT JOIN fcd2.tipo_entidad te ON (fen.tipo_entidad_id = te.id)
  WHERE ((vr.fuente = 'CNSC' AND vr.estado_tramite = 'Aprobado') OR vr.fuente <> 'CNSC')
  AND COALESCE(vr.tipo_concepto, '') <> 'No competencia de la CNSC' 
  AND COALESCE(vr.nombre_tipotramite, '') NOT IN ('INICIO DE COMISIÓN LNYR', 'PRORROGA COMISIÓN LNYR', 'Comisión de Servicios', 'Terminación Comisión en Empleo de LNyR o PF', 'Prórroga Comisión en Empleo de LNyR o PF', 'Inicio Comisión en Empleo de LNyR o PF')
  ) rpca
) sub_rn
WHERE TRUE
AND sub_rn.rn = 1
AND sub_rn.tipo_anotacion_id <> 3
--AND tipo_entidad_id <> 16
--AND fecha_anotacion < '2025-10-01'
    """
  df = fConsultaScript(conx()[0], query)
  return df

# Anotacion de RPCA
def vw_anotaciones_rpca(conx):
  query=r"""
SELECT *
FROM (
  SELECT 
  rpca.*,
  row_number() OVER (PARTITION BY rpca.numero_identificacion ORDER BY rpca.mi_fuente, rpca.fecha_anotacion DESC, tramite_id_rpca DESC) AS rn
  FROM (
    SELECT --simo4
    numero_identificacion,
    td.abreviatura AS tipo_identificacion,
    0 AS mi_fuente,
    'RPCA-CNSC' AS fuente,
    tr.id AS tramite_id_rpca,
    CASE WHEN fen.entidad_madre_id IS NULL THEN fen.id ELSE fen.entidad_madre_id END AS fcd_entidad_id,
    en.nit::varchar AS nit,
    upper(regexp_replace(en.nombre, '[\n\r\t,;“”]+', ' ', 'g')) AS entidad,
    NULL AS seccional,
    COALESCE(fen.tipo_entidad_id,-1) tipo_entidad_id,
    te.nombre tipo_entidad,
    btrim(sp.primer_apellido || '') AS primer_apellido,
    COALESCE(sp.segundo_apellido, '') AS segundo_apellido,
    btrim((sp.primer_nombre || ' ') || COALESCE(sp.segundo_nombre, '')) AS nombres,
    tr.nivel,
    tr.denominacion AS empleo,
    tr.codigo,
    tr.grado,
    tr.numero_radicado AS radicado,
    tr.fecha_radicado,
    ta.id AS tipo_anotacion_id,
    ta.nombre AS tipo_anotacion,
    regexp_replace(ts.nombre, '[\n\r\t,;“”]+', ' ', 'g') AS tipo_solicitud,
    tc.nombre AS tipo_concepto,
    re.fecha_resolucion,
    re.numero_resolucion,
    an.fecha_anotacion
    FROM rpca.tramite tr
    LEFT JOIN ( --inner
      SELECT DISTINCT ON (anotacion.tramite_id) anotacion.tramite_id,
      anotacion.id,
      anotacion.fecha_anotacion
      FROM rpca.anotacion
      GROUP BY anotacion.tramite_id, anotacion.id, anotacion.fecha_anotacion
      ORDER BY anotacion.tramite_id, anotacion.id DESC
    ) an ON tr.id = an.tramite_id
    LEFT JOIN rpca.entidad en ON tr.entidad_id = en.id
    LEFT JOIN fcd2.entidad fen ON en.entidad_maestra = fen.id
    LEFT JOIN fcd2.tipo_entidad te ON (fen.tipo_entidad_id = te.id)
    LEFT JOIN rpca.servidor_publico sp ON tr.servidor_publico_id = sp.id
    LEFT JOIN fcd2.tipo_documento_identificacion td ON sp.tipo_identificacion_id = td.id
    LEFT JOIN rpca.tipo_solicitud ts ON tr.tipo_solicitud_id = ts.id
    LEFT JOIN rpca.tipo_concepto tc ON tr.tipo_concepto_id = tc.id
    JOIN rpca.tipo_anotacion ta ON ts.tipo_anotacion_id = ta.id AND ta.id <> 4
    LEFT JOIN (
      SELECT DISTINCT ON (rt.tramite_id) rt.tramite_id,
      re_1.fecha_resolucion,
      re_1.numero_resolucion
      FROM rpca.resolucion_tramite rt
      JOIN rpca.resolucion re_1 ON rt.resolucion_id = re_1.id
      ORDER BY rt.tramite_id, re_1.fecha_resolucion DESC
      ) re ON tr.id = re.tramite_id
    WHERE tr.tipo_concepto_id = 1
  UNION
  SELECT  --simo1
  vr.cedula::bigint AS mi_cedula,
  'CC' AS tipodoc,
  CASE vr.fuente WHEN 'RPCA-CNSC' THEN 0 WHEN 'CNSC' THEN 1 WHEN 'DAFP' THEN 2 WHEN 'CONTRALORIA' THEN 3 WHEN 'EXTINTAS' THEN 4 END AS mi_fuente,
  vr.fuente,
  vr.id_rpca_fuente,
  CASE WHEN fen.entidad_madre_id IS NOT NULL THEN fen.entidad_madre_id ELSE COALESCE(fen.id,-1) END AS fcd_entidad_id,
  CASE WHEN fcd_entidad_id IS NULL THEN vr.nit ELSE fen.nit::varchar END AS nit,
  CASE WHEN fcd_entidad_id IS NULL THEN btrim(upper(upper(regexp_replace(vr.nombre_entidad, '[\n\r\t,;“”]+', ' ', 'g')))) ELSE upper(regexp_replace(fen.nombre, '[\n\r\t,;“”]+', ' ', 'g')) END AS nombre_entidad,
  vr.nombre_seccional,
  CASE WHEN fcd_entidad_id IS NULL THEN CASE WHEN vr.nombre_entidad ILIKE 'SECRETA' AND vr.nombre_entidad ILIKE 'EDUCAC' THEN 16 ELSE -1 END ELSE COALESCE(fen.tipo_entidad_id,-1) END AS tipo_entidad_id,
  te.nombre tipo_entidad,
  btrim(upper(vr.primer_apellido)) AS primer_apellido,
  COALESCE(upper(vr.segundo_apellido), '') AS segundo_apellido,
  btrim(upper(vr.nombres)) AS nombres,
  vr.nombre_nivel,
  btrim(upper(vr.nombre_empleo)) AS nombre_empleo,
  vr.codigo_empleo,
  vr.grado_empleo,
  vr.radicado,
  vr.fecha_radicado::date AS fecha_radicado,
  CASE WHEN COALESCE(upper(nombre_tipotramite),'') IN ('CANCELADA','CANCELACION',
  'CANCELACIÓN POR MUERTE','RETIRO','RETIRO POR NOMB. ORDIN,PROV,TRAB.OF','RETIRO POR REVOCATORIA DEL NOMBRAMIENTO','RETIRO POR CLAUSURA DEFINITIVA DEL ESTABLECIMIENTO','RETIRO POR SUPRESION DEL EMPLEO',
  'RETIRO POR ABANDONO DEL CARGO','RETIRO ACUERDO 031','RETIRO POR EDAD','RETIRO POR DESTITUCION','RETIRO POR INVALIDEZ','RETIRO POR JUBILACION','RETIRO POR RENUNCIA','RETIRO POR PENSION','RETIRO POR INSUBSISTENCIA',
  'RETIRO POR PENSION DE INVALIDEZ ABSOLUTA','CANCELACIÓN DEL REGISTRO','RETIRO POR MUERTE','CANCELACIÓN','CALIF. INSATISF. RES. 331/95') THEN 3 
  WHEN COALESCE(upper(nombre_tipotramite),'') IN ('INSCRIPCIÓN','INSCRIPCIÓN EN CARRERA ADMINISTRATIVA','INSCRIPCION POR DECRETO 583/84 REQUISITOS MANUAL ESPECIF','INSCRIPCION POR REQUISITOS MANUAL ESPECIFICO LEY 61/87',
  'INSCRIPCION','INSCRIPCION POR ESCALAFON SIN DEFINIR MODO','INSCRIPCION POR CONCURSO ART. 42 DCTO. 2400/68','INSCRIPCION POR ACUERDO 12/87','INSCRIPCION ORDINARIA','INSCRIPCIÓN EXTRAORDINARIA','INSCRIPCIÓN ORDINARIA',
  'INSCRIPCION POR ANTIG. 5 O MAS ANOS SERV.ENTID.LEY 61/87','INSCRIPCION POR REQUISITOS DEL MANUAL GENERAL LEY 61/87','INSCRIPCION POR DECRETO 583/84 REQUISITOS MANUAL GENERAL','INSCRIPCION POR DCTO.583/84 COMPENSACION ESTUDIOS EXPERI',
  'INSCRIPCION POR DCTO.583/84 COMPENSACION POR ANTIGUEDAD','INSCRIPCION POR COMPENSAC. ESTUDIOS Y EXPER. LEY 61/87','INSCRIPCION EXTRAORDINARIA','INSCRIPCION POR PRUEBAS SELECCION DASC LEY 61/87','INSCRIPCION POR VALIDACION DEL CURSO',
  'INSCRIPCION POR EGRESADO ESAP','INSCRIPCION POR DCTO.583/84 COMPENSA. ESTUD.CURSOS CAPA.','INSCRIPCION DISTRITO','INSCRIPCIÓN POR SENTENCIA JUDICIAL','EXTRAORDINARIA','ORDINARIA') THEN 1
  WHEN COALESCE(upper(nombre_tipotramite),'') IN ('ACTUALIZACIÓN POR INCORPORACIÓN','ACTUALIZACIÓN POR ASCENSO EVALUACIÓN SSEMI','ACTUALIZACIÓN POR AJUSTE DE NOMENCLATURA','ACTUALIZACION POR INCORPORACION',
  'ACTUALIZACIÓN POR ASCENSO','ACTUALIZACION ORDINARIA','ACTUALIZACIÓN','ACTUALIZACIÓN POR AJUSTE ESCALA SALARIAL','ACTUALIZACION POR INCORPORACION A LA PLANTA DE PERSONAL','ACTUALIZACION POR CONCURSO',
  'ACTUALIZACION','CARRERA ADMINISTRATIVA','ACTUALIZACION POR ASCENSO MEJOR EMPLEADO','ACTUALIZACIÓN POR CONCURSO','ACTUALIZACIÓN POR SENTENCIA JUDICIAL','ACTUALIZACIÓN POR REINCORPORACIÓN',
  'ACTUALIZACIÓN POR MODIFICACIÓN DE PLANTA','CARRERA ORDINARIA','ORD.','CARRERA EXTRORDINARIA','ACTUALIZACION POR TRASLADO DENTRO DE LA MISMA ENTIDAD','ACTUALIZACIÓN POR TRASLADO','SE ACTUALIZA',
  'ACTUALIZACION POR REVINCULACION') THEN 2
  WHEN COALESCE(upper(nombre_tipotramite),'') LIKE '%CORREC%' THEN 6 ELSE -1 END tipo_anotacion_id,
  btrim(upper(vr.nombre_tipotramite)) AS nombre_tipotramite,
  NULL AS tipo_solicitud,
  vr.estado_tramite,
  vr.fecha_resolucion::date AS fecha_resolucion,
  vr.numero_resolucion,
  COALESCE(vr.fecha_resolucion, vr.fecha_aprobacion_registro, '1900-01-01 00:00:00'::timestamp without time zone)::date AS mi_fecha
  FROM rpca.vista_rpca_completa vr
  LEFT JOIN fcd2.entidad fen ON (vr.fcd_entidad_id = fen.id)
  LEFT JOIN fcd2.tipo_entidad te ON (fen.tipo_entidad_id = te.id)
  WHERE ((vr.fuente = 'CNSC' AND vr.estado_tramite = 'Aprobado') OR vr.fuente <> 'CNSC')
  AND COALESCE(vr.tipo_concepto, '') <> 'No competencia de la CNSC' 
  AND COALESCE(vr.nombre_tipotramite, '') NOT IN ('INICIO DE COMISIÓN LNYR', 'PRORROGA COMISIÓN LNYR', 'Comisión de Servicios', 'Terminación Comisión en Empleo de LNyR o PF', 'Prórroga Comisión en Empleo de LNyR o PF', 'Inicio Comisión en Empleo de LNyR o PF')
  ) rpca
) sub_rn
WHERE TRUE
    """
  df = fConsultaScript(conx()[0], query)
  return df

# Ultima Anotacion de RPCA
def CensoRpcaAnotacionesUltima(conx):
  query=r"""
  SELECT se.id servidor_id, vw.*
  FROM censo.servidor se
  LEFT JOIN rpca.vw_ultima_anotacion_rpca vw ON (se.identificacion::int8 = vw.numero_identificacion)
  WHERE se.es_correcto = 'S'
  """
  df = fConsultaScript(conx()[0], query)
  return df

# Todas Anotaciones de RPCA
def CensoRpcaAnotacionesTodas(conx):
  query=r"""
  SELECT se.id servidor_id, vw.*
  FROM censo.servidor se
  LEFT JOIN rpca.vw_anotaciones_rpca vw ON (se.identificacion::int8 = vw.numero_identificacion)
  WHERE se.es_correcto = 'S'
  """
  df = fConsultaScript(conx()[0], query)
  return df

# Coinciden Censo 24 y 25
def Censo_24_25(conx):
  query=r"""
  SELECT
  s1.identificacion, 1 cruza_ambos
  FROM censo.servidor s1
  JOIN censo.archivo a1 ON s1.archivo_id = a1.id AND a1.censo_id = 1
  JOIN censo.entidad e1 ON a1.entidad_id = e1.id
  JOIN censo.servidor s2 ON s1.identificacion = s2.identificacion AND s1.es_correcto = 'S' AND s2.es_correcto = 'S'
  JOIN censo.archivo a2 ON s2.archivo_id = a2.id AND a2.censo_id = 2
  JOIN censo.entidad e2 ON a2.entidad_id = e2.id
  """
  df = fConsultaScript(conx()[0], query)
  return df

def vw_ultima_anotacion_rpca(conx):
  df = fConsultaScript(conx()[0], "SELECT * FROM rpca.vw_ultima_anotacion_rpca")
  return df
