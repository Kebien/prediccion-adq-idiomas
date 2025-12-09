import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def visualizar_datos_limpios():
    print("--- GENERANDO VISUALIZACIONES (DATOS LIMPIOS) ---")

    ruta_archivo = 'DATA/Dataset_Clean.csv'

    if not os.path.exists(ruta_archivo):
        print(f"ERROR: No se encuentra {ruta_archivo}.")
        print("Por favor, ejecuta primero 'python run_cleaning.py'")
        return

    df_clean = pd.read_csv(ruta_archivo)
    print(f"Datos cargados: {df_clean.shape}")

    sns.set(style="whitegrid")

    # --- 1. MAPA DE CALOR (Correlaciones) ---
    print("1. Generando Mapa de Calor...")
    cols_interes = ['Edad', 'Semestre', 'Monto_Pagado', 'Cant_Cursos', 
                    'Horas_Consumo', 'Dias_Apps', 'Motivacion', 'Autoeval_Nivel']
    
    # Filtramos columnas que sí existen para evitar errores
    cols_existentes = [c for c in cols_interes if c in df_clean.columns]
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(df_clean[cols_existentes].corr(), annot=True, cmap='coolwarm', fmt=".2f")
    plt.title('Mapa de Calor: ¿Qué variables están relacionadas?')
    plt.tight_layout()
    plt.show()

    # --- 2. DISTRIBUCIÓN DEL OBJECTIVO (NIVEL) ---
    if 'Autoeval_Nivel' in df_clean.columns:
        print("2. Generando Distribución del Nivel...")
        plt.figure(figsize=(8, 5))
        sns.histplot(df_clean['Autoeval_Nivel'], kde=True, color='teal', bins=10)
        plt.title('Distribución de Niveles de Autoevaluación')
        plt.xlabel('Nivel (0-10)')
        plt.ylabel('Cantidad de Alumnos')
        plt.tight_layout()
        plt.show()

    # --- 3. NIVEL POR FACULTAD (Boxplot) ---
    if 'Facultad' in df_clean.columns and 'Autoeval_Nivel' in df_clean.columns:
        print("3. Generando Desempeño por Facultad...")
        plt.figure(figsize=(12, 6))
        
        # Ordenamos las facultades de mayor a menor mediana
        orden = df_clean.groupby('Facultad')['Autoeval_Nivel'].median().sort_values(ascending=False).index
        
        sns.boxplot(
            x='Facultad', 
            y='Autoeval_Nivel', 
            data=df_clean, 
            order=orden, 
            hue='Facultad', 
            legend=False,   
            palette='viridis'
        )
        plt.xticks(rotation=45)
        plt.title('Desempeño por Facultad (Ordenado por Mediana)')
        plt.tight_layout()
        plt.show()

    # --- 4. IMPACTO DE APPS (Violin Plot) ---
    if 'Usa_Apps' in df_clean.columns and 'Autoeval_Nivel' in df_clean.columns:
        print("4. Generando Impacto de uso de Apps...")
        plt.figure(figsize=(8, 6))
        sns.violinplot(
            x='Usa_Apps', 
            y='Autoeval_Nivel', 
            data=df_clean, 
            hue='Usa_Apps', 
            legend=False,  
            palette='pastel'
        )
        plt.title('Impacto del uso de Apps en el Nivel')
        plt.tight_layout()
        plt.show()

if __name__ == "__main__":
    visualizar_datos_limpios()