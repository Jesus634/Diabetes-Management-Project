# fase1_completa_corregida.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, time

print("🎯 FASE 1 COMPLETA - CON INSULINAS CORRECTAS")
print("="*50)

# Cargar datos con insulinas ya extraídas
df = pd.read_excel('datos_con_insulinas.xlsx')
df['Datum und Zeit'] = pd.to_datetime(df['Datum und Zeit'])
df['Datum'] = df['Datum und Zeit'].dt.date
df['Uhrzeit'] = df['Datum und Zeit'].dt.time
df['Stunde'] = df['Datum und Zeit'].dt.hour
df['Wochentag'] = df['Datum und Zeit'].dt.day_name()

print(f"✅ Datos cargados: {len(df)} registros")
print(f"💉 Insulinas: {df['Insulin_Schnell'].sum():.0f}E rápida, {df['Insulin_Langsam'].sum():.0f}E lenta")

# 1. ANÁLISIS ESTADÍSTICO
print("\n1. 📈 ANÁLISIS ESTADÍSTICO COMPLETO")
print("-" * 40)

stats_data = {
    'Métrica': [
        'Total registros', 'Días monitoreados', 'Mediciones de glucosa',
        'Promedio glucosa', 'Máxima glucosa', 'Mínima glucosa',
        'Total insulina rápida', 'Total insulina lenta',
        'Registros con insulina rápida', 'Registros con insulina lenta',
        'Días con insulina rápida', 'Días con insulina lenta'
    ],
    'Valor': [
        len(df),
        df['Datum'].nunique(),
        df['Messungen [mg/dL]'].count(),
        f"{df['Messungen [mg/dL]'].mean():.1f} mg/dL",
        f"{df['Messungen [mg/dL]'].max()} mg/dL",
        f"{df['Messungen [mg/dL]'].min()} mg/dL",
        f"{df['Insulin_Schnell'].sum():.0f} E",
        f"{df['Insulin_Langsam'].sum():.0f} E",
        f"{(df['Insulin_Schnell'] > 0).sum()}",
        f"{(df['Insulin_Langsam'] > 0).sum()}",
        f"{df[df['Insulin_Schnell'] > 0]['Datum'].nunique()}",
        f"{df[df['Insulin_Langsam'] > 0]['Datum'].nunique()}"
    ]
}

stats_df = pd.DataFrame(stats_data)
print(stats_df.to_string(index=False))

# 2. ANÁLISIS TEMPORAL
print("\n2. ⏰ ANÁLISIS POR PERÍODOS DEL DÍA")
print("-" * 40)

def categorizar_hora(hora):
    if hora < 6: return 'Madrugada (0-6)'
    elif hora < 12: return 'Mañana (6-12)'
    elif hora < 18: return 'Tarde (12-18)'
    else: return 'Noche (18-24)'

df['Periodo_Dia'] = df['Stunde'].apply(categorizar_hora)

periodo_stats = df.groupby('Periodo_Dia').agg({
    'Messungen [mg/dL]': ['mean', 'std', 'count'],
    'Insulin_Schnell': 'sum',
    'Insulin_Langsam': 'sum'
}).round(1)

print(periodo_stats)

# 3. GRÁFICOS MEJORADOS
print("\n3. 🎨 GENERANDO GRÁFICOS MEJORADOS")
print("-" * 40)

fig, axes = plt.subplots(2, 2, figsize=(15, 12))

# Gráfico 1: Distribución de glucosa
axes[0,0].hist(df['Messungen [mg/dL]'].dropna(), bins=20, alpha=0.7, color='skyblue', edgecolor='black')
axes[0,0].axvline(70, color='red', linestyle='--', label='Hipoglucemia (<70)')
axes[0,0].axvline(180, color='orange', linestyle='--', label='Hiperglucemia (>180)')
axes[0,0].set_xlabel('Glucosa (mg/dL)')
axes[0,0].set_ylabel('Frecuencia')
axes[0,0].set_title('DISTRIBUCIÓN DE NIVELES DE GLUCOSA')
axes[0,0].legend()
axes[0,0].grid(True, alpha=0.3)

# Gráfico 2: Insulinas por período
periodos = ['Madrugada (0-6)', 'Mañana (6-12)', 'Tarde (12-18)', 'Noche (18-24)']
insulina_rapida = [df[df['Periodo_Dia'] == p]['Insulin_Schnell'].sum() for p in periodos]
insulina_lenta = [df[df['Periodo_Dia'] == p]['Insulin_Langsam'].sum() for p in periodos]

x = np.arange(len(periodos))
width = 0.35
axes[0,1].bar(x - width/2, insulina_rapida, width, label='Insulina Rápida', alpha=0.7, color='lightcoral')
axes[0,1].bar(x + width/2, insulina_lenta, width, label='Insulina Lenta', alpha=0.7, color='lightblue')
axes[0,1].set_ylabel('Unidades de Insulina (E)')
axes[0,1].set_title('INSULINAS ADMINISTRADAS POR PERÍODO')
axes[0,1].set_xticks(x)
axes[0,1].set_xticklabels(periodos, rotation=45)
axes[0,1].legend()
axes[0,1].grid(True, alpha=0.3)

# Gráfico 3: Glucosa por período
glucosa_promedio = [df[df['Periodo_Dia'] == p]['Messungen [mg/dL]'].mean() for p in periodos]
axes[1,0].bar(periodos, glucosa_promedio, alpha=0.7, color='lightgreen')
axes[1,0].axhline(100, color='green', linestyle='--', alpha=0.7, label='Objetivo (100)')
axes[1,0].set_ylabel('Glucosa Promedio (mg/dL)')
axes[1,0].set_title('GLUCOSA PROMEDIO POR PERÍODO')
axes[1,0].tick_params(axis='x', rotation=45)
axes[1,0].legend()
axes[1,0].grid(True, alpha=0.3)

# Gráfico 4: Tendencia temporal
glucosa_diaria = df.groupby('Datum')['Messungen [mg/dL]'].mean()
axes[1,1].plot(glucosa_diaria.index.astype(str), glucosa_diaria.values, 'o-', alpha=0.7, color='purple')
axes[1,1].axhline(70, color='red', linestyle='--', alpha=0.5, label='Límite inferior')
axes[1,1].axhline(180, color='orange', linestyle='--', alpha=0.5, label='Límite superior')
axes[1,1].set_xlabel('Fecha')
axes[1,1].set_ylabel('Glucosa Promedio (mg/dL)')
axes[1,1].set_title('TENDENCIA DIARIA DE GLUCOSA')
axes[1,1].tick_params(axis='x', rotation=45)
axes[1,1].legend()
axes[1,1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('fase1_resultados_completos.png', dpi=300, bbox_inches='tight')

# 4. GUARDAR RESULTADOS
print("\n4. 💾 GUARDANDO RESULTADOS COMPLETOS")
print("-" * 40)

with pd.ExcelWriter('fase1_analisis_final.xlsx') as writer:
    df.to_excel(writer, sheet_name='Datos_Completos', index=False)
    stats_df.to_excel(writer, sheet_name='Estadisticas_Generales', index=False)
    periodo_stats.to_excel(writer, sheet_name='Analisis_Por_Periodo')
    glucosa_diaria.reset_index().to_excel(writer, sheet_name='Tendencia_Diaria', index=False)

print("✅ ANÁLISIS COMPLETADO EXITOSAMENTE!")
print("📁 ARCHIVOS GENERADOS:")
print("   • fase1_resultados_completos.png (Gráficos)")
print("   • fase1_analisis_final.xlsx (Datos completos)")

plt.show()

input("\n⏎ Presiona Enter para terminar...")