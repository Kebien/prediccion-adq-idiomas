import pandas as pd
import re
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.utils import resample

# Importamos las reglas estáticas desde config
from src.config import (
    REGLAS_FACULTAD, REGLAS_CARRERA, REGLAS_APPS,
    REGLAS_PAIS, REGLAS_IDIOMA
)

# ==========================================
# 1. HERRAMIENTAS AUXILIARES (TOOLS)
# ==========================================

def normalizar(texto):
    """Limpia acentos, espacios y convierte a minúsculas."""
    if pd.isna(texto) or str(texto).strip() == "": return ""
    txt = str(texto).lower()
    return txt.replace('á','a').replace('é','e').replace('í','i').replace('ó','o').replace('ú','u').replace('ñ','n')

def clasificar_unica(texto, reglas):
    """Devuelve la PRIMERA categoría encontrada en el texto según las reglas."""
    txt = normalizar(texto)
    if not txt: return "no_especificado"
    for categoria, keywords in reglas.items():
        if any(key in txt for key in keywords):
            return categoria
    return "otra"

def extraer_multiples(texto, reglas):
    """Devuelve TODAS las categorías encontradas separadas por coma."""
    txt = normalizar(texto)
    if not txt: return "ninguno"
    encontradas = []
    for categoria, keywords in reglas.items():
        if any(key in txt for key in keywords):
            encontradas.append(categoria)
    if not encontradas: return "otro"
    return ", ".join(encontradas)

def extraer_numero(texto):
    """Limpia texto sucio y devuelve un float (ej: '$5,000' -> 5000.0)."""
    if pd.isna(texto): return 0.0
    s = normalizar(texto)
    if 'cero' in s or 'ninguno' in s or 'no' == s: return 0.0
    numeros = re.findall(r'\d+', s.replace(',', ''))
    if not numeros: return 0.0
    return sum([float(n) for n in numeros]) / len(numeros)

def limpiar_semestre(texto):
    """Convierte texto (1ro, quinto) a entero."""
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


# ==========================================
# 2. PIPELINE DE LIMPIEZA (ETL)
# ==========================================

def procesar_limpieza_completa(df):
    """
    Recibe el DataFrame Raw y aplica normalización e imputación de nulos.
    Retorna: DataFrame limpio listo para Feature Engineering.
    """
    df = df.copy() 

    # --- A. Normalización de Texto ---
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

    # --- B. Conversión Numérica ---
    df['Monto_Pagado'] = df['Monto_Pagado'].apply(extraer_numero).astype(int)
    df['Cant_Cursos'] = df['Cant_Cursos'].apply(extraer_numero).astype(int)
    df['Semestre'] = df['Semestre'].apply(limpiar_semestre).astype(int)
    # Edad temporalmente a int, los nulos se tratan abajo
    df['Edad'] = pd.to_numeric(df['Edad'], errors='coerce').fillna(0).astype(int)


    # --- C. Imputación de Nulos (Rellenado) ---
    basura = ['otro', 'otra', 'no_especificado', 'nan', '']
    opcionales = ['Nombre_Apps', 'Pais_Destino', 'Idioma_Infancia', 
                  'Nombre_Segundo_Idioma', 'Idioma_Fuerte']
    obligatorias = ['Facultad', 'Carrera', 'Zona_Residencia', 
                    'Pais_Origen', 'Nivel_Educativo', 'Area_Estudio',
                    'Tomo_Cursos', 'Pago_Cursos', 'Familia_Extranjero', 
                    'Usa_Apps', 'Habla_Segundo_Idioma', 'Interes_Posgrado']
    
    # Reemplazar basura textual por NaN real
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].replace(basura, np.nan)

    # Rellenar obligatorias con la MODA
    for col in obligatorias:
        if col in df.columns:
            if df[col].mode().empty:
                df[col] = df[col].fillna('no_especificado')
            else:
                moda = df[col].mode()[0]
                df[col] = df[col].fillna(moda)

    # Rellenar opcionales
    for col in opcionales:
        if col in df.columns:
            df[col] = df[col].fillna('ninguno')

    if 'Dias_Apps' in df.columns:
        df['Dias_Apps'] = df['Dias_Apps'].fillna(0)

    # Lógica inteligente para Edad (Media de valores válidos)
    if 'Edad' in df.columns:
        edades_validas = df[df['Edad'] > 0]['Edad']
        promedio_edad = int(edades_validas.mean()) if not edades_validas.empty else 20
        df['Edad'] = df['Edad'].replace(0, promedio_edad)
        df['Edad'] = df['Edad'].fillna(promedio_edad)

    # Lógica inteligente para Semestre (Mediana)
    if 'Semestre' in df.columns:
        sems_validos = df[df['Semestre'] > 0]['Semestre']
        mediana_semestre = int(sems_validos.median()) if not sems_validos.empty else 1
        df['Semestre'] = df['Semestre'].replace(0, mediana_semestre)
        df['Semestre'] = df['Semestre'].fillna(mediana_semestre)

    # Resto de numéricos con Mediana
    cols_numericas = ['Motivacion', 'Autoeval_Nivel', 'Monto_Pagado', 
                      'Cant_Cursos', 'Anios_Estudio', 'Horas_Consumo']
    for col in cols_numericas:
        if col in df.columns:
            mediana = df[col].median() if not df[col].isnull().all() else 0
            df[col] = df[col].fillna(mediana)
            
    return df


# ==========================================
# 3. FEATURE ENGINEERING (Generación de Variables)
# ==========================================

def generar_variables_nuevas(df):
    """Crea las columnas calculadas para el modelo."""
    df = df.copy()

    # 1. Variables Matemáticas
    df['Edad'] = df['Edad'].replace(0, 1) # Evitar división por cero
    df['Velocidad_Carrera'] = df['Semestre'] / df['Edad']
    df['Factor_Inmersion'] = df['Horas_Consumo'] * df['Dias_Apps']
    df['Historial_Aprendizaje'] = df['Anios_Estudio'] + (df['Cant_Cursos'] * 0.5)
    
    # 2. Conteos (Apps e Idiomas)
    contar = lambda x: str(x).count(',') + 1 if str(x) not in ['ninguno', 'nan', ''] else 0
    df['General_Num_Apps'] = df['Nombre_Apps'].apply(contar)
    df['General_Num_Idiomas'] = df['Idioma_Fuerte'].apply(contar)
    
    # 3. Perfil Políglota
    def es_poliglota(row):
        habla = 1 if str(row.get('Habla_Segundo_Idioma','')).lower() in ['si', '1'] else 0
        fam = 1 if str(row.get('Familia_Extranjero','')).lower() in ['si', '1'] else 0
        return 1 if (habla and fam) else 0

    df['Perfil_Poliglota'] = df.apply(es_poliglota, axis=1)

    # 4. Variables Compuestas (Crucial crearlas antes de borrar originales)
    if 'Facultad' in df.columns and 'Carrera' in df.columns:
        df['Contexto_Academico'] = df['Facultad'] + "_" + df['Carrera']
    
    if 'Pais_Origen' in df.columns and 'Zona_Residencia' in df.columns:
        df['Ubicacion_Geografica'] = df['Pais_Origen'] + "_" + df['Zona_Residencia']
    
    return df


# ==========================================
# 4. PREPARACIÓN PARA ENTRENAMIENTO (Modular)
# ==========================================

def preparar_datos_entrenamiento(df_clean):
    """
    Recibe el DataFrame limpio.
    Ejecuta: Feature Eng -> Dummies -> Split -> Balanceo (Upsampling).
    Retorna: X_train_bal, X_test, y_train_bal, y_test
    """
    # 1. Feature Engineering
    df_eng = generar_variables_nuevas(df_clean)

    # 2. Borrar columnas originales complejas (Ya extrajimos la info necesaria)
    cols_a_borrar = ['Facultad', 'Carrera', 'Pais_Origen', 'Zona_Residencia'] 
    df_eng.drop(columns=cols_a_borrar, inplace=True, errors='ignore')

    # 3. Multi-Hot Encoding (Listas separadas por coma)
    cols_multi = ['Nombre_Apps', 'Pais_Destino', 'Idioma_Infancia', 
                  'Nombre_Segundo_Idioma', 'Idioma_Fuerte']
    for col in cols_multi:
        if col in df_eng.columns:
            dummies_multi = df_eng[col].str.get_dummies(sep=', ')
            dummies_multi = dummies_multi.add_prefix(f"{col}_")
            df_eng = pd.concat([df_eng, dummies_multi], axis=1)
            df_eng.drop(columns=[col], inplace=True)

    # 4. Binarias (Si/No -> 1/0)
    cols_binarias = ['Habla_Segundo_Idioma', 'Familia_Extranjero', 'Tomo_Cursos', 
                     'Pago_Cursos', 'Usa_Apps', 'Interes_Posgrado']
    for col in cols_binarias:
        if col in df_eng.columns:
            df_eng[col] = df_eng[col].apply(lambda x: 1 if 'si' in str(x).lower() else 0)

    # 5. One Hot del resto
    df_model = df_eng.copy()
    df_final = pd.get_dummies(df_model, drop_first=True)

    # 6. Definir Target
    def clasificar_nivel(x):
        if x <= 5: return 0 
        elif x <= 8: return 1 
        else: return 2      

    if 'Autoeval_Nivel' in df_final.columns:
        df_final['Target_Class'] = df_final['Autoeval_Nivel'].apply(clasificar_nivel)
    
    X = df_final.drop(['Target_Class', 'Autoeval_Nivel'], axis=1, errors='ignore')
    y = df_final['Target_Class']

    # 7. Limpieza de nombres de columnas (Vital para XGBoost)
    # Reemplazamos caracteres especiales como [ ] < con guiones bajos
    regex = re.compile(r"\[|\]|<", re.IGNORECASE)
    X.columns = [regex.sub("_", col) if any(x in str(col) for x in set(('[', ']', '<'))) else col for col in X.columns]

    # 8. Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

    # 9. Balanceo (Upsampling)
    train_data = pd.concat([X_train, y_train], axis=1)
    
    clase_bajo = train_data[train_data.Target_Class == 0]
    clase_medio = train_data[train_data.Target_Class == 1]
    clase_alto = train_data[train_data.Target_Class == 2]
    
    # Igualamos a la clase mayoritaria
    n_mayoritaria = max(len(clase_bajo), len(clase_medio), len(clase_alto))
    
    clase_bajo_up = resample(clase_bajo, replace=True, n_samples=n_mayoritaria, random_state=42)
    clase_medio_up = resample(clase_medio, replace=True, n_samples=n_mayoritaria, random_state=42)
    clase_alto_up = resample(clase_alto, replace=True, n_samples=n_mayoritaria, random_state=42)
    
    train_balanced = pd.concat([clase_bajo_up, clase_medio_up, clase_alto_up])
    X_train_bal = train_balanced.drop('Target_Class', axis=1)
    y_train_bal = train_balanced['Target_Class']

    return X_train_bal, X_test, y_train_bal, y_test