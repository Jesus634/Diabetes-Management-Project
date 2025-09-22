import os
from pathlib import Path

def mostrar_estructura_carpeta(ruta_base):
    print("📂 ESTRUCTURA DE CARPETA DIABETES-MANAGEMENT-PROJECT:")
    print("="*60)
    
    base_path = Path(ruta_base)
    
    if not base_path.exists():
        print(f"❌ La ruta no existe: {ruta_base}")
        return
    
    for root, dirs, files in os.walk(base_path):
        # Calcular nivel de indentación
        level = root.replace(str(base_path), '').count(os.sep)
        indent = ' ' * 2 * level
        print(f"{indent}📁 {os.path.basename(root)}/")
        
        sub_indent = ' ' * 2 * (level + 1)
        for file in files:
            # Mostrar tamaño del archivo
            file_path = os.path.join(root, file)
            size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
            size_kb = size / 1024
            print(f"{sub_indent}📄 {file} ({size_kb:.1f} KB)")

# Usar tu ruta exacta
ruta_principal = r"C:\Users\jesus\OneDrive\Diabetes-Management-Project"
mostrar_estructura_carpeta(ruta_principal)

# También mostrar archivos importantes específicos
print("\n🔍 BUSCANDO ARCHIVOS CLAVE:")
archivos_clave = [
    "Mi_Diabetes_2025.xlsx",
    "DiabetesPro_Windows.py",
    "DiabetesPro_Mobile.py", 
    "fase1_analisis_completo.py",
    "fase2_simulador_efecto_alba.py"
]

for archivo in archivos_clave:
    ruta_archivo = Path(ruta_principal) / archivo
    if ruta_archivo.exists():
        print(f"✅ {archivo} - ENCONTRADO")
    else:
        print(f"❌ {archivo} - NO ENCONTRADO")