import os

ruta = r"C:\Users\jesus\OneDrive\Diabetes-Management-Project"

print("📋 LISTADO COMPLETO DE ARCHIVOS:")
print("=" * 50)

archivos = os.listdir(ruta)
for i, archivo in enumerate(archivos, 1):
    ruta_completa = os.path.join(ruta, archivo)
    if os.path.isfile(ruta_completa):
        tamaño = os.path.getsize(ruta_completa) / 1024
        print(f"{i:2d}. 📄 {archivo} ({tamaño:.1f} KB)")
    else:
        print(f"{i:2d}. 📁 {archivo}/")

print(f"\nTotal: {len(archivos)} elementos")