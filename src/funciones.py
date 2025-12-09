import pandas as pd
import re
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.utils import resample

from src.config import (
    REGLAS_FACULTAD, REGLAS_CARRERA, REGLAS_APPS,
    REGLAS_PAIS, REGLAS_IDIOMA
)

# ==========================================
# 1. HERRAMIENTAS AUXILIARES
# ==========================================

def normalizar(texto):
    if pd.isna(texto) or str(texto).strip() == "": return ""
    txt = str(texto).lower()
    return txt.replace('á','a').replace('é','e').replace('í','i').replace('ó','o').replace('ú','u').replace('ñ','n')

def clasificar_unica(texto, reglas):
    txt = normalizar(texto)
    if not txt: return "no_especificado"
    for categoria, keywords in reglas.items():
        if any(key in txt for key in keywords):
            return categoria
    return "otra"

def extraer_multiples(texto, reglas):
    txt = normalizar(texto)
    if not txt: return "ninguno"
    encontradas = []
    for categoria, keywords in reglas.items():
        if any(key in txt for key in keywords):
            encontradas.append(categoria)
    if not encontradas: return "otro"
    return ", ".join(encontradas)

def extraer_numero(texto):
    """Devuelve un float limpio."""
    if pd.isna(texto): return 0.0
    s = normalizar(texto)
    if 'cero' in s or 'ninguno' in s or 'no' == s: return 0.0
    
    # BUSCAMOS NUMEROS
    numeros = re.findall(r'\d+', s.replace(',', ''))
    
    # CORRECCIÓN DE SEGURIDAD:
    if not numeros: return 0.0
    # Devolvemos el promedio de los números encontrados
    return sum([float(n) for n in numeros]) / len(numeros)

def limpiar_semestre(texto):
    """Devuelve un int limpio."""
    if pd.isna(texto): return 0
    s = normalizar(texto)
    mapa_numeros = {
        'primero': 1, 'primer': 1, '1ro': 1, 'segundo': 2, '2do': 2,
        'tercero': 3, 'tercer': 3, '3ro': 3, 'cuarto': 4, '4to': 4,
        'quinto': 5, '5to': 5, 'sexto': 6, '6to': 6,
        'septimo': 7, '7mo': 7, 'octavo': 8, '8vo': 8,
        'noveno': 9, '9no': 9, 'decimo': 10, '10mo': 10
    }
    for clave, valor in mapa_numeros.items():
        if clave in s: return valor
    
    numeros = re.findall(r'\d+', s)
    
    # CORRECCIÓN DE SEGURIDAD:
    # Aseguramos devolver el primer elemento 'numeros[0]' convertido a int
    return int(numeros[0]) if numeros else 0

def limpiar_zona(texto):
    s = normalizar(texto)
    if not s: return "no_especificado"
    if 'cent' in s: return 'centro'
    if 'sur' in s: return 'sur'
    if 'nor' in s: return 'norte'
    if 'oes' in s: return 'oeste'
    if 'est' in s: return 'este'
    return "otra"

def limpiar_si_no(texto):
    s = normalizar(texto)
    if not s: return "no_especificado"
    if 'si' in s: return 'si'
    if 'no' in s: return 'no'
    return "no_especificado"
 
def procesar_limpieza_completa(df):
    df = df.copy()


    df['Facultad'] = df['Facultad'].apply(lambda x: clasificar_unica(x, REGLAS_FACULTAD))
    df['Carrera'] = df['Carrera'].apply(lambda x: clasificar_unica(x, REGLAS_CARRERA))
    df['Nombre_Apps'] = df['Nombre_Apps'].apply(lambda x: extraer_multiples(x, REGLAS_APPS))
    df['Pais_Destino'] = df['Pais_Destino'].apply(lambda x: extraer_multiples(x, REGLAS_PAIS))

    for col in ['Idioma_Infancia', 'Nombre_Segundo_Idioma', 'Idioma_Fuerte']:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: extraer_multiples(x, REGLAS_IDIOMA))

    if 'Zona_Residencia' in df.columns:
        df['Zona_Residencia'] = df['Zona_Residencia'].apply(limpiar_zona)
    
    cols_si_no = ['Habla_Segundo_Idioma', 'Familia_Extranjero', 'Tomo_Cursos',
                  'Pago_Cursos', 'Usa_Apps', 'Interes_Posgrado']
    for col in cols_si_no:
        if col in df.columns:
            df[col] = df[col].apply(limpiar_si_no)

    for col in ['Pais_Origen', 'Nivel_Educativo', 'Area_Estudio']:
        if col in df.columns:
            df[col] = df[col].apply(normalizar)
 
    
    # 1. Monetarios y Conteos (Usan extraer_numero)
    df['Monto_Pagado'] = df['Monto_Pagado'].apply(extraer_numero).astype(int)
    df['Cant_Cursos'] = df['Cant_Cursos'].apply(extraer_numero).astype(int)
    
    # 2. Semestre (Usa lógica especial)
    df['Semestre'] = df['Semestre'].apply(limpiar_semestre).astype(int)
    
    # 3. Resto de numéricos (Forzamos conversión porque en App vienen como texto "10")
    cols_num_directas = ['Edad', 'Anios_Estudio', 'Horas_Consumo', 'Motivacion', 'Autoeval_Nivel', 'Dias_Apps']
    
    for col in cols_num_directas:
        if col in df.columns:
            # 'coerce' convierte errores a NaN, fillna(0) pone ceros donde falló
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            
    # Convertimos explícitamente a int para evitar problemas
    df['Edad'] = df['Edad'].astype(int)

    # --- C. Imputación de Nulos ---
    basura = ['otro', 'otra', 'no_especificado', 'nan', '']
    opcionales = ['Nombre_Apps', 'Pais_Destino', 'Idioma_Infancia', 
                  'Nombre_Segundo_Idioma', 'Idioma_Fuerte']
    obligatorias = ['Facultad', 'Carrera', 'Zona_Residencia', 
                    'Pais_Origen', 'Nivel_Educativo', 'Area_Estudio',
                    'Tomo_Cursos', 'Pago_Cursos', 'Familia_Extranjero', 
                    'Usa_Apps', 'Habla_Segundo_Idioma', 'Interes_Posgrado']
     
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].replace(basura, np.nan)
 
    for col in obligatorias:
        if col in df.columns:
            val = df[col].mode()[0] if not df[col].mode().empty else 'no_especificado'
            df[col] = df[col].fillna(val)
 
    for col in opcionales:
        if col in df.columns:
            df[col] = df[col].fillna('ninguno')

    # Lógica inteligente
    if 'Edad' in df.columns:
        edades_validas = df[df['Edad'] > 0]['Edad']
        prom_edad = int(edades_validas.mean()) if not edades_validas.empty else 20
        df['Edad'] = df['Edad'].replace(0, prom_edad)

    if 'Semestre' in df.columns: 
        sems_validos = df[df['Semestre'] > 0]['Semestre']
        med_sem = int(sems_validos.median()) if not sems_validos.empty else 1
        df['Semestre'] = df['Semestre'].replace(0, med_sem)

    # Rellenar resto de numéricos con mediana
    cols_numericas = ['Motivacion', 'Autoeval_Nivel', 'Monto_Pagado', 
                      'Cant_Cursos', 'Anios_Estudio', 'Horas_Consumo']
    for col in cols_numericas:
        if col in df.columns:
            mediana = df[col].median() if not df[col].isnull().all() else 0
            df[col] = df[col].fillna(mediana)
            
    return df

 

def generar_variables_nuevas(df):
    df = df.copy() 

    df['Edad'] = df['Edad'].replace(0, 1) 
    df['Velocidad_Carrera'] = df['Semestre'] / df['Edad']
    df['Factor_Inmersion'] = df['Horas_Consumo'] * df['Dias_Apps']
    df['Historial_Aprendizaje'] = df['Anios_Estudio'] + (df['Cant_Cursos'] * 0.5)
     
    contar = lambda x: str(x).count(',') + 1 if str(x) not in ['ninguno', 'nan', ''] else 0
    df['General_Num_Apps'] = df['Nombre_Apps'].apply(contar)
    df['General_Num_Idiomas'] = df['Idioma_Fuerte'].apply(contar)
     
    def es_poliglota(row):
        habla = 1 if str(row.get('Habla_Segundo_Idioma','')).lower() in ['si', '1'] else 0
        fam = 1 if str(row.get('Familia_Extranjero','')).lower() in ['si', '1'] else 0
        return 1 if (habla and fam) else 0

    df['Perfil_Poliglota'] = df.apply(es_poliglota, axis=1)
 
    if 'Facultad' in df.columns and 'Carrera' in df.columns:
        df['Contexto_Academico'] = df['Facultad'] + "_" + df['Carrera']
    
    if 'Pais_Origen' in df.columns and 'Zona_Residencia' in df.columns:
        df['Ubicacion_Geografica'] = df['Pais_Origen'] + "_" + df['Zona_Residencia']
    
    return df

 
def preparar_datos_entrenamiento(df_clean): 
    df_eng = generar_variables_nuevas(df_clean)
 
    cols_a_borrar = ['Facultad', 'Carrera', 'Pais_Origen', 'Zona_Residencia'] 
    df_eng.drop(columns=cols_a_borrar, inplace=True, errors='ignore')
 
    cols_multi = ['Nombre_Apps', 'Pais_Destino', 'Idioma_Infancia', 
                  'Nombre_Segundo_Idioma', 'Idioma_Fuerte']
    for col in cols_multi:
        if col in df_eng.columns:
            dummies_multi = df_eng[col].str.get_dummies(sep=', ')
            dummies_multi = dummies_multi.add_prefix(f"{col}_")
            df_eng = pd.concat([df_eng, dummies_multi], axis=1)
            df_eng.drop(columns=[col], inplace=True)
 
    cols_binarias = ['Habla_Segundo_Idioma', 'Familia_Extranjero', 'Tomo_Cursos', 
                     'Pago_Cursos', 'Usa_Apps', 'Interes_Posgrado']
    for col in cols_binarias:
        if col in df_eng.columns:
            df_eng[col] = df_eng[col].apply(lambda x: 1 if 'si' in str(x).lower() else 0)
 
    df_model = df_eng.copy()
    df_final = pd.get_dummies(df_model, drop_first=True)
 
    def clasificar_nivel(x):
        if x <= 5: return 0 
        elif x <= 8: return 1 
        else: return 2      

    if 'Autoeval_Nivel' in df_final.columns:
        df_final['Target_Class'] = df_final['Autoeval_Nivel'].apply(clasificar_nivel)
    
    X = df_final.drop(['Target_Class', 'Autoeval_Nivel'], axis=1, errors='ignore')
    y = df_final['Target_Class']
 
    regex = re.compile(r"\[|\]|<", re.IGNORECASE)
    X.columns = [regex.sub("_", col) if any(x in str(col) for x in set(('[', ']', '<'))) else col for col in X.columns]
 
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
 
    train_data = pd.concat([X_train, y_train], axis=1)
     
    clase_bajo = train_data[train_data.Target_Class == 0]
    clase_medio = train_data[train_data.Target_Class == 1]
    clase_alto = train_data[train_data.Target_Class == 2]
    
    n_mayoritaria = max(len(clase_bajo), len(clase_medio), len(clase_alto)) 
    
    clase_bajo_up = resample(clase_bajo, replace=True, n_samples=n_mayoritaria, random_state=42)
    clase_medio_up = resample(clase_medio, replace=True, n_samples=n_mayoritaria, random_state=42)
    clase_alto_up = resample(clase_alto, replace=True, n_samples=n_mayoritaria, random_state=42)
    
    train_balanced = pd.concat([clase_bajo_up, clase_medio_up, clase_alto_up])
    X_train_bal = train_balanced.drop('Target_Class', axis=1)
    y_train_bal = train_balanced['Target_Class']

    return X_train_bal, X_test, y_train_bal, y_test