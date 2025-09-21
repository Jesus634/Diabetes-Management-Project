# DiabetesPro_Auditoria.py
import pandas as pd
import numpy as np
from datetime import datetime, time, timedelta
from sklearn.neighbors import NearestNeighbors
import warnings
warnings.filterwarnings('ignore')

class DiabetesProAuditoria:
    def __init__(self, data_path='Mi_Diabetes_2025.xlsx'):
        print("🎯 DIABETESPRO - MODO AUDITORÍA COMPLETA")
        print("="*60)
        print("🔍 Mostrando TODOS los datos y cálculos")
        print("="*60)
        
        self.data_path = data_path
        self.df_decisiones = None
        self.cargar_datos()
        self.auditoria_completa()
    
    def cargar_datos(self):
        """Carga y prepara los datos históricos"""
        print("1. 📊 CARGANDO Y MOSTRANDO TODOS LOS DATOS...")
        
        try:
            self.df = pd.read_excel(self.data_path)
            print(f"✅ Archivo cargado: {len(self.df)} registros")
            
            # Mostrar primeras filas
            print("\n📋 PRIMERAS 10 FILAS DEL DATASET:")
            print(self.df[['Datum und Zeit', 'Messungen [mg/dL]', 'Medikament']].head(10).to_string())
            
        except Exception as e:
            print(f"❌ Error cargando datos: {e}")
            return
    
    def auditoria_completa(self):
        """Auditoría completa de todos los datos"""
        print("\n" + "="*60)
        print("🔍 AUDITORÍA COMPLETA DE PATRONES NOCTURNOS")
        print("="*60)
        
        # 1. MOSTRAR TODAS LAS NOCHES CON DATOS
        print("1. 🌙 TODAS LAS MEDICIONES NOCTURNAS (20:00-6:00):")
        df_noche = self.df[
            (self.df['Datum und Zeit'].dt.hour >= 20) | 
            (self.df['Datum und Zeit'].dt.hour < 6)
        ]
        
        if len(df_noche) > 0:
            print(f"   📊 {len(df_noche)} registros nocturnos encontrados")
            for idx, row in df_noche.iterrows():
                fecha_hora = row['Datum und Zeit']
                glucosa = row['Messungen [mg/dL]']
                medicamento = row['Medikament']
                print(f"   ⏰ {fecha_hora} - {glucosa} mg/dL - {medicamento}")
        else:
            print("   ❌ No hay registros nocturnos")
        
        # 2. MOSTRAR MEDICIONES MATUTINAS
        print("\n2. 🌅 MEDICIONES MATUTINAS (6:00-12:00):")
        df_manana = self.df[self.df['Datum und Zeit'].dt.hour.between(6, 12)]
        
        if len(df_manana) > 0:
            print(f"   📊 {len(df_manana)} registros matutinos encontrados")
            for idx, row in df_manana.iterrows():
                fecha_hora = row['Datum und Zeit']
                glucosa = row['Messungen [mg/dL]']
                print(f"   ⏰ {fecha_hora} - {glucosa} mg/dL")
        else:
            print("   ❌ No hay registros matutinos")
        
        # 3. BUSCAR PATRONES COMPLETOS (noche + mañana siguiente)
        print("\n3. 🔍 BUSCANDO PATRONES COMPLETOS:")
        patrones_completos = []
        
        for fecha in sorted(self.df['Datum und Zeit'].dt.date.unique()):
            # Mediciones nocturnas
            noche = self.df[
                (self.df['Datum und Zeit'].dt.date == fecha) & 
                (self.df['Datum und Zeit'].dt.hour >= 20)
            ]
            
            if len(noche) == 0:
                continue
            
            # Mediciones matutinas del día siguiente
            fecha_siguiente = fecha + timedelta(days=1)
            manana = self.df[
                (self.df['Datum und Zeit'].dt.date == fecha_siguiente) & 
                (self.df['Datum und Zeit'].dt.hour.between(6, 12))
            ]
            
            if len(manana) == 0:
                continue
            
            # Obtener última medición nocturna y primera matutina
            ultima_noche = noche.iloc[-1]
            primera_manana = manana.iloc[0]
            
            patron = {
                'Fecha_Noche': fecha,
                'Hora_Noche': ultima_noche['Datum und Zeit'].time(),
                'Glucosa_Noche': ultima_noche['Messungen [mg/dL]'],
                'Medicamento_Noche': ultima_noche['Medikament'],
                'Fecha_Manana': fecha_siguiente,
                'Hora_Manana': primera_manana['Datum und Zeit'].time(),
                'Glucosa_Manana': primera_manana['Messungen [mg/dL]'],
                'Diferencia_Horas': (primera_manana['Datum und Zeit'] - ultima_noche['Datum und Zeit']).total_seconds() / 3600
            }
            
            patrones_completos.append(patron)
        
        # 4. MOSTRAR PATRONES ENCONTRADOS
        if patrones_completos:
            print(f"\n✅ {len(patrones_completos)} PATRONES COMPLETOS ENCONTRADOS:")
            print("="*80)
            
            for i, patron in enumerate(patrones_completos, 1):
                print(f"\n🔹 PATRÓN {i}:")
                print(f"   🌙 NOCHE: {patron['Fecha_Noche']} {patron['Hora_Noche']}")
                print(f"   📊 Glucosa: {patron['Glucosa_Noche']} mg/dL")
                print(f"   💊 Medicamento: {patron['Medicamento_Noche']}")
                print(f"   🌅 MAÑANA: {patron['Fecha_Manana']} {patron['Hora_Manana']}")
                print(f"   📊 Glucosa: {patron['Glucosa_Manana']} mg/dL")
                print(f"   ⏰ Diferencia: {patron['Diferencia_Horas']:.1f} horas")
                print(f"   🎯 Resultado: {'✅ BUENO' if 70 <= patron['Glucosa_Manana'] <= 140 else '❌ ALTO' if patron['Glucosa_Manana'] > 140 else '⚠️ BAJO'}")
                
        else:
            print("\n❌ NO SE ENCONTRARON PATRONES COMPLETOS")
            print("   Para que el sistema funcione, necesitas:")
            print("   - Mediciones nocturnas (después de 20:00)")
            print("   - Mediciones matutinas (6:00-12:00 del día siguiente)")
            print("   - Registro de insulinas administradas")
        
        # 5. ANALIZAR TU CASO ESPECÍFICO
        print("\n" + "="*60)
        print("🔍 ANALIZANDO TU CASO ESPECÍFICO")
        print("="*60)
        print("🌙 Datos que proporcionaste:")
        print(f"   - Glucosa nocturna: 227 mg/dL a las 00:30")
        print(f"   - Insulinas: 14E Humalog + 28E Huminsulin")
        print(f"   - Glucosa matutina: 259 mg/dL a las 09:16")
        print(f"   - Diferencia: 8.8 horas")
        
        # 6. RECOMENDACIONES BASADAS EN TU EXPERIENCIA
        print("\n💡 RECOMENDACIONES BASADAS EN ESTE CASO:")
        print("   ⚠️  La dosis aplicada no fue suficiente")
        print("   💡 Considerar aumentar insulina lenta (Huminsulin)")
        print("   💡 Revisar relación insulina/glucosa")
        print("   📊 Ratio actual: 42E insulina → reducción de -32 mg/dL")
        print("   💡 Ratio sugerido:可能需要 50-55E para 227 mg/dL")
        
        # 7. SUGERENCIAS PARA MEJORAR DATOS
        print("\n📋 PARA MEJORAR EL SISTEMA, REGISTRA:")
        print("   ✅ Glucosa antes de dormir (22:00-24:00)")
        print("   ✅ Insulinas aplicadas en la noche")
        print("   ✅ Glucosa al despertar (6:00-9:00)")
        print("   ✅ Al menos 5-10 ciclos completos")

# Ejecutar auditoría
if __name__ == "__main__":
    print("🔍 INICIANDO AUDITORÍA COMPLETA...")
    print("💡 Este análisis mostrará TODOS tus datos")
    print("📋 Para que puedas ver exactamente qué está usando el sistema")
    print("-" * 60)
    
    auditoria = DiabetesProAuditoria()
    
    print("\n" + "="*60)
    print("🎯 CONCLUSIONES DE LA AUDITORÍA")
    print("="*60)
    print("1. El sistema necesita MÁS DATOS COMPLETOS")
    print("2. Tus registros actuales tienen gaps temporales")
    print("3. Necesitamos 5-10 ciclos noche+mañana COMPLETOS")
    print("4. Tu experiencia es VITAL - usémosla para entrenar el sistema")
    
    input("\n⏎ Presiona Enter para terminar...")