# DiabetesPro_Final.py
import pandas as pd
import numpy as np
from datetime import datetime, time, timedelta
from sklearn.neighbors import NearestNeighbors
import warnings
warnings.filterwarnings('ignore')

print("🎯 DIABETESPRO - VERSIÓN DEFINITIVA")
print("="*50)
print("📍 Basado en el análisis de tu archivo Excel")
print("💉 Insulinas detectadas: Fast-acting + Long-acting")
print("📊 235 registros - 169 con medicamentos")
print("="*50)

class DiabetesProFinal:
    def __init__(self, data_path='Mi_Diabetes_2025.xlsx'):
        self.data_path = data_path
        self.df_decisiones = None
        self.cargar_datos()
        self.crear_base_decisiones()
    
    def cargar_datos(self):
        """Carga y prepara los datos históricos"""
        print("1. 📊 CARGANDO DATOS...")
        
        self.df = pd.read_excel(self.data_path)
        
        # Convertir fechas
        self.df['Fecha_Hora'] = pd.to_datetime(self.df['Datum und Zeit'])
        self.df['Fecha'] = self.df['Fecha_Hora'].dt.date
        self.df['Hora'] = self.df['Fecha_Hora'].dt.time
        self.df['Hora_Num'] = self.df['Fecha_Hora'].dt.hour + self.df['Fecha_Hora'].dt.minute/60
        
        # Extraer insulinas DE FORMA PRECISA
        def extraer_insulinas_preciso(medikament):
            if pd.isna(medikament): 
                return 0, 0
                
            text = str(medikament)
            schnell, langsam = 0, 0
            
            # Extraer insulina rápida (Fast-acting)
            if 'Fast-acting Insulin' in text:
                try:
                    # Buscar patron: "Fast-acting Insulin: XX E"
                    parts = text.split('Fast-acting Insulin:')
                    if len(parts) > 1:
                        num_part = parts[1].split('E')[0].strip()
                        schnell = float(num_part)
                except:
                    schnell = 0
            
            # Extraer insulina lenta (Long-acting)  
            if 'Long-acting Insulin' in text:
                try:
                    # Buscar patron: "Long-acting Insulin: XX E"
                    parts = text.split('Long-acting Insulin:')
                    if len(parts) > 1:
                        num_part = parts[1].split('E')[0].strip()
                        langsam = float(num_part)
                except:
                    langsam = 0
            
            return schnell, langsam
        
        print("   🔍 Extrayendo insulinas...")
        insulin_results = self.df['Medikament'].apply(extraer_insulinas_preciso)
        self.df['Insulin_Schnell'] = [r[0] for r in insulin_results]
        self.df['Insulin_Langsam'] = [r[1] for r in insulin_results]
        
        print(f"   ✅ Datos procesados: {len(self.df)} registros")
        print(f"   💉 Rápida total: {self.df['Insulin_Schnell'].sum():.0f} E")
        print(f"   💊 Lenta total: {self.df['Insulin_Langsam'].sum():.0f} E")
    
    def crear_base_decisiones(self):
        """Crea la base de decisiones para recomendaciones"""
        print("\n2. 💾 ANALIZANDO PATRONES NOCTURNOS...")
        
        decisiones = []
        
        for fecha in sorted(self.df['Fecha'].unique()):
            try:
                # BUSCAR MEDICIÓN NOCTURNA (20:00 - 06:00)
                mascara_noche = (
                    (self.df['Fecha'] == fecha) & 
                    (self.df['Hora_Num'] >= 20) | 
                    ((self.df['Fecha'] == fecha + timedelta(days=1)) & 
                     (self.df['Hora_Num'] < 6))
                )
                
                noche_data = self.df[mascara_noche]
                if len(noche_data) == 0:
                    continue
                
                # Tomar la última medición nocturna
                ultima_medicion = noche_data.iloc[-1]
                
                # BUSCAR GLUCOSA MATUTINA (06:00 - 10:00 del día siguiente)
                fecha_siguiente = fecha + timedelta(days=1)
                mascara_manana = (
                    (self.df['Fecha'] == fecha_siguiente) & 
                    (self.df['Hora_Num'] >= 6) & 
                    (self.df['Hora_Num'] < 10)
                )
                
                manana_data = self.df[mascara_manana]
                if len(manana_data) == 0:
                    continue
                
                glucosa_manana = manana_data['Messungen [mg/dL]'].mean()
                
                # CALCULAR INSULINAS NOCTURNAS (20:00 - 06:00)
                insulinas_noche = noche_data[
                    (noche_data['Hora_Num'] >= 20) | 
                    (noche_data['Hora_Num'] < 6)
                ]
                
                decision = {
                    'Fecha': fecha,
                    'Hora_Noche': ultima_medicion['Hora_Num'],
                    'Glucosa_Noche': ultima_medicion['Messungen [mg/dL]'],
                    'Insulina_Rapida_Noche': insulinas_noche['Insulin_Schnell'].sum(),
                    'Insulina_Lenta_Noche': insulinas_noche['Insulin_Langsam'].sum(),
                    'Glucosa_Manana': glucosa_manana,
                    'Resultado_Exitoso': 70 <= glucosa_manana <= 140
                }
                
                decisiones.append(decision)
                
            except Exception as e:
                continue
        
        self.df_decisiones = pd.DataFrame(decisiones)
        
        if len(self.df_decisiones) > 0:
            print(f"   ✅ {len(self.df_decisiones)} decisiones analizadas")
            print(f"   🎯 {self.df_decisiones['Resultado_Exitoso'].sum()} noches exitosas")
            print(f"   📊 Tasa de éxito: {self.df_decisiones['Resultado_Exitoso'].mean()*100:.1f}%")
            
            # GUARDAR RESULTADOS
            self.df_decisiones.to_excel('decisiones_analizadas.xlsx', index=False)
            print("   💾 Decisiones guardadas en 'decisiones_analizadas.xlsx'")
            
        else:
            print("   ⚠️ No se encontraron suficientes datos completos")
            print("   💡 Necesitas más noches con:")
            print("      - Medición nocturna (20:00-06:00)")
            print("      - Medición matutina (06:00-10:00)")
    
    def recomendar_insulinas(self, glucosa_actual, hora_actual):
        """Recomienda insulinas basado en casos históricos similares"""
        if self.df_decisiones is None or len(self.df_decisiones) < 3:
            return {
                'error': 'Necesitas al menos 3 noches completas para recomendaciones',
                'sugerencia': 'Usa tus dosis habituales mientras se recopilan más datos'
            }
        
        # Buscar casos similares
        X = self.df_decisiones[['Glucosa_Noche', 'Hora_Noche']].values
        caso_actual = np.array([[glucosa_actual, hora_actual]])
        
        n_vecinos = min(5, len(X))
        nn = NearestNeighbors(n_neighbors=n_vecinos, metric='euclidean')
        nn.fit(X)
        distancias, indices = nn.kneighbors(caso_actual)
        
        casos_similares = self.df_decisiones.iloc[indices[0]]
        casos_exitosos = casos_similares[casos_similares['Resultado_Exitoso']]
        
        if len(casos_exitosos) > 0:
            rapida = casos_exitosos['Insulina_Rapida_Noche'].mean()
            lenta = casos_exitosos['Insulina_Lenta_Noche'].mean()
            confianza = len(casos_exitosos) / len(casos_similares)
            fuente = "Casos exitosos similares"
        else:
            rapida = casos_similares['Insulina_Rapida_Noche'].mean()
            lenta = casos_similares['Insulina_Lenta_Noche'].mean()
            confianza = 0.4
            fuente = "Casos similares (resultados variables)"
        
        # AJUSTES INTELIGENTES BASADOS EN GLUCOSA ACTUAL
        if glucosa_actual > 200:
            rapida *= 1.4
            lenta *= 1.2
            ajuste = "Ajuste por hiperglucemia severa"
        elif glucosa_actual > 180:
            rapida *= 1.2
            lenta *= 1.1
            ajuste = "Ajuste por hiperglucemia"
        elif glucosa_actual < 70:
            rapida = 0
            lenta *= 0.7
            ajuste = "Ajuste por hipoglucemia"
        else:
            ajuste = "Sin ajuste adicional"
        
        return {
            'Insulina_Rapida': round(max(0, rapida), 1),
            'Insulina_Lenta': round(max(0, lenta), 1),
            'Confianza': f"{confianza*100:.1f}%",
            'Casos_Base': len(casos_similares),
            'Casos_Exitosos': len(casos_exitosos),
            'Glucosa_Estimada': round(casos_similares['Glucosa_Manana'].mean(), 1),
            'Rango_Estimado': f"{casos_similares['Glucosa_Manana'].min():.0f}-{casos_similares['Glucosa_Manana'].max():.0f}",
            'Fuente': fuente,
            'Ajuste': ajuste
        }
    
    def interfaz_usuario(self):
        """Interfaz de usuario mejorada"""
        print("\n" + "="*60)
        print("🎯 SISTEMA LISTO - INGRESA TUS DATOS")
        print("="*60)
        
        while True:
            try:
                print("\n--- NUEVA MEDICIÓN ---")
                glucosa = float(input("   Glucosa (mg/dL): ").strip())
                
                print("   Hora de medición (formato 24h):")
                print("   Ejemplos: 22:30 o 22.5")
                hora_str = input("   Hora: ").strip()
                
                if ':' in hora_str:
                    h, m = map(int, hora_str.split(':'))
                    hora = h + m/60
                else:
                    hora = float(hora_str)
                
                # Obtener recomendación
                recomendacion = self.recomendar_insulinas(glucosa, hora)
                
                if 'error' in recomendacion:
                    print(f"\n❌ {recomendacion['error']}")
                    if 'sugerencia' in recomendacion:
                        print(f"   💡 {recomendacion['sugerencia']}")
                else:
                    print("\n" + "="*50)
                    print("💡 RECOMENDACIÓN PERSONALIZADA")
                    print("="*50)
                    print(f"   💉 Insulina Rápida: {recomendacion['Insulina_Rapida']} E")
                    print(f"   💊 Insulina Lenta: {recomendacion['Insulina_Lenta']} E")
                    print(f"   🎯 Glucosa estimada mañana: {recomendacion['Glucosa_Estimada']} mg/dL")
                    print(f"   📊 Rango probable: {recomendacion['Rango_Estimado']} mg/dL")
                    print(f"   ✅ Confianza: {recomendacion['Confianza']}")
                    print(f"   🔍 Basado en: {recomendacion['Casos_Base']} casos")
                    print(f"   🏆 Casos exitosos: {recomendacion['Casos_Exitosos']}")
                    print(f"   📋 {recomendacion['Fuente']}")
                    print(f"   ⚙️  {recomendacion['Ajuste']}")
                    print("="*50)
                
            except ValueError:
                print("❌ Ingresa valores válidos")
            except Exception as e:
                print(f"❌ Error: {e}")
            
            continuar = input("\n¿Otra recomendación? (s/n): ").strip().lower()
            if continuar != 's':
                print("\n¡Hasta pronto! 👋")
                break

# Ejecutar la aplicación
if __name__ == "__main__":
    try:
        app = DiabetesProFinal()
        app.interfaz_usuario()
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        input("Presiona Enter para salir...")