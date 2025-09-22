# explorar_estructura.py
import os
from pathlib import Path

def explorar_estructura():
    ruta_base = Path(r"C:\Users\jesus\OneDrive\Diabetes-Management-Project")
    
    print("🔍 EXPLORANDO ESTRUCTURA EXISTENTE")
    print("=" * 60)
    
    carpetas_clave = [
        "Datos",
        "codigo", 
        "scripts",
        "App_Movil",
        "documentacion"
    ]
    
    for carpeta in carpetas_clave:
        ruta_carpeta = ruta_base / carpeta
        print(f"\n📁 {carpeta}/:")
        
        if not ruta_carpeta.exists():
            print("   ❌ No existe")
            continue
            
        try:
            items = list(ruta_carpeta.iterdir())
            if not items:
                print("   ⚠️ Vacía")
            else:
                for item in items:
                    if item.is_file():
                        size = item.stat().st_size / 1024
                        print(f"   📄 {item.name} ({size:.1f} KB)")
                    else:
                        print(f"   📁 {item.name}/")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Buscar archivos Excel específicamente en toda la estructura
    print("\n🔎 BUSCANDO ARCHIVOS EXCEL:")
    print("-" * 40)
    
    archivos_excel = list(ruta_base.rglob("*.xlsx"))
    archivos_excel.extend(ruta_base.rglob("*.xls"))
    
    if not archivos_excel:
        print("❌ No se encontraron archivos Excel")
    else:
        for archivo in archivos_excel:
            size = archivo.stat().st_size / 1024
            print(f"✅ {archivo.relative_to(ruta_base)} ({size:.1f} KB)")

if __name__ == "__main__":
    explorar_estructura()
    input("\n⏎ Presiona Enter para salir...")