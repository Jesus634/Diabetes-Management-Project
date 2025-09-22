import os

ruta_proyecto = r"C:\Users\jesus\OneDrive\Diabetes-Management-Project"

try:
    archivos = os.listdir(ruta_proyecto)
    print("Archivos en la carpeta del proyecto:")
    for archivo in archivos:
        print(archivo)
except Exception as e:
    print(f"Error al listar archivos: {e}")