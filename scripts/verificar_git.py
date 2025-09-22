# verificar_git.py
import os
from pathlib import Path

def verificar_git():
    ruta_base = Path(r"C:\Users\jesus\OneDrive\Diabetes-Management-Project")
    git_dir = ruta_base / ".git"
    
    print("🔧 VERIFICACIÓN DE GIT")
    print("=" * 50)
    
    if not git_dir.exists():
        print("❌ No hay repositorio Git inicializado.")
        return False
    
    print("✅ Repositorio Git inicializado.")
    
    # Verificar archivos de configuración
    config_path = git_dir / "config"
    if config_path.exists():
        print("📄 Archivo de configuración Git encontrado.")
        # Leer la configuración para ver el remoto
        with open(config_path, 'r') as f:
            contenido = f.read()
            if '[remote "origin"]' in contenido:
                print("✅ Remoto 'origin' configurado.")
            else:
                print("❌ No hay remoto 'origin' configurado.")
    else:
        print("❌ No se encuentra el archivo de configuración Git.")
    
    # Verificar el estado de los archivos
    print("\n📊 ESTADO DE LOS ARCHIVOS (aproximado):")
    # Intentar ejecutar 'git status' desde Python
    try:
        import subprocess
        result = subprocess.run(['git', 'status'], cwd=ruta_base, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Comando 'git status' ejecutado correctamente.")
            # Mostrar solo las primeras líneas del estado
            lineas = result.stdout.split('\n')
            for linea in lineas[:10]:  # Primeras 10 líneas
                print(f"   {linea}")
        else:
            print("❌ Error al ejecutar 'git status'.")
            print(f"   Error: {result.stderr}")
    except Exception as e:
        print(f"❌ No se pudo ejecutar 'git status': {e}")
    
    return True

if __name__ == "__main__":
    verificar_git()
    input("\n⏎ Presiona Enter para salir...")