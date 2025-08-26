import csv
import os
import sys
from pathlib import Path
import re

def ingresar_ips_manualmente():
    """Permite ingresar IPs manualmente"""
    print("\n📝 INGRESO MANUAL DE IPs")
    print("=" * 30)
    print("Ingresa las IPs una por línea (presiona Enter sin texto para finalizar)")
    
    ips = []
    contador = 1
    
    while True:
        try:
            ip = input(f"IP {contador}: ").strip()
            if not ip:  # Enter sin texto = terminar
                break
            
            if validar_ip(ip):
                ips.append(ip)
                contador += 1
                print(f"✅ IP válida agregada")
            else:
                print(f"❌ IP inválida: {ip}")
                
        except KeyboardInterrupt:
            print(f"\n🛑 Cancelado por el usuario")
            sys.exit(1)
    
    if not ips:
        print("❌ No se ingresaron IPs válidas")
        return None
    
    print(f"\n✅ Se ingresaron {len(ips)} IPs válidas")
    return ips

def validar_ip(ip):
    """Valida si una cadena es una dirección IP válida"""
    patron = r'^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'
    return re.match(patron, ip) is not None

def leer_ips_archivo(archivo):
    """Lee IPs desde un archivo y las valida"""
    if not os.path.exists(archivo):
        print(f"❌ Error: No se encontró el archivo '{archivo}'")
        print(f"📍 Directorio actual: {os.getcwd()}")
        return None
    
    try:
        with open(archivo, 'r', encoding='utf-8') as f:
            lineas = [line.strip() for line in f if line.strip()]
        
        # Filtrar y validar IPs
        ips_validas = []
        ips_invalidas = []
        
        for linea in lineas:
            if validar_ip(linea):
                ips_validas.append(linea)
            else:
                ips_invalidas.append(linea)
        
        if ips_invalidas:
            print(f"⚠️  Se encontraron {len(ips_invalidas)} entradas inválidas:")
            for ip_invalida in ips_invalidas[:5]:  # Mostrar solo las primeras 5
                print(f"   - {ip_invalida}")
            if len(ips_invalidas) > 5:
                print(f"   ... y {len(ips_invalidas) - 5} más")
        
        return ips_validas
    
    except Exception as e:
        print(f"❌ Error al leer el archivo: {e}")
        return None

def crear_csv_columna(ips, nombre_archivo):
    """Crea CSV con IPs en columna vertical"""
    with open(nombre_archivo, 'w', newline='', encoding='utf-8') as archivo:
        writer = csv.writer(archivo)
        writer.writerow(['IP_Address'])  # Encabezado más descriptivo
        for ip in ips:
            writer.writerow([ip])

def crear_csv_fila(ips, nombre_archivo):
    """Crea CSV con IPs en fila horizontal"""
    with open(nombre_archivo, 'w', newline='', encoding='utf-8') as archivo:
        writer = csv.writer(archivo)
        writer.writerow(['IP_Addresses'])  # Encabezado
        writer.writerow(ips)

def crear_csv_con_metadatos(ips, nombre_archivo):
    """Crea CSV con IPs y metadatos adicionales"""
    with open(nombre_archivo, 'w', newline='', encoding='utf-8') as archivo:
        writer = csv.writer(archivo)
        writer.writerow(['Index', 'IP_Address', 'Class', 'Private'])
        
        for i, ip in enumerate(ips, 1):
            # Determinar clase de IP (simplificado)
            primer_octeto = int(ip.split('.')[0])
            if primer_octeto <= 127:
                clase = 'A'
            elif primer_octeto <= 191:
                clase = 'B'
            elif primer_octeto <= 223:
                clase = 'C'
            else:
                clase = 'D/E'
            
            # Determinar si es privada
            es_privada = (
                ip.startswith('10.') or
                ip.startswith('192.168.') or
                (ip.startswith('172.') and 16 <= int(ip.split('.')[1]) <= 31)
            )
            
            writer.writerow([i, ip, clase, 'Yes' if es_privada else 'No'])

def crear_formato_especifico(ips, nombre_archivo):
    """Crea archivo con el formato específico solicitado: "IP", "IP", etc."""
    with open(nombre_archivo, 'w', encoding='utf-8') as archivo:
        # Formatear cada IP con comillas dobles
        ips_formateadas = [f'"{ip}"' for ip in ips]
        
        # Agrupar en líneas de 4 IPs para mejor legibilidad
        lineas = []
        for i in range(0, len(ips_formateadas), 4):
            grupo = ips_formateadas[i:i+4]
            linea = "    " + ", ".join(grupo)
            if i + 4 < len(ips_formateadas):  # Si no es la última línea
                linea += ","
            lineas.append(linea)
        
        # Escribir el resultado
        archivo.write("\n".join(lineas))

def crear_archivo_texto(ips, nombre_archivo, separador=','):
    """Crea archivo de texto con separador personalizable"""
    with open(nombre_archivo, 'w', encoding='utf-8') as archivo:
        archivo.write(separador.join(ips))

def main():
    # Buscar el archivo en múltiples ubicaciones
    posibles_ubicaciones = [
        "IPS.txt",  # Directorio actual
        os.path.join(os.path.dirname(__file__), "IPS.txt"),  # Mismo directorio que el script
        os.path.join("Documents", "identificador de pais phyton", "IPS.txt"),  # En tu carpeta del proyecto
        r"C:\Users\psaloj\Documents\identificador de pais phyton\IPS.txt"  # Ruta completa
    ]
    
    archivo_entrada = None
    for ubicacion in posibles_ubicaciones:
        if os.path.exists(ubicacion):
            archivo_entrada = ubicacion
            break
    
    print("🔄 Convertidor Avanzado de IPs a CSV")
    print("=" * 40)
    
    if not archivo_entrada:
        print("❌ No se encontró el archivo 'IPS.txt' en las ubicaciones:")
        for ubicacion in posibles_ubicaciones:
            print(f"   - {os.path.abspath(ubicacion)}")
        print("\n💡 SOLUCIONES:")
        print("1. Crea el archivo 'IPS.txt' en el mismo directorio que este script")
        print("2. O copia el archivo a una de las ubicaciones mostradas arriba")
        print("3. O ingresa las IPs manualmente (presiona Enter para continuar)")
        
        respuesta = input("\n¿Quieres ingresar las IPs manualmente? (s/n): ").lower().strip()
        if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
            ips = ingresar_ips_manualmente()
        else:
            sys.exit(1)
    else:
        print(f"📁 Archivo encontrado en: {archivo_entrada}")
        # Leer y validar IPs
        ips = leer_ips_archivo(archivo_entrada)
        if not ips:
            sys.exit(1)
    
    print(f"✅ Se cargaron {len(ips)} IPs válidas")
    
    # Crear directorio de salida
    directorio_salida = "output"
    Path(directorio_salida).mkdir(exist_ok=True)
    
    try:
        # Generar diferentes formatos
        archivos_creados = []
        
        # 1. CSV columna básico
        archivo = f"{directorio_salida}/ips_columna.csv"
        crear_csv_columna(ips, archivo)
        archivos_creados.append(("CSV Columna", archivo))
        
        # 2. CSV fila
        archivo = f"{directorio_salida}/ips_fila.csv"
        crear_csv_fila(ips, archivo)
        archivos_creados.append(("CSV Fila", archivo))
        
        # 3. CSV con metadatos
        archivo = f"{directorio_salida}/ips_con_metadatos.csv"
        crear_csv_con_metadatos(ips, archivo)
        archivos_creados.append(("CSV con Metadatos", archivo))
        
        # 4. Texto separado por comas
        archivo = f"{directorio_salida}/ips_comas.txt"
        crear_archivo_texto(ips, archivo, ',')
        archivos_creados.append(("Texto (comas)", archivo))
        
        # 5. Texto separado por punto y coma
        archivo = f"{directorio_salida}/ips_puntoycoma.txt"
        crear_archivo_texto(ips, archivo, ';')
        archivos_creados.append(("Texto (punto y coma)", archivo))
        
        # 6. Formato específico solicitado
        archivo = f"{directorio_salida}/ips_formato_especifico.txt"
        crear_formato_especifico(ips, archivo)
        archivos_creados.append(("Formato Específico", archivo))
        
        # 7. Lista para scripts Python
        archivo = f"{directorio_salida}/ips_lista_python.txt"
        with open(archivo, 'w', encoding='utf-8') as f:
            f.write("ips = [\n")
            for ip in ips:
                f.write(f"    '{ip}',\n")
            f.write("]\n")
        archivos_creados.append(("Lista Python", archivo))
        
        # Mostrar resumen
        print(f"\n📊 RESUMEN DE PROCESAMIENTO:")
        print(f"✅ {len(ips)} IPs procesadas exitosamente")
        print(f"✅ {len(archivos_creados)} archivos generados")
        print(f"📁 Archivos guardados en: {directorio_salida}/")
        
        print(f"\n📄 ARCHIVOS CREADOS:")
        for tipo, ruta in archivos_creados:
            tamaño = os.path.getsize(ruta)
            print(f"  - {tipo:20} | {os.path.basename(ruta):25} | {tamaño:4} bytes")
        
        # Vista previa
        print(f"\n👀 VISTA PREVIA (primeras 5 IPs):")
        for i, ip in enumerate(ips[:5], 1):
            print(f"  {i}. {ip}")
        
        if len(ips) > 5:
            print(f"  ... y {len(ips) - 5} más")
        
        # Estadísticas adicionales
        ips_privadas = sum(1 for ip in ips if (
            ip.startswith('10.') or
            ip.startswith('192.168.') or
            (ip.startswith('172.') and 16 <= int(ip.split('.')[1]) <= 31)
        ))
        
        print(f"\n📈 ESTADÍSTICAS:")
        print(f"  - IPs privadas: {ips_privadas}")
        print(f"  - IPs públicas: {len(ips) - ips_privadas}")
        
    except Exception as e:
        print(f"❌ Error durante el procesamiento: {e}")
        sys.exit(1)
    
    print(f"\n🎯 ¡Proceso completado exitosamente!")

if __name__ == "__main__":
    main()