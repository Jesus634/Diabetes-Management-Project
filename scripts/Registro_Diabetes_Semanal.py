# Registro_Diabetes_Semanal.py
import pandas as pd
from datetime import datetime

class RegistroSemanal:
    def __init__(self):
        print("📋 REGISTRO SEMANAL COMPLETO")
        print("="*50)
        print("Registra TODOS estos datos cada noche:")
        print("1. 🌙 Glucosa nocturna + hora")
        print("2. 💉 Insulinas aplicadas + hora") 
        print("3. 🌅 Glucosa matutina + hora")
        print("="*50)
        
        # Crear DataFrame vacío
        self.datos = pd.DataFrame(columns=[
            'Fecha', 'Hora_Noche', 'Glucosa_Noche',
            'Hora_Insulina', 'Insulina_Rapida', 'Insulina_Lenta',
            'Hora_Manana', 'Glucosa_Manana', 'Observaciones'
        ])
    
    def agregar_registro_nocturno(self):
        """Agregar registro de la noche"""
        print("\n🌙 REGISTRO NOCTURNO (antes de dormir)")
        
        fecha = input("Fecha (YYYY-MM-DD) [hoy]: ") or datetime.now().strftime("%Y-%m-%d")
        hora_noche = input("Hora medición (HH:MM): ")
        glucosa_noche = float(input("Glucosa (mg/dL): "))
        hora_insulina = input("Hora insulinas (HH:MM): ")
        insulina_rapida = float(input("Insulina rápida (E): "))
        insulina_lenta = float(input("Insulina lenta (E): "))
        observaciones = input("Observaciones: ")
        
        nuevo_registro = {
            'Fecha': fecha,
            'Hora_Noche': hora_noche,
            'Glucosa_Noche': glucosa_noche,
            'Hora_Insulina': hora_insulina,
            'Insulina_Rapida': insulina_rapida,
            'Insulina_Lenta': insulina_lenta,
            'Hora_Manana': '',
            'Glucosa_Manana': '',
            'Observaciones': observaciones
        }
        
        self.datos = pd.concat([self.datos, pd.DataFrame([nuevo_registro])], ignore_index=True)
        print("✅ Registro nocturno guardado")
    
    def completar_registro_matutino(self):
        """Completar con datos matutinos"""
        print("\n🌅 REGISTRO MATUTINO (al despertar)")
        
        if len(self.datos) == 0:
            print("❌ Primero agrega registro nocturno")
            return
        
        # Mostrar último registro nocturno
        ultimo = self.datos.iloc[-1]
        print(f"📋 Último registro: {ultimo['Fecha']} - {ultimo['Glucosa_Noche']} mg/dL")
        
        hora_manana = input("Hora medición (HH:MM): ")
        glucosa_manana = float(input("Glucosa (mg/dL): "))
        
        self.datos.at[self.datos.index[-1], 'Hora_Manana'] = hora_manana
        self.datos.at[self.datos.index[-1], 'Glucosa_Manana'] = glucosa_manana
        
        print("✅ Registro matutino completado")
    
    def guardar_excel(self):
        """Guardar en Excel"""
        nombre_archivo = f"Registro_Diabetes_{datetime.now().strftime('%Y%m%d')}.xlsx"
        self.datos.to_excel(nombre_archivo, index=False)
        print(f"💾 Datos guardados en: {nombre_archivo}")
        return nombre_archivo

# Ejecutar registro
def main_registro():
    registro = RegistroSemanal()
    
    while True:
        print("\n📝 OPCIONES:")
        print("1. 🌙 Agregar registro nocturno")
        print("2. 🌅 Completar registro matutino")
        print("3. 💾 Guardar y salir")
        
        opcion = input("Selecciona opción (1-3): ")
        
        if opcion == '1':
            registro.agregar_registro_nocturno()
        elif opcion == '2':
            registro.completar_registro_matutino()
        elif opcion == '3':
            archivo = registro.guardar_excel()
            print(f"🎯 ¡Registro completo! Usaremos: {archivo}")
            break
        else:
            print("❌ Opción inválida")

if __name__ == "__main__":
    main_registro()