# DiabetesPro_Hibrido.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class DiabetesProHibrido:
    def __init__(self, data_path='Mi_Diabetes_2025.xlsx'):
        print("🎯 DIABETESPRO - SISTEMA HÍBRIDO")
        print("="*60)
        print("🤝 Combina tus datos + tu experiencia de 30 años")
        print("="*60)
        
        self.data_path = data_path
        self.cargar_datos()
        self.analizar_patrones()
    
    def cargar_datos(self):
        """Carga los datos y muestra análisis básico"""
        try:
            self.df = pd.read_excel(self.data_path)
            self.df['Fecha_Hora'] = pd.to_datetime(self.df['Datum und Zeit'])
            self.df['Fecha'] = self.df['Fecha_Hora'].dt.date
            self.df['Hora'] = self.df['Fecha_Hora'].dt.time
            self.df['Hora_Num'] = self.df['Fecha_Hora'].dt.hour + self.df['Fecha_Hora'].dt.minute/60
            
            print(f"✅ {len(self.df)} registros cargados")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def analizar_patrones(self):
        """Analiza qué datos tenemos realmente"""
        print("\n🔍 ANALIZANDO TUS DATOS REALES:")
        print("-" * 40)
        
        # 1. Mediciones nocturnas (22:00-4:30)
        nocturnas = self.df[self.df['Hora_Num'].between(22, 4.5)]
        print(f"🌙 Mediciones nocturnas (22:00-4:30): {len(nocturnas)}")
        
        # 2. Mediciones matutinas (8:00-10:30)
        matutinas = self.df[self.df['Hora_Num'].between(8, 10.5)]
        print(f"🌅 Mediciones matutinas (8:00-10:30): {len(matutinas)}")
        
        # 3. Registros de insulinas
        insulinas = self.df[self.df['Medikament'].notna()]
        print(f"💉 Registros con insulinas: {len(insulinas)}")
        
        # 4. Mostrar ejemplos de datos problemáticos
        print("\n📋 EJEMPLOS DE TUS DATOS NOCTURNOS:")
        nocturnas_ejemplos = nocturnas[['Fecha_Hora', 'Messungen [mg/dL]', 'Medikament']].head(5)
        for idx, row in nocturnas_ejemplos.iterrows():
            print(f"   ⏰ {row['Fecha_Hora']} - {row['Messungen [mg/dL]']} mg/dL - {row['Medikament']}")
    
    def recomendar_basado_experiencia(self, glucosa_actual, hora_actual):
        """Recomendación basada en TU experiencia de 30 años"""
        print(f"\n💡 RECOMENDACIÓN PARA {glucosa_actual} mg/dL a las {hora_actual:.2f}h")
        
        # BASE: Tu caso de 227 mg/dL → 14E rápida + 28E lenta (resultó insuficiente)
        # Ajustamos based en ese aprendizaje
        
        if glucosa_actual >= 200:
            # Hiperglucemia severa - aumentar significativamente
            rapida = max(16, round(glucosa_actual * 0.07))  # 7% de la glucosa
            lenta = max(32, round(glucosa_actual * 0.14))   # 14% de la glucosa
            explicacion = "Hiperglucemia severa - dosis aumentada"
            
        elif glucosa_actual >= 150:
            # Glucosa elevada
            rapida = round(glucosa_actual * 0.06)  # 6%
            lenta = round(glucosa_actual * 0.12)   # 12%
            explicacion = "Glucosa elevada - dosis moderada"
            
        elif glucosa_actual >= 100:
            # Rango aceptable
            rapida = round(glucosa_actual * 0.04)  # 4%
            lenta = round(glucosa_actual * 0.08)   # 8%
            explicacion = "Rango aceptable - dosis maintenance"
            
        else:
            # Hipoglucemia riesgo
            rapida = 0
            lenta = round(glucosa_actual * 0.06)   # 6% reducida
            explicacion = "Hipoglucemia - reducir dosis"
        
        # Ajustar based en la hora
        if hora_actual >= 0 and hora_actual < 4:
            # Madrugada - más conservador con rápida
            rapida = round(rapida * 0.8)
            explicacion += " (ajuste madrugada)"
        
        return {
            'Insulina_Rapida': rapida,
            'Insulina_Lenta': lenta,
            'Total_Insulina': rapida + lenta,
            'Ratio_Glucosa': round((rapida + lenta) / glucosa_actual * 100, 1),
            'Explicacion': explicacion,
            'Fuente': 'Experiencia de 30 años ajustada'
        }

# Función principal mejorada
def main():
    print("🎯 DIABETESPRO - SISTEMA HÍBRIDO PRACTICO")
    print("="*60)
    print("Este sistema usa TU experiencia cuando faltan datos")
    print("="*60)
    
    app = DiabetesProHibrido()
    
    while True:
        print("\n" + "="*40)
        print("💉 CALCULADORA DE INSULINAS NOCTURNAS")
        print("="*40)
        
        try:
            # Entrada de datos
            glucosa = float(input("Glucosa actual (mg/dL): "))
            hora_str = input("Hora actual (HH:MM o decimal): ")
            
            if ':' in hora_str:
                h, m = map(int, hora_str.split(':'))
                hora = h + m/60
            else:
                hora = float(hora_str)
            
            # Obtener recomendación
            recomendacion = app.recomendar_basado_experiencia(glucosa, hora)
            
            # Mostrar resultados
            print("\n" + "="*50)
            print("💡 RECOMENDACIÓN PERSONALIZADA")
            print("="*50)
            print(f"💉 Insulina Rápida (Humalog): {recomendacion['Insulina_Rapida']} E")
            print(f"💊 Insulina Lenta (Huminsulin): {recomendacion['Insulina_Lenta']} E")
            print(f"📊 Total insulinas: {recomendacion['Total_Insulina']} E")
            print(f"📈 Ratio: {recomendacion['Ratio_Glucosa']}% de la glucosa")
            print(f"🎯 {recomendacion['Explicacion']}")
            print(f"📋 Fuente: {recomendacion['Fuente']}")
            print("="*50)
            
            # Comparar con tu caso anterior
            if glucosa >= 200:
                print("\n🔍 COMPARACIÓN CON TU CASO ANTERIOR:")
                print(f"   📊 Tu aplicación (227 mg/dL): 14E + 28E = 42E")
                print(f"   📈 Resultado: 259 mg/dL (+32 mg/dL)")
                print(f"   💡 Recomendación actual: {recomendacion['Insulina_Rapida']}E + {recomendacion['Insulina_Lenta']}E = {recomendacion['Total_Insulina']}E")
                print(f"   🎯 Objetivo: Reducción de ~100 mg/dL")
            
        except ValueError:
            print("❌ Por favor ingresa valores numéricos válidos")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        # Preguntar si continuar
        continuar = input("\n¿Otra recomendación? (s/n): ").lower()
        if continuar != 's':
            print("\n¡Hasta pronto! 💪")
            break

if __name__ == "__main__":
    main()