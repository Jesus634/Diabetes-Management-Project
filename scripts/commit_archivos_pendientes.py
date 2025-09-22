# commit_archivos_pendientes.py
import subprocess
from pathlib import Path

def commit_archivos_pendientes():
    ruta_base = Path(r"C:\Users\jesus\OneDrive\Diabetes-Management-Project")
    
    print("💾 COMMIT DE ARCHIVOS PENDIENTES")
    print("=" * 50)
    
    try:
        # Agregar todos los archivos no rastreados
        subprocess.run(["git", "add", "."], cwd=ruta_base, check=True)
        print("✅ Archivos agregados al área de staging")
        
        # Hacer commit
        subprocess.run([
            "git", "commit", "-m", 
            "📦 Agregar archivos de configuración y scripts de diagnóstico\n\n- config_proyecto.json\n- Scripts de exploración de estructura\n- Scripts de listado de archivos"
        ], cwd=ruta_base, check=True)
        print("✅ Commit realizado")
        
        # Hacer push al remoto
        subprocess.run(["git", "push"], cwd=ruta_base, check=True)
        print("✅ Push a GitHub realizado")
        
        # Verificar estado
        result = subprocess.run(["git", "status"], cwd=ruta_base, capture_output=True, text=True)
        print("\n📊 ESTADO FINAL:")
        print(result.stdout)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error en el proceso Git: {e}")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")

if __name__ == "__main__":
    commit_archivos_pendientes()
    input("\n⏎ Presiona Enter para salir...")