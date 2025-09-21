# DiabetesPro_Windows.py
import pandas as pd
import numpy as np
from datetime import datetime, time, timedelta
from sklearn.neighbors import NearestNeighbors
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

class DiabetesProWindows:
    def __init__(self, data_path='Mi_Diabetes_2025.xlsx'):
        print("🎯 DIABETESPRO - SISTEMA DE RECOMENDACIÓN PERSONAL")
        print("="*60)
        print("📍 Diseñado específicamente para Windows 11")
        print("💻 Trabaja 100% en tu computadora")
        print("📊 Utiliza tus datos históricos")
        print("="*60)
        
        self.data_path = data_path
        self.df_decisiones = None
        self.cargar_datos()
        self.crear_base_decisiones()
    
    def cargar_datos(self):
        """Carga y prepara los datos históricos"""
        print("1. 📊 CARGANDO TU HISTORIAL DIABETES...")
        
        try:
            self.df = pd.read_excel(self.data_path)
            print(f"   ✅ Archivo encontrado: {self.data_path}")
        except:
            print("❌ No se pudo cargar el archivo. Asegúrate de que:")
            print("   - El archivo Mi_Diabetes_2025.xlsx está en la misma carpeta")
            print("   - El archivo no está abierto en otro programa")
            input("Presiona Enter para salir...")
            exit()
        
        # Preparar datos
        self.df['Fecha_Hora'] = pd.to_datetime(self.df['Datum und Zeit'])
        self.df['Fecha'] = self.df['Fecha_Hora'].dt.date
        self.df['Hora'] = self.df['Fecha_Hora'].dt.time
        self.df['Hora_Num'] = self.df['Fecha_Hora'].dt.hour + self.df['Fecha_Hora'].dt.minute/60
        
        # Extraer insulinas (tu función mejorada)
        def extraer_insulinas(medikament):
            if pd.isna(medikament): 
                return 0, 0
                
            text = str(medikament).lower()
            schnell, langsam = 0, 0
            
            # Buscar insulina rápida
            if 'fast-acting' in text or 'humalog' in text or 'rapid' in text:
                parts = text.split('fast-acting')
                if len(parts) > 1:
                    num_part = parts[1].split('e')[0].strip()
                    num_part = ''.join([c for c in num_part if c.isdigit() or c == '.'])
                    if num_part:
                        schnell = float(num_part)
            
            # Buscar insulina lenta
            if 'long-acting' in text or 'humulin' in text or 'lenta' in text:
                parts = text.split('long-acting')
                if len(parts) > 1:
                    num_part = parts[1].split('e')[0].strip()
                    num_part = ''.join([c for c in num_part if c.isdigit() or c == '.'])
                    if num_part:
                        langsam = float(num_part)
            
            return schnell, langsam
        
        print("   🔍 Extrayendo información de insulinas...")
        insulin_results = self.df['Medikament'].apply(extraer_insulinas)
        self.df['Insulin_Schnell'] = [r[0] for r in insulin_results]
        self.df['Insulin_Langsam'] = [r[1] for r in insulin_results]
        
        print(f"   ✅ {len(self.df)} registros procesados")
        print(f"   💉 Insulinas rápidas totales: {self.df['Insulin_Schnell'].sum():.1f} E")
        print(f"   💊 Insulinas lentas totales: {self.df['Insulin_Langsam'].sum():.1f} E")
    
    def crear_base_decisiones(self):
        """Crea la base de decisiones para recomendaciones"""
        print("\n2. 💾 ANALIZANDTUS PATRONES NOCTURNOS...")
        
        decisiones = []
        noches_analizadas = 0
        
        for fecha in sorted(self.df['Fecha'].unique()):
            try:
                # Medición antes de dormir (20:00-24:00)
                noche_data = self.df[(self.df['Fecha'] == fecha) & 
                                   (self.df['Hora_Num'] >= 20) & 
                                   (self.df['Hora_Num'] < 24)]
                
                if len(noche_data) == 0:
                    continue
                
                ultima_medicion = noche_data.iloc[-1]
                
                # Glucosa matutina (5:00-9:00 del día siguiente)
                fecha_siguiente = fecha + timedelta(days=1)
                manana_data = self.df[(self.df['Fecha'] == fecha_siguiente) & 
                                    (self.df['Hora_Num'] >= 5) & 
                                    (self.df['Hora_Num'] < 9)]
                
                if len(manana_data) == 0:
                    continue
                
                glucosa_manana = manana_data['Messungen [mg/dL]'].mean()
                
                # Insulinas de la noche
                insulinas_noche = self.df[(self.df['Fecha'] == fecha) & 
                                        (self.df['Hora_Num'] >= 20) & 
                                        (self.df['Hora_Num'] < 24)]
                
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
                noches_analizadas += 1
                
            except Exception as e:
                continue
        
        self.df_decisiones = pd.DataFrame(decisiones)
        
        if len(self.df_decisiones) > 0:
            print(f"   ✅ {noches_analizadas} noches analizadas")
            print(f"   🎯 {self.df_decisiones['Resultado_Exitoso'].sum()} noches con control exitoso")
            print(f"   📊 Tasa de éxito: {self.df_decisiones['Resultado_Exitoso'].mean()*100:.1f}%")
        else:
            print("   ⚠️ No se encontraron suficientes datos nocturnos")
    
    def recomendar_insulinas(self, glucosa_actual, hora_actual):
        """Genera recomendaciones basadas en tu historial"""
        if self.df_decisiones is None or len(self.df_decisiones) < 3:
            return {
                'error': 'Necesitas más datos históricos (mínimo 3 noches)',
                'recomendacion_general': 'Usa tu criterio actual hasta tener más datos'
            }
        
        # Encontrar casos similares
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
        
        return {
            'Insulina_Rapida': round(rapida, 1),
            'Insulina_Lenta': round(lenta, 1),
            'Confianza': f"{confianza*100:.1f}%",
            'Casos_Base': len(casos_similares),
            'Casos_Exitosos': len(casos_exitosos),
            'Glucosa_Estimada': round(casos_similares['Glucosa_Manana'].mean(), 1),
            'Rango_Estimado': f"{casos_similares['Glucosa_Manana'].min():.1f}-{casos_similares['Glucosa_Manana'].max():.1f}",
            'Fuente_Recomendacion': fuente
        }
    
    def mostrar_estadisticas(self):
        """Muestra estadísticas generales"""
        if self.df_decisiones is None or len(self.df_decisiones) == 0:
            print("   ⚠️ No hay suficientes datos para estadísticas")
            return
        
        print("\n" + "="*60)
        print("📈 ESTADÍSTICAS DE TU CONTROL NOCTURNO")
        print("="*60)
        
        stats = {
            'Noches analizadas': len(self.df_decisiones),
            'Noches exitosas (70-140 mg/dL)': self.df_decisiones['Resultado_Exitoso'].sum(),
            'Tasa de éxito': f"{self.df_decisiones['Resultado_Exitoso'].mean()*100:.1f}%",
            'Glucosa promedio mañana': f"{self.df_decisiones['Glucosa_Manana'].mean():.1f} mg/dL",
            'Mejor glucosa mañana': f"{self.df_decisiones['Glucosa_Manana'].min():.1f} mg/dL",
            'Peor glucosa mañana': f"{self.df_decisiones['Glucosa_Manana'].max():.1f} mg/dL",
            'Insulina rápida promedio': f"{self.df_decisiones['Insulina_Rapida_Noche'].mean():.1f} E",
            'Insulina lenta promedio': f"{self.df_decisiones['Insulina_Lenta_Noche'].mean():.1f} E"
        }
        
        for key, value in stats.items():
            print(f"   {key}: {value}")
    
    def interfaz_usuario(self):
        """Interfaz amigable para usar el sistema"""
        print("\n" + "="*60)
        print("🎯 SISTEMA LISTO - INGRESA TUS DATOS")
        print("="*60)
        
        while True:
            print("\n--- NUEVA MEDICIÓN ---")
            print("💡 Ingresa tu glucosa antes de dormir:")
            
            try:
                glucosa = float(input("   Glucosa (mg/dL): ").strip())
                
                print("   Hora de la medición:")
                print("   Ejemplos: 22:30 o 22.5")
                hora_str = input("   Hora: ").strip()
                
                if ':' in hora_str:
                    partes = hora_str.split(':')
                    hora_decimal = int(partes[0]) + int(partes[1])/60
                else:
                    hora_decimal = float(hora_str)
                
                # Obtener recomendación
                recomendacion = self.recomendar_insulinas(glucosa, hora_decimal)
                
                if 'error' in recomendacion:
                    print(f"\n❌ {recomendacion['error']}")
                    if 'recomendacion_general' in recomendacion:
                        print(f"   💡 {recomendacion['recomendacion_general']}")
                else:
                    print("\n" + "="*40)
                    print("💡 RECOMENDACIÓN PERSONALIZADA")
                    print("="*40)
                    print(f"   💉 Insulina Rápida: {recomendacion['Insulina_Rapida']} E")
                    print(f"   💊 Insulina Lenta: {recomendacion['Insulina_Lenta']} E")
                    print(f"   🎯 Glucosa estimada mañana: {recomendacion['Glucosa_Estimada']} mg/dL")
                    print(f"   📊 Rango probable: {recomendacion['Rango_Estimado']} mg/dL")
                    print(f"   ✅ Confianza: {recomendacion['Confianza']}")
                    print(f"   📋 Basado en: {recomendacion['Casos_Base']} casos similares")
                    print(f"   🏆 Casos exitosos: {recomendacion['Casos_Exitosos']}")
                    print(f"   🔍 Fuente: {recomendacion['Fuente_Recomendacion']}")
                    print("="*40)
                
            except ValueError:
                print("❌ Por favor ingresa valores numéricos válidos")
            except Exception as e:
                print(f"❌ Error: {e}")
            
            # Preguntar si continuar
            print("\n" + "-"*30)
            continuar = input("¿Otra recomendación? (s/n): ").strip().lower()
            if continuar != 's':
                print("\n¡Gracias por usar DiabetesPro! 👋")
                break

# Ejecutar la aplicación
if __name__ == "__main__":
    try:
        app = DiabetesProWindows()
        app.mostrar_estadisticas()
        app.interfaz_usuario()
        
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        print("💡 Asegúrate de que el archivo Excel esté cerrado")
        input("Presiona Enter para salir...")
 # Agrega este método mejorado en la clase DiabetesProWindows
def recomendar_insulinas_mejorado(self, glucosa_actual, hora_actual):
    """Recomendación mejorada con lógica de respaldo"""
    
    # Primero intentamos con el método original
    recomendacion = self.recomendar_insulinas(glucosa_actual, hora_actual)
    
    # Si no hay insulinas recomendadas (0.0E), usamos lógica alternativa
    if recomendacion.get('Insulina_Rapida', 0) == 0 and recomendacion.get('Insulina_Lenta', 0) == 0:
        print("   ⚠️  No hay datos de insulinas en casos similares")
        print("   💡 Usando estrategia alternativa basada en tus promedios...")
        
        # Estrategia alternativa basada en tus promedios generales
        if glucosa_actual > 180:  # Hiperglucemia
            rapida_ajustada = self.df_decisiones['Insulina_Rapida_Noche'].mean() * 1.2
            lenta_ajustada = self.df_decisiones['Insulina_Lenta_Noche'].mean()
            fuente = "Ajuste por hiperglucemia (+20% rápida)"
        elif glucosa_actual < 70:  # Hipoglucemia
            rapida_ajustada = 0
            lenta_ajustada = self.df_decisiones['Insulina_Lenta_Noche'].mean() * 0.8
            fuente = "Ajuste por hipoglucemia (-20% lenta)"
        else:
            rapida_ajustada = self.df_decisiones['Insulina_Rapida_Noche'].mean()
            lenta_ajustada = self.df_decisiones['Insulina_Lenta_Noche'].mean()
            fuente = "Promedio general histórico"
        
        # Actualizar la recomendación
        recomendacion.update({
            'Insulina_Rapida': round(max(0, rapida_ajustada), 1),
            'Insulina_Lenta': round(max(0, lenta_ajustada), 1),
            'Fuente_Recomendacion': fuente,
            'Confianza': '65.0%',  # Confianza media para ajustes
            'Nota': 'Recomendación basada en promedios por falta de datos similares'
        })
    
    return recomendacion       