# DiabetesPro_HorariosPersonalizados.py
import pandas as pd
import numpy as np
from datetime import datetime, time, timedelta
from sklearn.neighbors import NearestNeighbors
import warnings
warnings.filterwarnings('ignore')

class DiabetesProPersonalizado:
    def __init__(self, data_path='Mi_Diabetes_2025.xlsx'):
        print("🎯 DIABETESPRO - SISTEMA PARA TUS HORARIOS")
        print("="*60)
        print("🌙 Adaptado a tu patrón: Dormir 22:00-2:30, Despertar 8:00-10:00")
        print("="*60)
        
        self.data_path = data_path
        self.df_decisiones = None
        self.cargar_datos()
        self.crear_base_decisiones_personalizada()
    
    def cargar_datos(self):
        """Carga y prepara los datos históricos"""
        print("1. 📊 CARGANDO TUS DATOS CON TUS HORARIOS...")
        
        try:
            self.df = pd.read_excel(self.data_path)
            self.df['Fecha_Hora'] = pd.to_datetime(self.df['Datum und Zeit'])
            self.df['Fecha'] = self.df['Fecha_Hora'].dt.date
            self.df['Hora_Num'] = self.df['Fecha_Hora'].dt.hour + self.df['Fecha_Hora'].dt.minute/60
            
            # Extraer insulinas
            def extraer_insulinas(medikament):
                if pd.isna(medikament): return 0, 0
                text = str(medikament).lower()
                schnell, langsam = 0, 0
                
                if 'humalog' in text or 'rapid' in text or 'fast' in text:
                    parts = text.split('humalog') if 'humalog' in text else text.split('fast')
                    if len(parts) > 1:
                        num_part = parts[1].split('e')[0]
                        num_part = ''.join([c for c in num_part if c.isdigit() or c == '.'])
                        if num_part: schnell = float(num_part)
                
                if 'huminsulin' in text or 'lenta' in text or 'long' in text:
                    parts = text.split('huminsulin') if 'huminsulin' in text else text.split('long')
                    if len(parts) > 1:
                        num_part = parts[1].split('e')[0]
                        num_part = ''.join([c for c in num_part if c.isdigit() or c == '.'])
                        if num_part: langsam = float(num_part)
                
                return schnell, langsam
            
            insulin_results = self.df['Medikament'].apply(extraer_insulinas)
            self.df['Insulin_Schnell'] = [r[0] for r in insulin_results]
            self.df['Insulin_Langsam'] = [r[1] for r in insulin_results]
            
            print(f"✅ {len(self.df)} registros procesados")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def crear_base_decisiones_personalizada(self):
        """Base de datos adaptada a TUS horarios específicos"""
        print("\n2. 💾 ANALIZANDO TUS HORARIOS REALES...")
        print("   🌙 Nocturno: 22:00 - 2:30")
        print("   🌅 Matutino: 8:00 - 10:00")
        
        decisiones = []
        
        for fecha in sorted(self.df['Fecha'].unique()):
            try:
                # MEDICIÓN NOCTURNA (TUS horarios: 22:00-2:30)
                # Consideramos hasta las 4:00 para cubrir tu patrón
                noche_data = self.df[
                    (self.df['Fecha'] == fecha) & 
                    (self.df['Hora_Num'] >= 22) &  # Desde 22:00
                    (self.df['Hora_Num'] < 4.5)    # Hasta 4:30 (2:30 + margen)
                ]
                
                if len(noche_data) == 0:
                    continue
                
                # Tomar ÚLTIMA medición nocturna (la más cercana a dormir)
                ultima_medicion = noche_data.iloc[-1]
                
                # MEDICIÓN MATUTINA (TUS horarios: 8:00-10:00)
                fecha_siguiente = fecha + timedelta(days=1)
                manana_data = self.df[
                    (self.df['Fecha'] == fecha_siguiente) & 
                    (self.df['Hora_Num'] >= 8) &    # Desde 8:00
                    (self.df['Hora_Num'] < 10.5)    # Hasta 10:30
                ]
                
                if len(manana_data) == 0:
                    continue
                
                # Tomar PRIMERA medición matutina
                primera_manana = manana_data.iloc[0]
                
                # INSULINAS NOCTURNAS (buscar en ventana ampliada)
                insulinas_noche = self.df[
                    (self.df['Fecha'] == fecha) & 
                    (self.df['Hora_Num'] >= 21) &  # Desde 21:00 (después de cena)
                    (self.df['Hora_Num'] < 4.5)    # Hasta 4:30
                ]
                
                decision = {
                    'Fecha': fecha,
                    'Hora_Noche': ultima_medicion['Hora_Num'],
                    'Glucosa_Noche': ultima_medicion['Messungen [mg/dL]'],
                    'Insulina_Rapida_Noche': insulinas_noche['Insulin_Schnell'].sum(),
                    'Insulina_Lenta_Noche': insulinas_noche['Insulin_Langsam'].sum(),
                    'Hora_Manana': primera_manana['Hora_Num'],
                    'Glucosa_Manana': primera_manana['Messungen [mg/dL]'],
                    'Diferencia_Horas': (primera_manana['Hora_Num'] - ultima_medicion['Hora_Num'] + 24) % 24,
                    'Resultado_Exitoso': 70 <= primera_manana['Messungen [mg/dL]'] <= 140
                }
                
                decisiones.append(decision)
                
            except Exception as e:
                continue
        
        self.df_decisiones = pd.DataFrame(decisiones)
        
        if len(self.df_decisiones) > 0:
            print(f"✅ {len(self.df_decisiones)} patrones completos encontrados")
            print(f"🎯 {self.df_decisiones['Resultado_Exitoso'].sum()} noches exitosas")
            
            # Mostrar algunos patrones encontrados
            print("\n🔍 ALGUNOS PATRONES ENCONTRADOS:")
            for idx, row in self.df_decisiones.head(3).iterrows():
                print(f"   🌙 {row['Hora_Noche']:.2f}h - {row['Glucosa_Noche']} mg/dL")
                print(f"   🌅 {row['Hora_Manana']:.2f}h - {row['Glucosa_Manana']} mg/dL")
                print(f"   ⏰ {row['Diferencia_Horas']:.1f}h - {'✅' if row['Resultado_Exitoso'] else '❌'}")
                print()
                
        else:
            print("❌ No se encontraron patrones con tus horarios")
            print("💡 Asegúrate de tener:")
            print("   - Mediciones entre 22:00-4:30")
            print("   - Mediciones entre 8:00-10:30 del día siguiente")
    
    def recomendar_insulinas_personalizado(self, glucosa_actual, hora_actual):
        """Recomendación adaptada a tu experiencia"""
        if self.df_decisiones is None or len(self.df_decisiones) < 2:
            return self.recomendacion_por_experiencia(glucosa_actual)
        
        # Buscar casos similares en tus horarios
        X = self.df_decisiones[['Glucosa_Noche', 'Hora_Noche']].values
        caso_actual = np.array([[glucosa_actual, hora_actual]])
        
        nn = NearestNeighbors(n_neighbors=min(3, len(X)))
        nn.fit(X)
        _, indices = nn.kneighbors(caso_actual)
        
        similares = self.df_decisiones.iloc[indices[0]]
        
        if len(similares) == 0:
            return self.recomendacion_por_experiencia(glucosa_actual)
        
        # Calcular recomendación basada en tus patrones
        rapida = similares['Insulina_Rapida_Noche'].mean()
        lenta = similares['Insulina_Lenta_Noche'].mean()
        
        return {
            'Insulina_Rapida': round(rapida, 1),
            'Insulina_Lenta': round(lenta, 1),
            'Glucosa_Estimada': round(similares['Glucosa_Manana'].mean(), 1),
            'Casos_Base': len(similares),
            'Fuente': 'Tus patrones históricos'
        }
    
    def recomendacion_por_experiencia(self, glucosa_actual):
        """Recomendación basada en tu experiencia de 30 años"""
        # BASADO EN TU CASO: 227 mg/dL → 14E rápida + 28E lenta
        # Pero necesitábamos más para llegar a rango normal
        
        if glucosa_actual > 200:
            rapida = 16  # Aumentar rápida para hiperglucemia
            lenta = 32   # Aumentar lenta significativamente
        elif glucosa_actual > 150:
            rapida = 12
            lenta = 28
        elif glucosa_actual > 100:
            rapida = 8
            lenta = 24
        else:
            rapida = 4
            lenta = 20
        
        return {
            'Insulina_Rapida': rapida,
            'Insulina_Lenta': lenta,
            'Glucosa_Estimada': 130,  # Objetivo ideal
            'Casos_Base': 0,
            'Fuente': 'Experiencia de 30 años (ajustada)'
        }

# Ejecutar el sistema personalizado
if __name__ == "__main__":
    print("🔍 INICIANDO SISTEMA PARA TUS HORARIOS ESPECÍFICOS...")
    app = DiabetesProPersonalizado()
    
    # Probar con tu caso reciente
    print("\n" + "="*60)
    print("🧪 TESTEANDO CON TU CASO RECIENTE")
    print("="*60)
    print("🌙 Glucosa: 227 mg/dL a las 0:30")
    
    recomendacion = app.recomendar_insulinas_personalizado(227, 0.5)
    
    print(f"💉 Insulina Rápida recomendada: {recomendacion['Insulina_Rapida']}E")
    print(f"💊 Insulina Lenta recomendada: {recomendacion['Insulina_Lenta']}E")
    print(f"🎯 Glucosa estimada: {recomendacion['Glucosa_Estimada']} mg/dL")
    print(f"📋 Fuente: {recomendacion['Fuente']}")
    
    print("\n💡 COMPARACIÓN CON TU APLICACIÓN REAL:")
    print("   📊 Tu aplicación: 14E rápida + 28E lenta")
    print("   📈 Resultado: 259 mg/dL (+32 mg/dL)")
    print("   💡 Recomendación sistema: {recomendacion['Insulina_Rapida']}E + {recomendacion['Insulina_Lenta']}E")
    
    input("\n⏎ Presiona Enter para terminar...")