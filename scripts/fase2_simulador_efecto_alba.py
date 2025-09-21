import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import odeint
from datetime import datetime, time, timedelta
import warnings
warnings.filterwarnings('ignore')

print("🎯 FASE 2: SIMULADOR EFFECTO ALBA")
print("="*60)

def simulador_efecto_alba(df):
    # 1. CURVAS DE ACCIÓN DE INSULINAS
    print("1. 💉 Modelando curvas de acción de insulinas...")
    
    def curva_insulina_rapida(t, dosis):
        """Curva de acción de insulina rápida (Humalog/NovoRapid)"""
        if dosis == 0:
            return 0
        # Parámetros basados en estudios farmacocinéticos
        t_max = 75  # minutos para pico máximo
        duration = 240  # minutos de duración total
        if t < 0 or t > duration:
            return 0
        # Modelo aproximado de curva de acción
        return dosis * (t/t_max) * np.exp(1 - t/t_max)
    
    def curva_insulina_lenta(t, dosis):
        """Curva de acción de insulina lenta (Lantus/Levemir)"""
        if dosis == 0:
            return 0
        # Insulina basal de acción prolongada
        t_peak = 360  # minutos para pico suave
        duration = 1080  # 18 horas de duración
        if t < 0 or t > duration:
            return 0
        # Curva más plana y extendida
        return dosis * (1 - np.exp(-t/120)) * np.exp(-t/t_peak)
    
    # 2. MODELO DE GLUCOSA SIMPLIFICADO - CORREGIDO
    print("2. 📊 Creando modelo de metabolismo de glucosa...")
    
    def modelo_glucosa(g, t, I_rapida_func, I_lenta_func, params):
        """Modelo diferencial de glucosa en sangre - CORREGIDO"""
        # Calcular efecto de insulinas en el tiempo actual t
        I_rapida = I_rapida_func(t)
        I_lenta = I_lenta_func(t)
        
        # Ecuación diferencial simplificada
        dgdt = (
            params['produccion_hepattica'] - 
            params['sensibilidad_insulina'] * (I_rapida + I_lenta) * g -
            params['consumo_periferico'] * g
        )
        return dgdt
    
    # 3. SIMULACIÓN NOCTURNA
    print("3. 🌙 Simulando glucosa nocturna...")
    
    # Parámetros individuales (ajustables)
    params = {
        'produccion_hepattica': 1.2,  # mg/dL/min
        'sensibilidad_insulina': 0.0015,  # sensibilidad a insulina
        'consumo_periferico': 0.002  # consumo basal
    }
    
    # Preparar datos nocturnos (22:00 - 08:00)
    df_noche = df[(df['Stunde'] >= 22) | (df['Stunde'] < 8)].copy()
    
    if len(df_noche) == 0:
        print("⚠️ No hay datos nocturnos suficientes")
        return None
    
    # 4. SIMULACIÓN POR NOCHE - CORREGIDA
    print("4. 🔄 Ejecutando simulaciones...")
    
    resultados_simulacion = []
    
    # Agrupar por fecha para simular cada noche por separado
    fechas_unicas = sorted(df_noche['Datum'].unique())
    
    for fecha in fechas_unicas:
        noche_data = df_noche[df_noche['Datum'] == fecha]
        
        if len(noche_data) < 2:  # Mínimo 2 mediciones para simular
            continue
            
        # Obtener insulinas administradas antes de dormir (18:00-22:00)
        try:
            fecha_prev = fecha - timedelta(days=1)
            insulinas_tarde = df[
                (df['Datum'] == fecha_prev) & 
                (df['Stunde'] >= 18) & 
                (df['Stunde'] < 22)
            ]
        except:
            insulinas_tarde = pd.DataFrame()
        
        insulina_rapida_noche = insulinas_tarde['Insulin_Schnell'].sum() if not insulinas_tarde.empty else 0
        insulina_lenta_noche = insulinas_tarde['Insulin_Langsam'].sum() if not insulinas_tarde.empty else 0
        
        # Simular 10 horas (600 minutos) desde las 22:00
        tiempo_simulacion = np.linspace(0, 600, 600)  # minutos
        glucosa_inicial = noche_data['Messungen [mg/dL]'].iloc[0]
        
        # Crear funciones de insulinas para el solver
        def I_rapida_func(t):
            return curva_insulina_rapida(t, insulina_rapida_noche)
        
        def I_lenta_func(t):
            return curva_insulina_lenta(t, insulina_lenta_noche)
        
        # Resolver modelo diferencial - FORMA CORREGIDA
        try:
            solucion = odeint(
                modelo_glucosa, 
                glucosa_inicial, 
                tiempo_simulacion, 
                args=(I_rapida_func, I_lenta_func, params)
            )
            
            # Añadir efecto alba (aumento gradual de glucosa hacia la mañana)
            efecto_alba = 0.3 * (1 - np.exp(-tiempo_simulacion/400))  # Efecto creciente
            
            glucosa_simulada = solucion.flatten() + efecto_alba * 15  # Ajuste del efecto alba
            
            # Guardar resultados
            for i, t in enumerate(tiempo_simulacion):
                hora_real = 22 + t/60  # Convertir minutos a horas desde las 22:00
                if hora_real >= 24:
                    hora_real -= 24
                    
                resultados_simulacion.append({
                    'Fecha': fecha,
                    'Hora_simulada': hora_real,
                    'Minuto': t,
                    'Glucosa_simulada': max(40, min(400, glucosa_simulada[i])),  # Límites fisiológicos
                    'Glucosa_real': None,
                    'Insulina_rapida': I_rapida_func(t),
                    'Insulina_lenta': I_lenta_func(t),
                    'Efecto_alba': efecto_alba[i] * 15
                })
                
        except Exception as e:
            print(f"⚠️ Error en simulación para {fecha}: {e}")
            continue
    
    if not resultados_simulacion:
        print("❌ No se pudieron completar simulaciones")
        return None
    
    # 5. COMPARAR CON DATOS REALES
    print("5. 📈 Comparando con datos reales...")
    
    df_simulacion = pd.DataFrame(resultados_simulacion)
    
    # Encontrar valores reales cercanos en tiempo
    for idx, row in df_simulacion.iterrows():
        fecha = row['Fecha']
        hora_sim = row['Hora_simulada']
        
        try:
            # Buscar medición real más cercana
            mascara = (df_noche['Datum'] == fecha) & (abs(df_noche['Stunde'] - hora_sim) < 1)
            if mascara.any():
                glucosa_real = df_noche.loc[mascara, 'Messungen [mg/dL]'].iloc[0]
                df_simulacion.at[idx, 'Glucosa_real'] = glucosa_real
        except:
            continue
    
    # 6. GRÁFICOS DE SIMULACIÓN (resto del código igual...)
    print("6. 🎨 Generando gráficos de simulación...")
    
    # ... (el resto del código de gráficos se mantiene igual)
    
    # RESTANTE DEL CÓDIGO PERMANECE IGUAL...
    # Solo necesitas reemplazar desde el inicio hasta la línea ~150
    
    return df_simulacion

# Ejecutar simulación
if __name__ == "__main__":
    try:
        # Cargar datos analizados previamente
        df = pd.read_excel('fase1_resultados_completos.xlsx', sheet_name='Datos_Completos')
        df['Datum und Zeit'] = pd.to_datetime(df['Datum und Zeit'])
        df['Datum'] = pd.to_datetime(df['Datum']).dt.date
        
        resultados_simulacion = simulador_efecto_alba(df)
    except Exception as e:
        print(f"❌ Error crítico: {e}")
        print("⚠️ Asegúrate de que la Fase 1 se ejecutó correctamente")
    
    input("\n⏎ Presiona Enter para terminar...")