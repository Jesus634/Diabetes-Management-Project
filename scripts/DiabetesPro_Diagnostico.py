# DiabetesPro_Diagnostico.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

print("🔍 DIAGNÓSTICO DE TU ARCHIVO EXCEL")
print("="*50)

def analizar_estructura():
    try:
        # Cargar el archivo
        df = pd.read_excel('Mi_Diabetes_2025.xlsx')
        print("✅ Archivo cargado exitosamente")
        print(f"📊 Total de registros: {len(df)}")
        
        # Mostrar información de columnas
        print("\n📋 COLUMNAS DISPONIBLES:")
        for i, columna in enumerate(df.columns, 1):
            print(f"   {i}. {columna}")
        
        # Mostrar primeras filas
        print("\n👀 PRIMERAS 5 FILAS:")
        print(df.head().to_string())
        
        # Verificar columnas críticas
        columnas_criticas = ['Datum und Zeit', 'Messungen [mg/dL]', 'Medikament']
        print("\n🔍 VERIFICANDO COLUMNAS CRÍTICAS:")
        
        for columna in columnas_criticas:
            if columna in df.columns:
                print(f"   ✅ {columna} - ENCONTRADA")
                # Mostrar algunos valores de ejemplo
                valores = df[columna].dropna().head(3).values
                print(f"      Ejemplos: {valores}")
            else:
                print(f"   ❌ {columna} - NO ENCONTRADA")
        
        # Analizar fechas
        print("\n📅 ANÁLISIS DE FECHAS:")
        if 'Datum und Zeit' in df.columns:
            df['Fecha_Hora'] = pd.to_datetime(df['Datum und Zeit'], errors='coerce')
            fechas_validas = df['Fecha_Hora'].notna().sum()
            print(f"   Fechas válidas: {fechas_validas}/{len(df)}")
            
            # Rango de fechas
            if fechas_validas > 0:
                print(f"   Primera fecha: {df['Fecha_Hora'].min()}")
                print(f"   Última fecha: {df['Fecha_Hora'].max()}")
        
        # Analizar mediciones de glucosa
        print("\n🩸 ANÁLISIS DE GLUCOSA:")
        if 'Messungen [mg/dL]' in df.columns:
            glucosa_valores = df['Messungen [mg/dL]'].dropna()
            print(f"   Mediciones de glucosa: {len(glucosa_valores)}")
            print(f"   Rango: {glucosa_valores.min()} - {glucosa_valores.max()} mg/dL")
            print(f"   Promedio: {glucosa_valores.mean():.1f} mg/dL")
        
        # Analizar medicamentos
        print("\n💊 ANÁLISIS DE MEDICAMENTOS:")
        if 'Medikament' in df.columns:
            medicamentos = df['Medikament'].dropna()
            print(f"   Registros con medicamentos: {len(medicamentos)}")
            
            # Mostrar valores únicos
            valores_unicos = medicamentos.unique()
            print(f"   Valores únicos encontrados: {len(valores_unicos)}")
            print("   Ejemplos:")
            for i, valor in enumerate(valores_unicos[:5], 1):
                print(f"      {i}. {valor}")
        
        # Buscar patrones de insulinas manualmente
        print("\n🔎 BÚSQUEDA MANUAL DE INSULINAS:")
        if 'Medikament' in df.columns:
            df['Medikament_Str'] = df['Medikament'].astype(str).str.lower()
            
            # Patrones a buscar
            patrones = {
                'rapida': ['fast', 'humalog', 'rapid', 'rápida', 'novo', 'apidra'],
                'lenta': ['long', 'humulin', 'lenta', 'lantus', 'levemir', 'basal', 'toujeo'],
                'unidades': ['e', 'u', 'units', 'einheiten']
            }
            
            for tipo, palabras in patrones.items():
                print(f"   🔍 Buscando {tipo}:")
                for palabra in palabras:
                    coincidencias = df[df['Medikament_Str'].str.contains(palabra, na=False)]
                    if len(coincidencias) > 0:
                        print(f"      ✅ '{palabra}': {len(coincidencias)} coincidencias")
                        # Mostrar ejemplos
                        ejemplos = coincidencias['Medikament'].head(2).values
                        for ej in ejemplos:
                            print(f"         → {ej}")
        
        # Recomendaciones
        print("\n💡 RECOMENDACIONES:")
        print("   1. Verifica que las columnas tengan los nombres correctos")
        print("   2. Revisa el formato de las fechas")
        print("   3. Confirma que los datos de insulinas estén en 'Medikament'")
        print("   4. Asegúrate de que haya datos nocturnos y matutinos")
        
        # Guardar reporte
        with open('diagnostico_diabetes.txt', 'w', encoding='utf-8') as f:
            f.write("REPORTE DE DIAGNÓSTICO - DIABETESPRO\n")
            f.write("="*50 + "\n")
            f.write(f"Fecha del análisis: {datetime.now()}\n")
            f.write(f"Total registros: {len(df)}\n")
            f.write("\nCOLUMNAS:\n")
            for col in df.columns:
                f.write(f"- {col}\n")
        
        print(f"\n📄 Reporte guardado en: diagnostico_diabetes.txt")
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        print("💡 Asegúrate de:")
        print("   - El archivo está en la misma carpeta")
        print("   - El archivo no está abierto en Excel")
        print("   - El nombre del archivo es correcto")

if __name__ == "__main__":
    analizar_estructura()
    input("\n⏎ Presiona Enter para terminar...")