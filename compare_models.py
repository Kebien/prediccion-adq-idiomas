import pandas as pd
import numpy as np
import xgboost as xgb
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score

# IMPORTAMOS LA LÓGICA MODULAR (Reutilización de código = Buenas prácticas)
from src.funciones import preparar_datos_entrenamiento

def comparar_modelos_cv():
    print("--- COMPARATIVA RIGUROSA (CROSS-VALIDATION 5-FOLDS) ---")

    # 1. Cargar Datos
    ruta_datos = 'DATA/Dataset_Clean.csv'
    if not os.path.exists(ruta_datos):
        print(f"ERROR: No se encuentra {ruta_datos}")
        return
    
    df_clean = pd.read_csv(ruta_datos)

    # 2. Obtener datos preparados
    # Nota: Solo necesitamos los sets de entrenamiento balanceados para la competencia
    print("Preparando y balanceando datos...")
    X_train_bal, X_test, y_train_bal, y_test = preparar_datos_entrenamiento(df_clean)

    # Definimos los competidores
    X_competencia = X_train_bal
    y_competencia = y_train_bal

    # 3. Configurar Modelos
    modelo_rf = RandomForestClassifier(
        n_estimators=200, 
        max_depth=5, 
        random_state=42
    )

    modelo_xgb = xgb.XGBClassifier(
        objective='multi:softmax', 
        num_class=3, 
        n_estimators=100, 
        learning_rate=0.1, 
        max_depth=4, 
        random_state=42, 
        eval_metric='mlogloss'
    )

    # 4. Ejecutar Cross-Validation
    print("\nCalculando puntajes para Random Forest...")
    scores_rf = cross_val_score(modelo_rf, X_competencia, y_competencia, cv=5, scoring='accuracy')

    print("Calculando puntajes para XGBoost...")
    scores_xgb = cross_val_score(modelo_xgb, X_competencia, y_competencia, cv=5, scoring='accuracy')

    # 5. Imprimir Resultados
    print("\n" + "="*40)
    print("       TABLA DE RESULTADOS FINAL       ")
    print("="*40)
    print(f"Random Forest: {np.mean(scores_rf):.2%} (Desv. Std: +/- {np.std(scores_rf):.2%})")
    print(f"XGBoost:       {np.mean(scores_xgb):.2%} (Desv. Std: +/- {np.std(scores_xgb):.2%})")
    print("-" * 40)

    if np.mean(scores_xgb) > np.mean(scores_rf):
        print(">> GANADOR: XGBoost 🏆")
    else:
        print(">> GANADOR: Random Forest 🏆")

if __name__ == "__main__":
    comparar_modelos_cv()