import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import timedelta
import warnings
warnings.filterwarnings('ignore')

print("🎯 FASE 2: SIMULADOR SIMPLIFICADO")
print("="*50)

# Cargar datos
df = pd.read_excel('fase1_resultados_completos.xlsx', sheet_name='Datos_Completos')
df['Datum'] = pd.to_datetime(df['Datum'])

print("1. 📊 Analizando datos nocturnos...")

# Filtrar datos nocturnos (22:00 - 08:00)
df_noche = df[(df['Stunde'] >= 22) | (df['Stunde'] < 8)]

if len(df_noche) == 0:
    print("❌ No hay datos nocturnos para analizar")
else:
    print(f"✅ {len(df_noche)} registros nocturnos encontrados")
    
    # Análisis por noche
    noches_analisis = []
    
    for fecha in df_noche['Datum'].unique():
        noche_data = df_noche[df_noche['Datum'] == fecha]
        tarde_data = df[(df['Datum'] == fecha - timedelta(days=1)) & (df['Stunde'] >= 18) & (df['Stunde'] < 22)]
        
        analisis = {
            'Fecha': fecha,
            'Registros_nocturnos': len(noche_data),
            'Glucosa_promedio': noche_data['Messungen [mg/dL]'].mean(),
            'Glucosa_min': noche_data['Messungen [mg/dL]'].min(),
            'Glucosa_max': noche_data['Messungen [mg/dL]'].max(),
            'Insulina_rapida_tarde': tarde_data['Insulin_Schnell'].sum(),
            'Insulina_lenta_tarde': tarde_data['Insulin_Langsam'].sum(),
            'Variabilidad': noche_data['Messungen [mg/dL]'].std()
        }
        noches_analisis.append(analisis)
    
    # Crear DataFrame de resultados
    df_resultados = pd.DataFrame(noches_analisis)
    
    # Identificar mejores prácticas
    mejor_noche = df_resultados.loc[df_resultados['Glucosa_promedio'].between(80, 140)].copy()
    
    if len(mejor_noche) > 0:
        mejor_noche = mejor_noche.loc[mejor_noche['Variabilidad'].idxmin()]
        
        recomendaciones = [
            "📋 RECOMENDACIONES BASADAS EN TUS MEJORES NOCHES:",
            f"🎯 Objetivo glucosa nocturna: {mejor_noche['Glucosa_promedio']:.1f} mg/dL",
            f"💉 Insulina rápida por tarde: {mejor_noche['Insulina_rapida_tarde']:.1f} E",
            f"💊 Insulina lenta por noche: {mejor_noche['Insulina_lenta_tarde']:.1f} E", 
            f"📊 Variabilidad ideal: ±{mejor_noche['Variabilidad']:.1f} mg/dL",
            "",
            "🔍 PATRONES RECOMENDADOS:",
            "• Medir glucosa a las 3 AM para detectar hipoglucemias",
            "• Ajustar insulina lenta si glucosa nocturna es inconsistent",
            "• Evitar carbohidratos después de las 20:00",
            "• Mantener hidratación durante la noche"
        ]
    else:
        recomendaciones = [
            "⚠️ NO SE ENCONTRARON NOCHES ÓPTIMAS",
            "Recomendaciones generales:",
            "• Objetivo glucosa nocturna: 100-140 mg/dL",
            "• Monitorizar entre 2-4 AM",
            "• Ajustar insulina lenta gradualmente",
            "• Consultar con endocrinólogo para ajuste de dosis"
        ]
    
    # Guardar resultados
    with pd.ExcelWriter('fase2_resultados_simulacion.xlsx') as writer:
        df_resultados.to_excel(writer, sheet_name='Analisis_Noches', index=False)
        
        df_recomendaciones = pd.DataFrame({'Recomendaciones': recomendaciones})
        df_recomendaciones.to_excel(writer, sheet_name='Recomendaciones', index=False)
    
    # Gráfico simple
    plt.figure(figsize=(10, 6))
    plt.bar(range(len(df_resultados)), df_resultados['Glucosa_promedio'], 
            alpha=0.7, color='skyblue')
    plt.axhline(100, color='green', linestyle='--', label='Objetivo mínimo')
    plt.axhline(140, color='orange', linestyle='--', label='Objetivo máximo')
    plt.xlabel('Noches analizadas')
    plt.ylabel('Glucosa Promedio (mg/dL)')
    plt.title('Glucosa Nocturna Promedio por Noche')
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig('fase2_analisis_noches.png', dpi=300)
    
    print("✅ Archivos generados:")
    print("   • fase2_resultados_simulacion.xlsx")
    print("   • fase2_analisis_noches.png")
    print("\n📋 RECOMENDACIONES GUARDADAS EN EL EXCEL")

print("\n🎯 FASE 2 COMPLETADA")
input("⏎ Presiona Enter para terminar...")