import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from src.config import COLUMNAS_ENCUESTA

def mostrar_analisis_visual():
    try:
        df = pd.read_csv('DATA/Datos_RAW.csv')
    except FileNotFoundError:
        print("Error: No se encuentra DATA/Datos_RAW.csv")
        return

    df = df.drop(columns=['Marca temporal'], errors='ignore')
    
    if len(df.columns) == len(COLUMNAS_ENCUESTA):
        df.columns = COLUMNAS_ENCUESTA
    else:
        print(f"Advertencia: El CSV tiene {len(df.columns)} columnas, pero se esperaban {len(COLUMNAS_ENCUESTA)}.")
        print("Se usarán los nombres originales del archivo.")


    # 1. Mapa de Calor de Nulos
    print("1. Generando Mapa de Nulos...")
    plt.figure(figsize=(8, 4))
    sns.heatmap(df.isnull(), cbar=False, cmap='viridis', yticklabels=False)
    plt.title('Datos Faltantes')
    plt.show() 

    # 2. Frecuencia de Facultades
    if 'Facultad' in df.columns:
        print("2. Generando Gráfica de Facultades...")
        plt.figure(figsize=(10, 6))
        df['Facultad'].value_counts().head(15).plot(kind='barh', color='salmon')
        plt.title('Datos Variantes de "Facultad" (RAW)')
        plt.xlabel('Frecuencia')
        plt.grid(axis='x', linestyle='--', alpha=0.5)
        plt.show()

    # 3. Costos
    if 'Monto_Pagado' in df.columns:
        print("3. Generando Gráfica de Costos...")
        plt.figure(figsize=(10, 8))
        df['Monto_Pagado'].value_counts().head(20).plot(kind='barh', color='skyblue')
        plt.title('Costos Mezcla')
        plt.grid(axis='x', linestyle='--', alpha=0.7)
        plt.show()

    # 4. Variantes Únicas
    print("4. Generando Gráfica de Variantes Únicas...")
    plt.figure(figsize=(12, 6))
    df.nunique().plot(kind='bar', color='purple')
    plt.title('Respuestas Únicas')
    plt.xticks(rotation=90, fontsize=8)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    mostrar_analisis_visual()