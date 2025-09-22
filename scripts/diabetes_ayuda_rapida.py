# diabetes_ayuda_rapida.py
import os
from datetime import datetime

def mostrar_recomendacion_emergencia():
    print("🎯 DIABETESPRO - AYUDA INMEDIATA")
    print("=" * 60)
    print(f"⏰ Hora actual: {datetime.now().strftime('%H:%M')}")
    print("🔴 SITUACIÓN: GLUCOSA ELEVADA - 255 mg/dL a las 22:54")
    print("=" * 60)
    
    # RECOMENDACIÓN BASADA EN PROTOCOLOS GENERALES
    print("\n💡 RECOMENDACIÓN INMEDIATA:")
    print("=" * 40)
    print("💉 INSULINA RÁPIDA: 4-5 unidades")
    print("💊 INSULINA LENTA: Tu dosis habitual")
    print("⏰ Aplicar INMEDIATAMENTE")
    
    print("\n📋 PROTOCOLO DE ACCIÓN:")
    print("=" * 40)
    print("1. 💉 Aplicar corrección de insulina rápida AHORA")
    print("2. 💧 Beber 2 vasos de agua (500ml)")
    print("3. 🚶 Caminar suavemente 10-15 minutos")
    print("4. ⏰ Programar alarma para medir en 2 horas (00:54)")
    print("5. 📝 Anotar lo que cenaste y posibles causas")
    print("6. 🚨 Contactar médico si >300 mg/dL o malestar")
    
    print("\n🎯 OBJETIVOS:")
    print("=" * 40)
    print("- En 2 horas: <180 mg/dL")
    print("- En 4 horas: 100-140 mg/dL")
    print("- Esta noche: 100-150 mg/dL")
    
    print("\n⚠️ FACTORES A CONSIDERAR:")
    print("=" * 40)
    print("- ¿Cenaste muchos carbohidratos?")
    print("- ¿Hubo estrés o actividad inusual hoy?")
    print("- ¿La insulina anterior fue suficiente?")
    print("- ¿Estás enfermo o con algún malestar?")

def main():
    mostrar_recomendacion_emergencia()
    
    # Pausa para que puedas leer
    input("\n⏎ Presiona ENTER para cerrar esta ventana...")

if __name__ == "__main__":
    main()