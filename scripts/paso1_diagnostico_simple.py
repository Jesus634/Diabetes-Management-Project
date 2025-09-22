# paso1_diagnostico_simple.py
import os
from pathlib import Path

def diagnostico_simple():
    ruta = Path(r"C:\Users\jesus\OneDrive\Diabetes-Management-Project")
    
    print("🔍 DIAGNÓSTICO SIMPLE - SOLO LECTURA")
    print("=" * 50)
    
    if not ruta.exists():
        print("❌ La carpeta no existe")
        print("💡 Por favor, verifica la ruta en el Explorador de Archivos")
        return
    
    print(f"✅ Carpeta encontrada: {ruta}")
    
    # Listar solo archivos en la carpeta principal
    print("\n📂 CONTENIDO DE LA CARPETA PRINCIPAL:")
    print("-" * 40)
    
    try:
        items = list(ruta.iterdir())
        if not items:
            print("La carpeta está vacía")
            return
        
        for item in items:
            if item.is_file():
                size = item.stat().st_size / 1024
                print(f"📄 {item.name} ({size:.1f} KB)")
            else:
                print(f"📁 {item.name}/")
                
    except PermissionError:
        print("❌ Error de permisos. Ejecuta como administrador?")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    diagnostico_simple()
    input("\n⏎ Presiona Enter para salir...")