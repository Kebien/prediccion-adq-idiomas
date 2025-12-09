import pandas as pd
from src.config import COLUMNAS_ENCUESTA
from src.funciones import procesar_limpieza_completa

def ejecutar_script_limpieza():
    print("--- INICIANDO SCRIPT DE LIMPIEZA ---")

    ruta_entrada = 'DATA/Datos_RAW.csv'
    ruta_salida = 'DATA/Dataset_clean.csv'

    try:
        print(f"Leyendo: {ruta_entrada}")
        df = pd.read_csv(ruta_entrada)
    except FileNotFoundError:
        print("ERROR: No se encontró el archivo RAW.")
        return

    df = df.drop(columns=['Marca temporal'], errors='ignore')
    
    if len(df.columns) == len(COLUMNAS_ENCUESTA):
        df.columns = COLUMNAS_ENCUESTA
        print("Columnas renombradas correctamente según configuración.")
    else:
        print(f"ADVERTENCIA: Cantidad de columnas ({len(df.columns)}) no coincide con config ({len(COLUMNAS_ENCUESTA)}).")

    df_limpio = procesar_limpieza_completa(df)

    df_limpio.to_csv(ruta_salida, index=False)
    print(f"--- ÉXITO: Base limpia guardada en {ruta_salida} ---")
    print(f"Dimensiones finales: {df_limpio.shape}")

if __name__ == "__main__":
    ejecutar_script_limpieza()