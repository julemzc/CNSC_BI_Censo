#Librerias
import pandas as pd
import pandas.io.sql as psql
import numpy as np
import math
import re
import os
import psycopg2
from psycopg2 import sql
from datetime import datetime, date
from unidecode import unidecode
import logging
import warnings
import yaml
warnings.filterwarnings('ignore')

#from sqlalchemy.types import String, Integer, Date, Float, BOOLEAN, BIGINT
#from sqlalchemy import create_engine, MetaData, Table, Column, PrimaryKeyConstraint
#from sqlalchemy.ext.declarative import declarative_base

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_config(config_file='src/config.yaml'):
    with open(config_file, 'r', encoding='utf-8') as file:
        return yaml.safe_load(file)

# log de ejecución
def lprint(mensaje, log_dir="./logs/"):
    log_file = log_dir + "log_" + datetime.now().strftime('%Y%m%d') + ".txt"
    log = datetime.now().strftime('%Y-%h-%d-%H:%M:%S') + ', ' + mensaje + '\n'
    print(log)
    logger.info(log)
    with open(log_file, "a") as f:
        f.write(log)

## Abrir y cerrar conexiones
def abrirConexion(conn_name):
    config = load_config().get(conn_name, {})
    try:
        lprint(f"Conectando a: {config.get('host', 'host no especificado')}")
#        return create_engine('postgresql+psycopg2://'+miUser+':'+miPass+'@'+miHost+':'+miPort+'/'+miDB)
        conn = psycopg2.connect(
            user=config['user'],
            password=config['pass'],
            host=config['host'],
            port=config['port'],
            database=config['db']
        )
        return conn, config['schema']
    except psycopg2.Error as e:
        lprint(f" Error al conectar con PostgreSQL ({conn_name}): {e}")
        return None, None

def cerrarConexion(conexion):
    try:
        if(conexion):
            conexion.close()
    except Exception as e:
        print(e)

## Conexión a Bases de Datos
def openSimo():
    return abrirConexion('conn_simo')

def openWayu():
    return abrirConexion('conn_wayu')

def openSiep():
    return abrirConexion('conn_siep')


def fResultadosExcel(df, nombre):
    with pd.ExcelWriter(nombre+".xlsx", engine="xlsxwriter") as writer:
        df.to_excel(writer, sheet_name="BASE", index=False)
    lprint("Excel con los datos creado "+nombre+".xlsx")

## Función que retorna los resultados de una consulta
def fConsultaScript(conx, query):
  dfS = None
  try:
    dfS = pd.read_sql(query, conx)
    print(datetime.now(),"DF Query Consultado from ",re.search(r'\bFROM\s+(\w+)', query, re.IGNORECASE).group(1))
  except Exception as e:
    res = str(e)
 # finally:
#    cerrarConexion(conx)
  return dfS


## Función que retorna el dataframe de una tabla
def fConsultaTabla(conexion, esquema, tabla):
    query = "SELECT * FROM " + esquema + "." + tabla
    df = fConsultaScript(conexion, query)
    if isinstance(df, pd.DataFrame):
        for columna in ['created_date','last_modified_date','created_by_id','last_modified_by_id']:
            if columna in df.columns:
                df.drop(columna, axis=1, inplace=True)
    return df

# función de control de nulidades
def rDatoNulo(val):
    if pd.isna(val):
        return None
    return val

## Función que inserta en una tabla de la BD (registro por registro)
def fInsertaRegistros(conexion, esquema, tabla, df):
    cursor = conexion.cursor()
    cols = ",".join([str(i) for i in df.columns.tolist()])
    for i, row in df.iterrows():
        sql = "INSERT INTO " + esquema + "." + tabla + " (" +cols+ ") VALUES (" + "%s,"*(len(row)-1) + "%s)"
#        print(sql, tuple(row))
        cursor.execute(sql, tuple(map(rDatoNulo, row)))
    conexion.commit()
    cerrarConexion(conexion)
    print(datetime.now(),"Datos insertados en tabla "+ esquema + "." +tabla)


## Función que ejecuta una acción de la BD
def fEjecutaScript(conexion,script):
    cursor = conexion.cursor()
    cursor.execute(script)
    conexion.commit()
    cerrarConexion(conexion)
    print(datetime.now(),"Ejecutar script")


## Retorna consulta de una columna en una lista
def fRetornaLista(conexion,query):
    dfLista = fConsultaScript(conexion,query)
    print(dfLista.shape)
    ListaS = "'" + "','".join(dfLista.iloc[:, 0].astype(str)) + "'"
    return ListaS

## Función que lee el Excel y lo convierte a un dataframe
def fLeerExcel(ruta, libro, hoja, fila1):
    return pd.read_excel(ruta + libro, sheet_name=hoja, header=fila1, dtype=str)

# retirar tildes
def rRetirarTildes(texto):
    if pd.isna(texto):
        return ""
    texto = unidecode(str(texto).strip().upper())
    texto = re.sub(r'[^A-Z0-9 ]', ' ', texto)
    texto = re.sub(r'\s+', ' ', texto).strip()
    return texto

# limpiar texto
def rLimpiar_texto(value):
    value = str(value).strip()
    if value == '' or value == str(np.nan):
        value = None
    value = str(value).upper()
    return value

# Pasar los vacios a nulos, se usa con df[[col]].applymap(rVaciosNulos)
def rVaciosNulos(valor):
    valor = re.sub(r'[\n\r\t,]+', ' ', valor).strip() if isinstance(valor, str) else valor
    return None if valor == '' else valor


## Corregir columna de int
def fCorregirInt(columna,es_nulo=False):
    col = columna.astype(str).str.strip().apply(
      lambda x: int(float(re.sub(r'[^\d.-]', '', x))) if re.sub(r'[^\d.-]', '', x) != '' else (pd.NA if es_nulo else -1))
    if es_nulo:
        col = col.astype('Int64')
    else:
        col = col.astype('int32' if col.max() < pow(2, 30) else 'int64')
    return col

# Corregir columna de date
def fCorregirDate(columna):
    columna = columna.astype(str).str[:10]
    col = pd.to_datetime(columna, format='%d/%m/%Y', errors='coerce')
    mask = col.isna()
    if mask.any():
        col[mask] = pd.to_datetime(columna[mask], format='%Y-%m-%d', errors='coerce')
    return col

# Convertir a string
def fCorregirString(columna):
    try:
        col = pd.to_datetime(columna).dt.strftime('%Y-%m-%d')
    except (ValueError, TypeError):
        col = columna.astype(str)
    return col


## Ajusta los tipos de datos de las columnas
def fAsignaTipos(df, dtDict=None):
    dty = df.dtypes.to_dict()
    #Asigna los tipos de datos sqlAlchemy
    for col in dty:
        if dtDict is not None and dtDict.get(col,None) is not None:
                dty[col] = dtDict[col]
        else:
            if dty[col] == object:
                largo = rTecho(df[col].str.len().max())
                dty[col] = String(largo)
            if dty[col] == np.dtype('datetime64[ns]'):
                dty[col] = Date
            if dty[col] == np.dtype('bool'):
                dty[col] = BOOLEAN
            if dty[col] in ([int, np.dtype('int64'), np.dtype('float64')]):
                if df[round(df[col].fillna(0)) != df[col].fillna(0)][col].count() > 0:
                    dty[col] = Float(precision=32, decimal_return_scale=None)
                else:
                    if df[col].max() < pow(2,30):
                        dty[col] = Integer
                    else:
                        dty[col] = BIGINT
        print(col, dty[col])
    return dty


def fResultadosExcel(df, nombre):
    with pd.ExcelWriter("output/"+nombre+".xlsx", engine="xlsxwriter") as writer:
        df.to_excel(writer, sheet_name="BASE", index=False)
    lprint("Excel con los datos creado "+nombre+".xlsx")
  

def rangoCalificacion(col):
    condiciones = [ col >= 90, (col >= 70) & (col < 90), (col >= 50) & (col < 70), (col >= 30) & (col < 50), col < 30]
    valores = ['1.Idéntico','2.Coincide','3.Revisar','4.Dudoso','5.NO coincide']
    return np.select(condiciones, valores, default='-1.NO Dato')

