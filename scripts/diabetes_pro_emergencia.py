# diabetes_pro_emergencia.py
import pandas as pd
import numpy as np
from datetime import datetime, time
import warnings
import traceback
warnings.filterwarnings('ignore')

class DiabetesProEmergencia:
    def __init__(self):
        try:
            self.cargar_datos()
            self.analizar_emergencia(255, 22.9)  # 22:54 = 22.9 en decimal
        except Exception as e:
            print(f"❌ Error durante la ejecución: {e}")
            traceback.print_exc()

    def cargar_datos(self):
        """Carga tus datos históricos"""
        try:
            self.df = pd.read_excel(r"C:\Users\jesus\OneDrive\Diabetes-Management-Project\Mi_Diabetes_2025.xlsx")
            print("✅ Datos históricos cargados correctamente")
        except Exception as e:
            print(f"❌ Error cargando datos: {e}")
            return
        
        # Preparar datos (usando tu estructura existente)
        self.df['Fecha_Hora'] = pd.to_datetime(self.df['Datum und Zeit'])
        self.df['Hora_Num'] = self.df['Fecha_Hora'].dt.hour + self.df['Fecha_Hora'].dt.minute/60
        
    def analizar_emergencia(self, glucosa_actual, hora_actual):
        """Análisis específico para valores elevados"""
        print(f"\n🔴 ANÁLISIS DE EMERGENCIA - {glucosa_actual} mg/dL a las {hora_actual:.1f}h")
        print("="*60)
        
        # Filtrar casos similares de hiperglucemia nocturna
        casos_hiper = self.df[
            (self.df['Messungen [mg/dL]'] > 200) & 
            (self.df['Hora_Num'] >= 21) & 
            (self.df['Hora_Num'] <= 24)
        ]
        
        if len(casos_hiper) > 0:
            print(f"📊 Se encontraron {len(casos_hiper)} casos similares de hiperglucemia nocturna")
            
            # Buscar insulinas administradas en esos casos
            insulinas_hiper = casos_hiper['Insulin_Schnell'].sum() + casos_hiper['Insulin_Langsam'].sum()
            promedio_rapida = casos_hiper['Insulin_Schnell'].mean()
            promedio_lenta = casos_hiper['Insulin_Langsam'].mean()
            
            print(f"💉 Insulina rápida promedio en casos similares: {promedio_rapida:.1f} E")
            print(f"💊 Insulina lenta promedio en casos similares: {promedio_lenta:.1f} E")
            
            # Cálculo de corrección basado en factor de sensibilidad
            factor_sensibilidad = 50  # 1 unidad reduce approx 50 mg/dL (ajustar según tu experiencia)
            objetivo = 120  # mg/dL
            
            correccion_necesaria = (glucosa_actual - objetivo) / factor_sensibilidad
            correccion_necesaria = max(1, min(8, correccion_necesaria))  # Límites seguros
            
            print(f"🎯 Corrección necesaria: {correccion_necesaria:.1f} E")
            
            # Recomendación final
            rapida_recomendada = promedio_rapida + correccion_necesaria
            lenta_recomendada = promedio_lenta  # Mantener basal normal
            
            print("\n💡 RECOMENDACIÓN INMEDIATA:")
            print("="*40)
            print(f"💉 Insulina RÁPIDA: {rapida_recomendada:.1f} E")
            print(f"💊 Insulina LENTA: {lenta_recomendada:.1f} E")
            print(f"⏰ Aplicar INMEDIATAMENTE")
            
        else:
            print("⚠️ No hay casos históricos similares")
            self.recomendacion_conservadora(glucosa_actual)
        
        self.recomendaciones_generales()
    
    def recomendacion_conservadora(self, glucosa_actual):
        """Recomendación cuando no hay datos históricos similares"""
        print("\n💡 RECOMENDACIÓN CONSERVADORA:")
        print("="*40)
        
        # Cálculo básico de corrección
        if glucosa_actual > 250:
            correccion = 4.0  # E
        elif glucosa_actual > 200:
            correccion = 3.0  # E
        else:
            correccion = 2.0  # E
            
        print(f"💉 Insulina RÁPIDA: {correccion} E (corrección inicial)")
        print(f"💊 Insulina LENTA: Mantener tu dosis habitual")
        print(f"📊 Medir nuevamente en 2 horas")
    
    def recomendaciones_generales(self):
        """Recomendaciones adicionales importantes"""
        print("\n📋 ACCIONES RECOMENDADAS:")
        print("="*40)
        print("1. 💉 Aplicar insulina RÁPIDA inmediatamente")
        print("2. 💧 Beber 2 vasos de agua")
        print("3. 🚶 Moverse suavemente (caminar en casa)")
        print("4. ⏰ Medir nuevamente en 2 horas (00:54)")
        print("5. 🚨 Si supera 300 mg/dL, considerar atención médica")
        print("6. 📞 Contactar a tu diabetólogo si persiste elevado")
        
        print("\n⚠️ FACTORES A CONSIDERAR:")
        print("- ¿Consumiste carbohidratos recientemente?")
        print("- ¿Estás con estrés o enfermo?")
        print("- ¿La insulina está en buen estado?")
        print("- ¿Sitio de inyección correcto?")

# Ejecutar análisis inmediato
if __name__ == "__main__":
    try:
        print("🎯 DIABETESPRO - MODO EMERGENCIA")
        print("="*50)
        app = DiabetesProEmergencia()
    except Exception as e:
        print(f"Error inesperado: {e}")
        traceback.print_exc()
    finally:
        input("\n⏎ Presiona Enter para salir...")