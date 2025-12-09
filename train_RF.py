import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import os

from src.funciones import preparar_datos_entrenamiento

def entrenar_rf():
    print("--- ENTRENAMIENTO RANDOM FOREST ---")
    
    if not os.path.exists('DATA/Dataset_Clean.csv'):
        print("ERROR: Falta DATA/Dataset_Clean.csv")
        return
    df_clean = pd.read_csv('DATA/Dataset_Clean.csv')

    print("Preparando y balanceando datos...")
    X_train, X_test, y_train, y_test = preparar_datos_entrenamiento(df_clean)

    model = RandomForestClassifier(
        n_estimators=200, 
        max_depth=5, 
        random_state=42
    )

    # 4. Entrenar
    print("Entrenando...")
    model.fit(X_train, y_train)

    # 5. Evaluar
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    etiquetas = ['Bajo', 'Medio', 'Alto']
    
    print(f"\nRESULTADOS RANDOM FOREST (Accuracy: {acc:.2%})")
    print(classification_report(y_test, y_pred, target_names=etiquetas))

    # Gráficas
    plt.figure(figsize=(6, 5))
    sns.heatmap(confusion_matrix(y_test, y_pred), annot=True, fmt='d', cmap='Blues', xticklabels=etiquetas, yticklabels=etiquetas)
    plt.title('Matriz Confusión Random Forest')
    plt.show()

    # Importancia
    importancia = pd.DataFrame({'Variable': X_train.columns, 'Peso': model.feature_importances_}).sort_values(by='Peso', ascending=False).head(10)
    plt.figure(figsize=(10, 6))
    sns.barplot(x='Peso', y='Variable', data=importancia, palette='viridis')
    plt.title('Importancia Random Forest')
    plt.show()

    # 6. Guardar
    if not os.path.exists('models'): os.makedirs('models')
    joblib.dump(model, 'models/modelo_rf.pkl')
    joblib.dump(X_train.columns.tolist(), 'models/columnas_rf.pkl')
    print("Modelo guardado en models/modelo_rf.pkl")

if __name__ == "__main__":
    entrenar_rf()