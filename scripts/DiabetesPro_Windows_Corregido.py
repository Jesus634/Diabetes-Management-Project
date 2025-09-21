# DiabetesPro_Windows_Corregido.py
import pandas as pd
import numpy as np
from datetime import datetime, time, timedelta
from sklearn.neighbors import NearestNeighbors
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

class DiabetesProWindows:
    def __init__(self, data_path='Mi_Diabetes_2025.xlsx'):
        print("🎯 DIABETESPRO - SISTEMA CORREGIDO")
        print("="*60)
        
        self.data_path = data_path
        self.df_decisiones = None
        self.cargar_datos()
        self.crear_base_decisiones()
    
    def cargar_datos(self):
        """Carga y prepara los datos históricos"""
        print("1. 📊 CARGANDO TU HISTORIAL...")
        
        try:
            self.df = pd.read_excel(self.data_path)
            print(f"   ✅ Archivo encontrado: {self.data_path}")
        except Exception as e:
            print(f"❌ Error al cargar: {e}")
            input("Presiona Enter para salir...")
            exit()
        
        # Verificar columnas disponibles
        print(f"   📋 Columnas en tu Excel: {list(self.df.columns)}")
        
        # Preparar datos
        if 'Datum und Zeit' in self.df.columns:
            self.df['Fecha_Hora'] = pd.to_datetime(self.df['Datum und Zeit'])
        else:
            print("❌ No se encuentra la columna 'Datum und Zeit'")
            print("   🔍 Revisa el nombre de las columnas en tu Excel")
            input("Presiona Enter para salir...")
            exit()
        
        self.df['Fecha'] = self.df['Fecha_Hora'].dt.date
        self.df['Hora'] = self.df['Fecha_Hora'].dt.time
        self.df['Hora_Num'] = self.df['Fecha_Hora'].dt.hour + self.df['Fecha_Hora'].dt.minute/60
        
        # Extraer insulinas - versión más robusta
        print("   🔍 Buscando datos de insulinas...")
        
        if 'Medikament' in self.df.columns:
            def extraer_insulinas(medikament):
                if pd.isna(medikament): 
                    return 0, 0
                    
                text = str(medikament).lower()
                schnell, langsam = 0, 0
                
                # Múltiples patrones para insulina rápida
                patrones_rapida = ['fast-acting', 'humalog', 'rapid', 'rápida', 'novorapid']
                for patron in patrones_rapida:
                    if patron in text:
                        parts = text.split(patron)
                        if len(parts) > 1:
                            num_part = parts[1].split('e')[0].strip()
                            num_part = ''.join([c for c in num_part if c.isdigit() or c == '.'])
                            if num_part:
                                schnell = float(num_part)
                                break
                
                # Múltiples patrones para insulina lenta
                patrones_lenta = ['long-acting', 'humulin', 'lenta', 'lantus', 'levemir', 'basal']
                for patron in patrones_lenta:
                    if patron in text:
                        parts = text.split(patron)
                        if len(parts) > 1:
                            num_part = parts[1].split('e')[0].strip()
                            num_part = ''.join([c for c in num_part if c.isdigit() or c == '.'])
                            if num_part:
                                langsam = float(num_part)
                                break
                
                return schnell, langsam
            
            insulin_results = self.df['Medikament'].apply(extraer_insulinas)
            self.df['Insulin_Schnell'] = [r[0] for r in insulin_results]
            self.df['Insulin_Langsam'] = [r[1] for r in insulin_results]
        else:
            print("   ⚠️ No se encuentra columna 'Medikament'. Creando columnas vacías.")
            self.df['Insulin_Schnell'] = 0
            self.df['Insulin_Langsam'] = 0
        
        print(f"   ✅ {len(self.df)} registros procesados")
        print(f"   💉 Insulinas rápidas detectadas: {self.df['Insulin_Schnell'].sum():.1f} E")
        print(f"   💊 Insulinas lentas detectadas: {self.df['Insulin_Langsam'].sum():.1f} E")
    
    def crear_base_decisiones(self):
        """Crea la base de decisiones - Versión mejorada"""
        print("\n2. 💾 ANALIZANDO PATRONES...")
        
        decisiones = []
        
        for fecha in sorted(self.df['Fecha'].unique()):
            try:
                print(f"   📅 Analizando {fecha}...")
                
                # Buscar TODAS las mediciones del día
                dia_data = self.df[self.df['Fecha'] == fecha]
                
                # Encontrar última medición nocturna (18:00-6:00)
                noche_data = dia_data[(dia_data['Hora_Num'] >= 18) | (dia_data['Hora_Num'] < 6)]
                
                if len(noche_data) == 0:
                    print(f"     ⚠️ Sin datos nocturnos")
                    continue
                
                ultima_medicion = noche_data.iloc[-1]
                print(f"     🌙 Última medición: {ultima_medicion['Hora_Num']:.2f}h - {ultima_medicion['Messungen [mg/dL]']} mg/dL")
                
                # Buscar glucosa matutina (5:00-12:00 del día siguiente)
                fecha_siguiente = fecha + timedelta(days=1)
                manana_data = self.df[(self.df['Fecha'] == fecha_siguiente) & 
                                    (self.df['Hora_Num'] >= 5) & 
                                    (self.df['Hora_Num'] < 12)]
                
                if len(manana_data) == 0:
                    print(f"     ⚠️ Sin datos matutinos del día siguiente")
                    continue
                
                glucosa_manana = manana_data['Messungen [mg/dL]'].mean()
                print(f"     ☀️  Glucosa mañana: {glucosa_manana:.1f} mg/dL")
                
                # Insulinas administradas (18:00-6:00)
                insulinas_noche = noche_data
                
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
                print(f"     ✅ Noche agregada al análisis")
                
            except Exception as e:
                print(f"     ❌ Error analizando {fecha}: {e}")
                continue
        
        self.df_decisiones = pd.DataFrame(decisiones)
        
        if len(self.df_decisiones) > 0:
            print(f"\n   ✅ {len(self.df_decisiones)} noches analizadas correctamente")
            print(f"   🎯 {self.df_decisiones['Resultado_Exitoso'].sum()} noches con control exitoso")
            print(f"   📊 Tasa de éxito: {self.df_decisiones['Resultado_Exitoso'].mean()*100:.1f}%")
            
            # Guardar automáticamente
            self.guardar_resultados()
        else:
            print("   ❌ No se pudieron analizar suficientes noches")
            print("   💡 Revisa que tengas:")
            print("      - Mediciones nocturnas")
            print("      - Mediciones matutinas del día siguiente")
            print("      - Datos consistentes")
    
    def guardar_resultados(self):
        """Guarda los resultados automáticamente"""
        try:
            # Guardar análisis de decisiones
            self.df_decisiones.to_excel('analisis_noches.xlsx', index=False)
            
            # Guardar resumen estadístico
            resumen = {
                'Metrica': ['Noches analizadas', 'Noches exitosas', 'Tasa de éxito', 
                           'Glucosa promedio mañana', 'Insulina rápida promedio',
                           'Insulina lenta promedio'],
                'Valor': [len(self.df_decisiones), 
                         self.df_decisiones['Resultado_Exitoso'].sum(),
                         f"{self.df_decisiones['Resultado_Exitoso'].mean()*100:.1f}%",
                         f"{self.df_decisiones['Glucosa_Manana'].mean():.1f} mg/dL",
                         f"{self.df_decisiones['Insulina_Rapida_Noche'].mean():.1f} E",
                         f"{self.df_decisiones['Insulina_Lenta_Noche'].mean():.1f} E"]
            }
            
            df_resumen = pd.DataFrame(resumen)
            df_resumen.to_excel('resumen_estadisticas.xlsx', index=False)
            
            print("   💾 Resultados guardados en:")
            print("      - analisis_noches.xlsx")
            print("      - resumen_estadisticas.xlsx")
            
        except Exception as e:
            print(f"   ⚠️ Error guardando resultados: {e}")
    
    def interfaz_usuario(self):
        """Interfaz mejorada con opción de guardar"""
        print("\n" + "="*60)
        print("🎯 SISTEMA LISTO - INGRESA TUS DATOS")
        print("="*60)
        
        while True:
            print("\n--- NUEVA MEDICIÓN ---")
            
            try:
                # Ingresar glucosa
                glucosa_input = input("   Glucosa (mg/dL): ").strip()
                if not glucosa_input:
                    print("   ⚠️ Debes ingresar un valor")
                    continue
                glucosa = float(glucosa_input)
                
                # Ingresar hora
                print("   Hora (formato 24h):")
                print("   Ejemplos: 22:30 o 22.5")
                hora_input = input("   Hora: ").strip()
                
                if ':' in hora_input:
                    partes = hora_input.split(':')
                    if len(partes) != 2:
                        print("   ❌ Formato incorrecto. Usa HH:MM")
                        continue
                    hora_decimal = int(partes[0]) + int(partes[1])/60
                else:
                    try:
                        hora_decimal = float(hora_input)
                    except:
                        print("   ❌ Hora inválida")
                        continue
                
                # Obtener recomendación
                recomendacion = self.recomendar_insulinas(glucosa, hora_decimal)
                
                if 'error' in recomendacion:
                    print(f"\n❌ {recomendacion['error']}")
                else:
                    print("\n" + "="*50)
                    print("💡 RECOMENDACIÓN")
                    print("="*50)
                    print(f"   💉 Insulina Rápida: {recomendacion['Insulina_Rapida']} E")
                    print(f"   💊 Insulina Lenta: {recomendacion['Insulina_Lenta']} E")
                    print(f"   🎯 Glucosa estimada: {recomendacion['Glucosa_Estimada']} mg/dL")
                    print(f"   ✅ Confianza: {recomendacion['Confianza']}")
                    print("="*50)
                    
                    # Preguntar si guardar esta decisión
                    guardar = input("\n¿Guardar esta decisión? (s/n): ").strip().lower()
                    if guardar == 's':
                        self.guardar_decision(glucosa, hora_decimal, recomendacion)
                        print("   💾 Decisión guardada para futuro análisis")
                
            except ValueError:
                print("❌ Ingresa valores numéricos válidos")
            except Exception as e:
                print(f"❌ Error: {e}")
            
            continuar = input("\n¿Otra recomendación? (s/n): ").strip().lower()
            if continuar != 's':
                print("\n¡Hasta pronto! 👋")
                break
    
    def guardar_decision(self, glucosa, hora, recomendacion):
        """Guarda una nueva decisión para mejorar el sistema"""
        try:
            nueva_decision = {
                'Fecha': datetime.now().date(),
                'Hora_Noche': hora,
                'Glucosa_Noche': glucosa,
                'Insulina_Rapida_Noche': recomendacion['Insulina_Rapida'],
                'Insulina_Lenta_Noche': recomendacion['Insulina_Lenta'],
                'Glucosa_Manana': None,  # Se completará mañana
                'Resultado_Exitoso': None
            }
            
            # Cargar decisiones existentes o crear nuevas
            try:
                decisiones_existentes = pd.read_excel('decisiones_guardadas.xlsx')
                todas_decisiones = pd.concat([decisiones_existentes, pd.DataFrame([nueva_decision])], ignore_index=True)
            except:
                todas_decisiones = pd.DataFrame([nueva_decision])
            
            todas_decisiones.to_excel('decisiones_guardadas.xlsx', index=False)
            
        except Exception as e:
            print(f"⚠️ Error guardando decisión: {e}")

# Ejecutar la aplicación
if __name__ == "__main__":
    try:
        app = DiabetesProWindows()
        app.interfaz_usuario()
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        input("Presiona Enter para salir...")