# DiabetesPro_GuardadoAutomatico.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.neighbors import NearestNeighbors
import os
import warnings
warnings.filterwarnings('ignore')

print("🎯 DIABETESPRO - GUARDADO AUTOMÁTICO HABILITADO")
print("="*60)

class DiabetesProGuardado:
    def __init__(self, data_path='Mi_Diabetes_2025.xlsx'):
        self.data_path = data_path
        self.df_decisiones = None
        self.cargar_datos()
        self.crear_base_decisiones()
        self.inicializar_archivo_guardado()  # ¡NUEVO: Crear archivo si no existe!
    
    def inicializar_archivo_guardado(self):
        """Crea el archivo de decisiones guardadas si no existe"""
        if not os.path.exists('mis_decisiones_guardadas.xlsx'):
            # Crear archivo vacío con la estructura correcta
            df_vacio = pd.DataFrame(columns=[
                'Fecha', 'Hora_Noche', 'Glucosa_Noche', 
                'Insulina_Rapida_Noche', 'Insulina_Lenta_Noche',
                'Glucosa_Manana', 'Resultado_Exitoso', 'Tipo',
                'Fecha_Guardado', 'Comentarios'
            ])
            df_vacio.to_excel('mis_decisiones_guardadas.xlsx', index=False)
            print("   📁 Archivo 'mis_decisiones_guardadas.xlsx' creado")
    
    def cargar_datos(self):
        """Carga datos históricos"""
        print("1. 📊 CARGANDO DATOS...")
        
        self.df = pd.read_excel(self.data_path)
        
        # Convertir fechas
        self.df['Fecha_Hora'] = pd.to_datetime(self.df['Datum und Zeit'])
        self.df['Fecha'] = self.df['Fecha_Hora'].dt.date
        self.df['Hora_Num'] = self.df['Fecha_Hora'].dt.hour + self.df['Fecha_Hora'].dt.minute/60
        
        # Extraer insulinas
        def extraer_insulinas(medikament):
            if pd.isna(medikament): return 0, 0
            text = str(medikament)
            schnell, langsam = 0, 0
            
            if 'Fast-acting Insulin' in text:
                try:
                    parts = text.split('Fast-acting Insulin:')
                    if len(parts) > 1:
                        num_part = parts[1].split('E')[0].strip()
                        schnell = float(num_part)
                except:
                    schnell = 0
            
            if 'Long-acting Insulin' in text:
                try:
                    parts = text.split('Long-acting Insulin:')
                    if len(parts) > 1:
                        num_part = parts[1].split('E')[0].strip()
                        langsam = float(num_part)
                except:
                    langsam = 0
            
            return schnell, langsam
        
        insulin_results = self.df['Medikament'].apply(extraer_insulinas)
        self.df['Insulin_Schnell'] = [r[0] for r in insulin_results]
        self.df['Insulin_Langsam'] = [r[1] for r in insulin_results]
        
        print(f"   ✅ {len(self.df)} registros históricos cargados")
    
    def crear_base_decisiones(self):
        """Crea la base de decisiones"""
        print("\n2. 💾 ANALIZANDO DECISIONES...")
        
        decisiones = []
        
        # 1. Cargar decisiones guardadas previas
        try:
            if os.path.exists('mis_decisiones_guardadas.xlsx'):
                df_guardadas = pd.read_excel('mis_decisiones_guardadas.xlsx')
                for _, row in df_guardadas.iterrows():
                    decision = {
                        'Fecha': row['Fecha'],
                        'Hora_Noche': row['Hora_Noche'],
                        'Glucosa_Noche': row['Glucosa_Noche'],
                        'Insulina_Rapida_Noche': row['Insulina_Rapida_Noche'],
                        'Insulina_Lenta_Noche': row['Insulina_Lenta_Noche'],
                        'Glucosa_Manana': row['Glucosa_Manana'],
                        'Resultado_Exitoso': row['Resultado_Exitoso'],
                        'Tipo': 'Guardado'
                    }
                    decisiones.append(decision)
                print(f"   💾 {len(df_guardadas)} decisiones guardadas cargadas")
        except Exception as e:
            print(f"   ⚠️ Error cargando decisiones guardadas: {e}")
        
        # 2. Analizar datos históricos del Excel
        for fecha in sorted(self.df['Fecha'].unique()):
            try:
                # Buscar medición nocturna (20:00 - 06:00)
                mascara_noche = (
                    (self.df['Fecha'] == fecha) & 
                    (self.df['Hora_Num'] >= 20) | 
                    ((self.df['Fecha'] == fecha + timedelta(days=1)) & 
                     (self.df['Hora_Num'] < 6))
                )
                
                noche_data = self.df[mascara_noche]
                if len(noche_data) == 0:
                    continue
                
                ultima_medicion = noche_data.iloc[-1]
                
                # Buscar glucosa matutina (06:00 - 10:00 del día siguiente)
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
                
                # Calcular insulinas nocturnas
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
                    'Resultado_Exitoso': 70 <= glucosa_manana <= 140,
                    'Tipo': 'Histórico'
                }
                
                # Verificar que no sea duplicado de una decisión guardada
                es_duplicado = False
                for dec in decisiones:
                    if (dec['Fecha'] == decision['Fecha'] and 
                        abs(dec['Hora_Noche'] - decision['Hora_Noche']) < 0.1):
                        es_duplicado = True
                        break
                
                if not es_duplicado:
                    decisiones.append(decision)
                
            except Exception as e:
                continue
        
        self.df_decisiones = pd.DataFrame(decisiones)
        
        if len(self.df_decisiones) > 0:
            print(f"   ✅ {len(self.df_decisiones)} decisiones en total")
            
            # Guardar archivo combinado
            self.df_decisiones.to_excel('TODAS_las_decisiones.xlsx', index=False)
            print("   💾 'TODAS_las_decisiones.xlsx' actualizado")
    
    def guardar_decision_usuario(self, glucosa, hora, rapida, lenta):
        """Guarda una nueva decisión del usuario"""
        try:
            # Cargar decisiones existentes
            if os.path.exists('mis_decisiones_guardadas.xlsx'):
                df_existente = pd.read_excel('mis_decisiones_guardadas.xlsx')
            else:
                df_existente = pd.DataFrame(columns=[
                    'Fecha', 'Hora_Noche', 'Glucosa_Noche', 
                    'Insulina_Rapida_Noche', 'Insulina_Lenta_Noche',
                    'Glucosa_Manana', 'Resultado_Exitoso', 'Tipo',
                    'Fecha_Guardado', 'Comentarios'
                ])
            
            # Crear nueva decisión
            nueva_decision = {
                'Fecha': datetime.now().date(),
                'Hora_Noche': hora,
                'Glucosa_Noche': glucosa,
                'Insulina_Rapida_Noche': rapida,
                'Insulina_Lenta_Noche': lenta,
                'Glucosa_Manana': None,
                'Resultado_Exitoso': None,
                'Tipo': 'Guardado',
                'Fecha_Guardado': datetime.now(),
                'Comentarios': 'Decisión guardada por el usuario'
            }
            
            # Agregar y guardar
            df_nuevo = pd.concat([df_existente, pd.DataFrame([nueva_decision])], ignore_index=True)
            df_nuevo.to_excel('mis_decisiones_guardadas.xlsx', index=False)
            
            print("   ✅ Decisión guardada en 'mis_decisiones_guardadas.xlsx'")
            print("   🔄 Reinicia el programa para que use tus nuevas decisiones")
            
        except Exception as e:
            print(f"   ❌ Error guardando: {e}")
    
    def recomendar_insulinas(self, glucosa_actual, hora_actual):
        """Recomienda insulinas"""
        if self.df_decisiones is None or len(self.df_decisiones) < 2:
            return {'error': 'Necesitas más datos para recomendaciones'}
        
        # Filtrar decisiones con resultados
        df_con_resultados = self.df_decisiones[self.df_decisiones['Glucosa_Manana'].notna()]
        
        if len(df_con_resultados) < 2:
            return {'error': 'Necesitas más datos con resultados matutinos'}
        
        X = df_con_resultados[['Glucosa_Noche', 'Hora_Noche']].values
        caso_actual = np.array([[glucosa_actual, hora_actual]])
        
        n_vecinos = min(5, len(X))
        nn = NearestNeighbors(n_neighbors=n_vecinos, metric='euclidean')
        nn.fit(X)
        distancias, indices = nn.kneighbors(caso_actual)
        
        casos_similares = df_con_resultados.iloc[indices[0]]
        casos_exitosos = casos_similares[casos_similares['Resultado_Exitoso'] == True]
        
        if len(casos_exitosos) > 0:
            rapida = casos_exitosos['Insulina_Rapida_Noche'].mean()
            lenta = casos_exitosos['Insulina_Lenta_Noche'].mean()
            confianza = len(casos_exitosos) / len(casos_similares)
        else:
            rapida = casos_similares['Insulina_Rapida_Noche'].mean()
            lenta = casos_similares['Insulina_Lenta_Noche'].mean()
            confianza = 0.3
        
        # Ajustes
        if glucosa_actual > 180:
            rapida *= 1.2
            lenta *= 1.1
        elif glucosa_actual < 70:
            rapida = max(0, rapida * 0.5)
            lenta *= 0.8
        
        return {
            'Insulina_Rapida': round(max(0, rapida), 1),
            'Insulina_Lenta': round(max(0, lenta), 1),
            'Confianza': f"{confianza*100:.1f}%",
            'Casos_Base': len(casos_similares),
            'Glucosa_Estimada': round(casos_similares['Glucosa_Manana'].mean(), 1)
        }
    
    def interfaz_usuario(self):
        """Interfaz de usuario"""
        print("\n" + "="*60)
        print("🎯 INGRESA TUS DATOS - SE GUARDARÁN AUTOMÁTICAMENTE")
        print("="*60)
        
        while True:
            try:
                print("\n--- NUEVA MEDICIÓN ---")
                glucosa = float(input("   Glucosa (mg/dL): ").strip())
                
                print("   Hora (HH:MM o decimal):")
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
                    print("   💡 Usa tu criterio y guardaremos tu decisión")
                    
                    rapida = float(input("   Insulina rápida que usarás: ").strip())
                    lenta = float(input("   Insulina lenta que usarás: ").strip())
                    
                    self.guardar_decision_usuario(glucosa, hora, rapida, lenta)
                    
                else:
                    print("\n" + "="*50)
                    print("💡 RECOMENDACIÓN")
                    print("="*50)
                    print(f"   💉 Rápida: {recomendacion['Insulina_Rapida']} E")
                    print(f"   💊 Lenta: {recomendacion['Insulina_Lenta']} E")
                    print(f"   🎯 Glucosa estimada: {recomendacion['Glucosa_Estimada']} mg/dL")
                    print(f"   ✅ Confianza: {recomendacion['Confianza']}")
                    print("="*50)
                    
                    # Preguntar si usar la recomendación
                    usar = input("\n¿Usar esta recomendación? (s/n): ").strip().lower()
                    if usar == 's':
                        self.guardar_decision_usuario(glucosa, hora, 
                                                     recomendacion['Insulina_Rapida'], 
                                                     recomendacion['Insulina_Lenta'])
                    else:
                        rapida = float(input("   Insulina rápida que usarás: ").strip())
                        lenta = float(input("   Insulina lenta que usarás: ").strip())
                        self.guardar_decision_usuario(glucosa, hora, rapida, lenta)
                
            except ValueError:
                print("❌ Ingresa valores válidos")
            except Exception as e:
                print(f"❌ Error: {e}")
            
            continuar = input("\n¿Otra recomendación? (s/n): ").strip().lower()
            if continuar != 's':
                print("\n¡Decisión guardada! 👋")
                print("💾 Archivo 'mis_decisiones_guardadas.xlsx' creado/actualizado")
                break

# Ejecutar
if __name__ == "__main__":
    try:
        app = DiabetesProGuardado()
        app.interfaz_usuario()
    except Exception as e:
        print(f"❌ Error: {e}")
        input("Presiona Enter para salir...")