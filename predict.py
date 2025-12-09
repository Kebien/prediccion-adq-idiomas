import pandas as pd
import joblib
import numpy as np
import os

from src.funciones import procesar_limpieza_completa, generar_variables_nuevas

def cargar_modelo_rf():
    """Carga el modelo Random Forest y la lista de columnas entrenadas."""
    ruta_modelo = 'models/modelo_rf.pkl'
    ruta_cols = 'models/columnas_rf.pkl'
    
    if not os.path.exists(ruta_modelo) or not os.path.exists(ruta_cols):
        print(f"ERROR CRÍTICO: No se encuentran los archivos en 'models/'.")
        print("Ejecuta primero: python train_rf.py")
        return None, None
        
    print(f"Cargando modelo desde: {ruta_modelo}")
    model = joblib.load(ruta_modelo)
    cols = joblib.load(ruta_cols)
    return model, cols

def predecir_nuevo_alumno(diccionario_alumno):
    model, columnas_entrenamiento = cargar_modelo_rf()
    if model is None: return "Error en carga de modelo"

    df_raw = pd.DataFrame([diccionario_alumno])

    print("... Aplicando limpieza y fórmulas matemáticas ...")
    df_clean = procesar_limpieza_completa(df_raw)
    df_eng = generar_variables_nuevas(df_clean)

    cols_a_borrar = ['Facultad', 'Carrera', 'Pais_Origen', 'Zona_Residencia'] 
    df_eng.drop(columns=cols_a_borrar, inplace=True, errors='ignore')

    cols_multi = ['Nombre_Apps', 'Pais_Destino', 'Idioma_Infancia', 
                  'Nombre_Segundo_Idioma', 'Idioma_Fuerte']
    for col in cols_multi:
        if col in df_eng.columns:
            dummies = df_eng[col].str.get_dummies(sep=', ').add_prefix(f"{col}_")
            df_eng = pd.concat([df_eng, dummies], axis=1)
            df_eng.drop(columns=[col], inplace=True)

    cols_binarias = ['Habla_Segundo_Idioma', 'Familia_Extranjero', 'Tomo_Cursos', 
                     'Pago_Cursos', 'Usa_Apps', 'Interes_Posgrado']
    for col in cols_binarias:
        if col in df_eng.columns:
            df_eng[col] = df_eng[col].apply(lambda x: 1 if 'si' in str(x).lower() else 0)

    df_final = pd.get_dummies(df_eng)

    df_input = df_final.reindex(columns=columnas_entrenamiento, fill_value=0)

    print("... Calculando predicción ...")
    prediccion_numerica = model.predict(df_input)[0]
    
    niveles = {0: 'BAJO RIESGO', 1: 'MEDIO', 2: 'ALTO TALENTO'}
    resultado_texto = niveles.get(prediccion_numerica, "Desconocido")
    
    return resultado_texto
