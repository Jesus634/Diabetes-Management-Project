# configurador_proyecto.py
import os
import shutil
from pathlib import Path
import json

class ConfiguradorProyecto:
    def __init__(self):
        self.ruta_base = Path(r"C:\Users\jesus\OneDrive\Diabetes-Management-Project")
        self.archivos_importantes = [
            "Mi_Diabetes_2025.xlsx",
            "DiabetesPro_Windows.py",
            "DiabetesPro_Mobile.py",
            "fase1_analisis_completo.py",
            "fase2_simulador_efecto_alba.py"
        ]
    
    def verificar_estructura(self):
        print("🔍 VERIFICANDO ESTRUCTURA DEL PROYECTO...")
        print("=" * 50)
        
        if not self.ruta_base.exists():
            print("❌ No se encuentra la carpeta base")
            return False
        
        print(f"✅ Carpeta base encontrada: {self.ruta_base}")
        
        # Listar contenido
        print("\n📂 CONTENIDO ACTUAL:")
        for item in self.ruta_base.iterdir():
            tipo = "📁" if item.is_dir() else "📄"
            print(f"   {tipo} {item.name}")
        
        return True
    
    def verificar_archivos_importantes(self):
        print("\n🔎 BUSCANDO ARCHIVOS IMPORTANTES...")
        print("=" * 50)
        
        faltantes = []
        for archivo in self.archivos_importantes:
            ruta_archivo = self.ruta_base / archivo
            if ruta_archivo.exists():
                print(f"✅ {archivo}")
            else:
                print(f"❌ {archivo} - NO ENCONTRADO")
                faltantes.append(archivo)
        
        return faltantes
    
    def crear_estructura_recomendada(self):
        print("\n🏗️ CREANDO ESTRUCTURA RECOMENDADA...")
        print("=" * 50)
        
        carpetas_recomendadas = [
            "datos",
            "codigo",
            "documentacion", 
            "backups",
            "reportes"
        ]
        
        for carpeta in carpetas_recomendadas:
            ruta_carpeta = self.ruta_base / carpeta
            ruta_carpeta.mkdir(exist_ok=True)
            print(f"📁 Creando carpeta: {carpeta}")
    
    def generar_archivo_configuracion(self):
        config = {
            "ruta_proyecto": str(self.ruta_base),
            "ultima_actualizacion": "2024-12-18",
            "version": "1.0",
            "archivos_importantes": self.archivos_importantes
        }
        
        with open(self.ruta_base / "config_proyecto.json", "w") as f:
            json.dump(config, f, indent=2)
        
        print("✅ Archivo de configuración creado")

def main():
    configurador = ConfiguradorProyecto()
    
    if configurador.verificar_estructura():
        faltantes = configurador.verificar_archivos_importantes()
        
        if faltantes:
            print(f"\n⚠️ Faltan {len(faltantes)} archivos importantes")
        else:
            print("\n🎉 Todos los archivos importantes están presentes")
        
        # Crear estructura organizada
        configurador.crear_estructura_recomendada()
        configurador.generar_archivo_configuracion()
        
        print("\n✅ CONFIGURACIÓN COMPLETADA")
        print("\n📋 PRÓXIMOS PASOS:")
        print("1. Reorganizar archivos en las nuevas carpetas")
        print("2. Configurar GitHub para control de versiones")
        print("3. Establecer respaldos automáticos")

if __name__ == "__main__":
    main()