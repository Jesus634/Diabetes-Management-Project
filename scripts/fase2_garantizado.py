import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import timedelta
import os

print("🎯 FASE 2: ANÁLISIS NOCTURNO GARANTIZADO")
print("="*50)

try:
    # 1. CARGAR DATOS
    print("1. 📊 Cargando datos...")
    df = pd.read_excel('fase1_resultados_completos.xlsx', sheet_name='Datos_Completos')
    
    # Asegurar que las fechas están en formato correcto
    if 'Datum' in df.columns:
        df['Datum'] = pd.to_datetime(df['Datum']).dt.date
    else:
        # Si no existe 'Datum', crear desde 'Datum und Zeit'
        df['Datum'] = pd.to_datetime(df['Datum und Zeit']).dt.date
    
    print(f"✅ Datos cargados: {len(df)} registros")

    # 2. ANALIZAR DATOS NOCTURNOS
    print("2. 🌙 Analizando datos nocturnos (22:00 - 08:00)...")
    
    # Crear columna de hora si no existe
    if 'Stunde' not in df.columns:
        df['Stunde'] = pd.to_datetime(df['Datum und Zeit']).dt.hour
    
    df_noche = df[(df['Stunde'] >= 22) | (df['Stunde'] < 8)]
    
    if len(df_noche) == 0:
        print("⚠️ No hay datos nocturnos. Analizando todos los datos...")
        df_noche = df.copy()
    
    print(f"📈 {len(df_noche)} registros nocturnos encontrados")

    # 3. ANÁLISIS POR NOCHE
    print("3. 📋 Realizando análisis...")
    
    resultados = []
    for fecha in df_noche['Datum'].unique():
        noche_data = df_noche[df_noche['Datum'] == fecha]
        
        # Buscar insulinas de la tarde anterior (18:00-22:00)
        try:
            fecha_prev = fecha - timedelta(days=1)
            tarde_data = df[(df['Datum'] == fecha_prev) & (df['Stunde'] >= 18) & (df['Stunde'] < 22)]
        except:
            tarde_data = pd.DataFrame()
        
        analisis = {
            'Fecha': fecha,
            'Registros_Nocturnos': len(noche_data),
            'Glucosa_Promedio': noche_data['Messungen [mg/dL]'].mean(),
            'Glucosa_Min': noche_data['Messungen [mg/dL]'].min(),
            'Glucosa_Max': noche_data['Messungen [mg/dL]'].max(),
            'Insulina_Rapida_Tarde': tarde_data['Insulin_Schnell'].sum() if not tarde_data.empty else 0,
            'Insulina_Lenta_Tarde': tarde_data['Insulin_Langsam'].sum() if not tarde_data.empty else 0,
            'Variabilidad': noche_data['Messungen [mg/dL]'].std()
        }
        resultados.append(analisis)
    
    df_resultados = pd.DataFrame(resultados)
    
    # 4. RECOMENDACIONES
    print("4. 🏆 Generando recomendaciones...")
    
    # Encontrar mejores noches (glucosa entre 70-180)
    buenas_noches = df_resultados[
        (df_resultados['Glucosa_Promedio'] >= 70) & 
        (df_resultados['Glucosa_Promedio'] <= 180)
    ]
    
    if len(buenas_noches) > 0:
        mejor_noche = buenas_noches.loc[buenas_noches['Variabilidad'].idxmin()]
        
        recomendaciones = [
            "💡 RECOMENDACIONES PERSONALIZADAS:",
            f"🎯 Glucosa nocturna ideal: {mejor_noche['Glucosa_Promedio']:.1f} mg/dL",
            f"💉 Insulina rápida tarde: {mejor_noche['Insulina_Rapida_Tarde']:.1f} E",
            f"💊 Insulina lenta noche: {mejor_noche['Insulina_Lenta_Tarde']:.1f} E",
            f"📊 Variabilidad objetivo: ±{mejor_noche['Variabilidad']:.1f} mg/dL",
            "",
            "🔍 PATRONES RECOMENDADOS:",
            "• Medir glucosa entre 2-4 AM",
            "• Ajustar insulina lenta gradualmente",
            "• Mantener hidratación nocturna",
            "• Registrar síntomas nocturnos"
        ]
    else:
        recomendaciones = [
            "📋 RECOMENDACIONES GENERALES:",
            "🎯 Objetivo glucosa nocturna: 100-140 mg/dL",
            "💡 Monitorizar entre 2-4 AM",
            "⚠️ Consultar con endocrinólogo",
            "📊 Mantener registro de síntomas"
        ]

    # 5. GUARDAR RESULTADOS
    print("5. 💾 Guardando archivos...")
    
    with pd.ExcelWriter('fase2_resultados_simulacion.xlsx') as writer:
        df_resultados.to_excel(writer, sheet_name='Analisis_Noches', index=False)
        
        df_recomendaciones = pd.DataFrame({
            'Recomendaciones_Personalizadas': recomendaciones
        })
        df_recomendaciones.to_excel(writer, sheet_name='Recomendaciones', index=False)
        
        # Estadísticas generales
        stats = pd.DataFrame({
            'Metrica': ['Noches analizadas', 'Mejor glucosa promedio', 'Peor glucosa promedio', 
                       'Total insulina rápida tarde', 'Total insulina lenta tarde'],
            'Valor': [len(df_resultados), df_resultados['Glucosa_Promedio'].min(), 
                     df_resultados['Glucosa_Promedio'].max(),
                     df_resultados['Insulina_Rapida_Tarde'].sum(), 
                     df_resultados['Insulina_Lenta_Tarde'].sum()]
        })
        stats.to_excel(writer, sheet_name='Estadisticas', index=False)

    # 6. GRÁFICO
    plt.figure(figsize=(12, 6))
    
    # Gráfico de glucosa nocturna
    plt.subplot(1, 2, 1)
    plt.bar(range(len(df_resultados)), df_resultados['Glucosa_Promedio'], 
            alpha=0.7, color='lightblue', edgecolor='blue')
    plt.axhline(70, color='red', linestyle='--', alpha=0.7, label='Hipoglucemia')
    plt.axhline(180, color='orange', linestyle='--', alpha=0.7, label='Hiperglucemia')
    plt.axhline(120, color='green', linestyle='-', alpha=0.5, label='Objetivo')
    plt.title('Glucosa Nocturna Promedio')
    plt.xlabel('Noches')
    plt.ylabel('mg/dL')
    plt.legend()
    plt.grid(alpha=0.3)
    
    # Gráfico de insulinas
    plt.subplot(1, 2, 2)
    width = 0.35
    x = np.arange(len(df_resultados))
    plt.bar(x - width/2, df_resultados['Insulina_Rapida_Tarde'], width, 
            label='Rápida', alpha=0.7, color='red')
    plt.bar(x + width/2, df_resultados['Insulina_Lenta_Tarde'], width, 
            label='Lenta', alpha=0.7, color='blue')
    plt.title('Insulinas de la Tarde')
    plt.xlabel('Noches')
    plt.ylabel('Unidades (E)')
    plt.legend()
    plt.grid(alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('fase2_resultados_grafico.png', dpi=300, bbox_inches='tight')
    
    print("✅ ARCHIVOS GENERADOS CON ÉXITO:")
    print("   📄 fase2_resultados_simulacion.xlsx")
    print("   📊 fase2_resultados_grafico.png")
    print("   👉 Abre el Excel para ver tus recomendaciones!")

except Exception as e:
    print(f"❌ Error: {e}")
    print("⚠️ Asegúrate de que:")
    print("   - El archivo fase1_resultados_completos.xlsx existe")
    print("   - Tiene la hoja 'Datos_Completos'")
    print("   - Las columnas tienen los nombres correctos")

input("\n⏎ Presiona Enter para terminar...")