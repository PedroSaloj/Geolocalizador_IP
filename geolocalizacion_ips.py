#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analizador de Geolocalización de IPs
Obtiene información geográfica de direcciones IP y genera reportes en múltiples formatos.
"""

import urllib.request
import urllib.error
import json
import time
import os
from collections import defaultdict
from datetime import datetime
from typing import List, Dict, Optional

class IPGeolocator:
    """Clase para analizar geolocalización de direcciones IP"""
    
    def __init__(self, delay: float = 1.0):
        """
        Inicializa el geolocalizador
        
        Args:
            delay: Tiempo de espera entre peticiones para evitar rate limiting
        """
        self.delay = delay
        self.api_url = "http://ip-api.com/json/{ip}?fields=country,countryCode,region,regionName,city,isp,as,query,status,message"
        self.user_agent = "Python-GeoIP-Analyzer/2.0"
        self.timeout = 10
        
    def get_ip_info(self, ip: str) -> Dict:
        """
        Obtiene información geográfica de una IP
        
        Args:
            ip: Dirección IP a consultar
            
        Returns:
            Diccionario con información de la IP
        """
        try:
            url = self.api_url.format(ip=ip)
            request = urllib.request.Request(url)
            request.add_header('User-Agent', self.user_agent)
            
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = response.read().decode('utf-8')
                resp = json.loads(data)
                
            # Verificar si la respuesta es exitosa
            if resp.get('status') == 'fail':
                return {
                    'ip': ip,
                    'status': 'error',
                    'error': resp.get('message', 'Error desconocido'),
                    'country': 'Error API',
                    'country_code': '',
                    'region': '',
                    'region_name': '',
                    'city': '',
                    'isp': '',
                    'as': ''
                }
            
            return {
                'ip': ip,
                'status': 'success',
                'country': resp.get('country', 'Desconocido'),
                'country_code': resp.get('countryCode', ''),
                'region': resp.get('region', ''),
                'region_name': resp.get('regionName', ''),
                'city': resp.get('city', ''),
                'isp': resp.get('isp', ''),
                'as': resp.get('as', ''),
                'error': None
            }
            
        except urllib.error.HTTPError as e:
            return {
                'ip': ip,
                'status': 'error',
                'error': f'HTTP Error {e.code}',
                'country': 'Error HTTP',
                'country_code': '',
                'region': '',
                'region_name': '',
                'city': '',
                'isp': '',
                'as': ''
            }
        except urllib.error.URLError as e:
            return {
                'ip': ip,
                'status': 'error',
                'error': f'Conexión: {e.reason}',
                'country': 'Error de conexión',
                'country_code': '',
                'region': '',
                'region_name': '',
                'city': '',
                'isp': '',
                'as': ''
            }
        except json.JSONDecodeError:
            return {
                'ip': ip,
                'status': 'error',
                'error': 'Respuesta JSON inválida',
                'country': 'Respuesta inválida',
                'country_code': '',
                'region': '',
                'region_name': '',
                'city': '',
                'isp': '',
                'as': ''
            }
        except Exception as e:
            return {
                'ip': ip,
                'status': 'error',
                'error': str(e),
                'country': 'Error',
                'country_code': '',
                'region': '',
                'region_name': '',
                'city': '',
                'isp': '',
                'as': ''
            }
    
    def analyze_ips(self, ips: List[str]) -> List[Dict]:
        """
        Analiza una lista de IPs
        
        Args:
            ips: Lista de direcciones IP
            
        Returns:
            Lista con información de cada IP
        """
        results = []
        total_ips = len(ips)
        
        print(f"Analizando {total_ips} direcciones IP...")
        print("-" * 60)
        
        for i, ip in enumerate(ips, 1):
            print(f"[{i:3d}/{total_ips}] Procesando {ip}...", end=" ")
            
            result = self.get_ip_info(ip)
            results.append(result)
            
            if result['status'] == 'success':
                print(f"✓ {result['country']}")
            else:
                print(f"✗ {result['error']}")
            
            # Pausa entre peticiones para evitar rate limiting
            if i < total_ips:
                time.sleep(self.delay)
        
        return results
    
    def group_by_country(self, results: List[Dict]) -> Dict[str, List[Dict]]:
        """Agrupa resultados por país"""
        countries = defaultdict(list)
        for result in results:
            countries[result['country']].append(result)
        return dict(countries)
    
    def generate_summary(self, results: List[Dict]) -> Dict:
        """Genera resumen estadístico"""
        total = len(results)
        successful = sum(1 for r in results if r['status'] == 'success')
        failed = total - successful
        
        countries = self.group_by_country(results)
        
        return {
            'total_ips': total,
            'successful': successful,
            'failed': failed,
            'success_rate': (successful / total * 100) if total > 0 else 0,
            'unique_countries': len([c for c in countries.keys() if not c.startswith('Error')]),
            'countries': countries
        }

class ReportGenerator:
    """Generador de reportes en múltiples formatos"""
    
    @staticmethod
    def generate_txt_summary(summary: Dict, filename: str = "ip_analysis_summary.txt"):
        """Genera reporte resumen en formato TXT"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("REPORTE DE ANÁLISIS DE GEOLOCALIZACIÓN DE IPs\n")
            f.write("=" * 60 + "\n")
            f.write(f"Fecha y hora: {timestamp}\n\n")
            
            f.write("RESUMEN ESTADÍSTICO:\n")
            f.write("-" * 20 + "\n")
            f.write(f"Total de IPs analizadas: {summary['total_ips']}\n")
            f.write(f"Análisis exitosos: {summary['successful']}\n")
            f.write(f"Análisis fallidos: {summary['failed']}\n")
            f.write(f"Tasa de éxito: {summary['success_rate']:.1f}%\n")
            f.write(f"Países únicos encontrados: {summary['unique_countries']}\n\n")
            
            f.write("DISTRIBUCIÓN POR PAÍS:\n")
            f.write("-" * 25 + "\n")
            
            # Ordenar países por cantidad de IPs (descendente)
            sorted_countries = sorted(
                summary['countries'].items(), 
                key=lambda x: len(x[1]), 
                reverse=True
            )
            
            for country, ips in sorted_countries:
                f.write(f"\n{country} ({len(ips)} IPs):\n")
                for ip_info in ips:
                    if ip_info['status'] == 'success':
                        f.write(f"  • {ip_info['ip']}")
                        if ip_info['city']:
                            f.write(f" - {ip_info['city']}")
                        if ip_info['region_name']:
                            f.write(f", {ip_info['region_name']}")
                        if ip_info['isp']:
                            f.write(f" ({ip_info['isp']})")
                        f.write("\n")
                    else:
                        f.write(f"  • {ip_info['ip']} - ERROR: {ip_info['error']}\n")
        
        print(f"✓ Reporte resumen guardado en: {filename}")
    
    @staticmethod
    def generate_detailed_txt(results: List[Dict], filename: str = "ip_analysis_detailed.txt"):
        """Genera reporte detallado en formato TXT"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("REPORTE DETALLADO DE GEOLOCALIZACIÓN DE IPs\n")
            f.write("=" * 80 + "\n")
            f.write(f"Fecha y hora: {timestamp}\n")
            f.write(f"Total de registros: {len(results)}\n\n")
            
            for i, result in enumerate(results, 1):
                f.write(f"REGISTRO #{i:03d}\n")
                f.write("-" * 15 + "\n")
                f.write(f"IP: {result['ip']}\n")
                f.write(f"Estado: {'ÉXITO' if result['status'] == 'success' else 'ERROR'}\n")
                
                if result['status'] == 'success':
                    f.write(f"País: {result['country']}")
                    if result['country_code']:
                        f.write(f" ({result['country_code']})")
                    f.write("\n")
                    
                    if result['city']:
                        f.write(f"Ciudad: {result['city']}\n")
                    if result['region_name']:
                        f.write(f"Región: {result['region_name']} ({result['region']})\n")
                    if result['isp']:
                        f.write(f"ISP: {result['isp']}\n")
                    if result['as']:
                        f.write(f"AS: {result['as']}\n")
                else:
                    f.write(f"Error: {result['error']}\n")
                
                f.write("\n")
        
        print(f"✓ Reporte detallado guardado en: {filename}")
    
    @staticmethod
    def generate_csv(results: List[Dict], filename: str = "ip_analysis.csv"):
        """Genera reporte en formato CSV"""
        import csv
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['ip', 'status', 'country', 'country_code', 'city', 
                         'region_name', 'region', 'isp', 'as', 'error']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            writer.writeheader()
            for result in results:
                writer.writerow(result)
        
        print(f"✓ Reporte CSV guardado en: {filename}")

def load_ips_from_csv(filename: str) -> List[str]:
    """Carga lista de IPs desde un archivo CSV"""
    import csv
    ips = []
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            # Intentar detectar si tiene encabezados
            sample = f.read(1024)
            f.seek(0)
            
            # Si la primera línea contiene 'ip' probablemente sea un encabezado
            has_header = 'ip' in sample.lower().split('\n')[0]
            
            reader = csv.reader(f)
            
            if has_header:
                next(reader)  # Saltar encabezado
            
            for row in reader:
                if row and row[0].strip():  # Si la fila no está vacía
                    ip = row[0].strip()
                    # Validación básica de IP
                    if ip and not ip.startswith('#'):
                        ips.append(ip)
                        
        print(f"✓ Cargadas {len(ips)} IPs desde CSV: {filename}")
        return ips
        
    except FileNotFoundError:
        print(f"✗ Archivo CSV {filename} no encontrado")
        return []
    except Exception as e:
        print(f"✗ Error leyendo archivo CSV {filename}: {e}")
        return []

def create_output_directory():
    """Crea el directorio output si no existe"""
    output_dir = "output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"✓ Directorio '{output_dir}' creado")
    return output_dir

def create_input_directory():
    """Crea el directorio Entrada si no existe"""
    input_dir = "Entrada"
    if not os.path.exists(input_dir):
        os.makedirs(input_dir)
        print(f"✓ Directorio '{input_dir}' creado")
        print(f"💡 Coloque sus archivos TXT o CSV en la carpeta '{input_dir}/'")
    return input_dir

def create_report_directory():
    """Crea un subdirectorio con timestamp dentro de output para los reportes"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = "output"
    report_dir = os.path.join(output_dir, f"analisis_{timestamp}")
    
    # Crear directorio output si no existe
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"✓ Directorio '{output_dir}' creado")
    
    # Crear subdirectorio para este análisis
    os.makedirs(report_dir)
    print(f"✓ Directorio de reportes creado: {report_dir}")
    
    return report_dir

def load_ips_from_file(filename: str) -> List[str]:
    """Carga lista de IPs desde un archivo de texto"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            ips = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        print(f"✓ Cargadas {len(ips)} IPs desde TXT: {filename}")
        return ips
    except FileNotFoundError:
        print(f"✗ Archivo TXT {filename} no encontrado")
        return []
    except Exception as e:
        print(f"✗ Error leyendo archivo TXT {filename}: {e}")
        return []

def manual_ip_input() -> List[str]:
    """Permite entrada manual de IPs una por una"""
    print("\n📝 ENTRADA MANUAL DE IPs")
    print("=" * 40)
    print("💡 Ingrese las direcciones IP una por una")
    print("💡 Presione ENTER sin escribir nada para finalizar")
    print("💡 Las líneas vacías se ignoran")
    print("-" * 40)
    
    ips = []
    try:
        while True:
            ip = input(f"IP #{len(ips)+1}: ").strip()
            
            if not ip:  # Si presiona ENTER sin escribir
                if ips:  # Si ya hay al menos una IP
                    break
                else:
                    print("⚠️  Debe ingresar al menos una IP")
                    continue
            
            # Agregar la IP
            ips.append(ip)
            print(f"  ✓ Agregada: {ip}")
            
    except (EOFError, KeyboardInterrupt):
        print("\n⚠️  Entrada manual finalizada")
    
    if ips:
        print(f"\n✅ Total de {len(ips)} IP(s) ingresadas manualmente")
    return ips

def list_files_in_entrada(extension: str = None) -> List[str]:
    """Lista archivos en la carpeta Entrada"""
    input_dir = "Entrada"
    
    if not os.path.exists(input_dir):
        return []
    
    files = []
    for filename in os.listdir(input_dir):
        filepath = os.path.join(input_dir, filename)
        if os.path.isfile(filepath):
            if extension:
                if filename.lower().endswith(extension.lower()):
                    files.append(filename)
            else:
                files.append(filename)
    
    return sorted(files)

def select_file_from_entrada(file_type: str) -> Optional[str]:
    """Permite seleccionar un archivo de la carpeta Entrada"""
    input_dir = "Entrada"
    
    # Determinar extensión
    if file_type.lower() == 'txt':
        extension = '.txt'
        files = list_files_in_entrada('.txt')
    elif file_type.lower() == 'csv':
        extension = '.csv'
        files = list_files_in_entrada('.csv')
    else:
        files = list_files_in_entrada()
        extension = ''
    
    if not files:
        print(f"\n❌ No se encontraron archivos {file_type.upper()} en la carpeta '{input_dir}/'")
        print(f"💡 Coloque sus archivos {file_type.upper()} en la carpeta '{input_dir}/' y vuelva a intentar")
        return None
    
    print(f"\n📁 ARCHIVOS {file_type.upper()} ENCONTRADOS EN '{input_dir}/':")
    print("=" * 50)
    
    for i, filename in enumerate(files, 1):
        filepath = os.path.join(input_dir, filename)
        # Obtener tamaño del archivo
        size = os.path.getsize(filepath)
        if size < 1024:
            size_str = f"{size} bytes"
        elif size < 1024 * 1024:
            size_str = f"{size / 1024:.1f} KB"
        else:
            size_str = f"{size / (1024 * 1024):.1f} MB"
        
        print(f"  {i}. {filename} ({size_str})")
    
    print(f"  0. ❌ Cancelar")
    
    while True:
        try:
            choice = input(f"\n👆 Seleccione un archivo (0-{len(files)}): ").strip()
            idx = int(choice)
            
            if idx == 0:
                print("⚠️  Operación cancelada")
                return None
            elif 1 <= idx <= len(files):
                selected_file = files[idx - 1]
                filepath = os.path.join(input_dir, selected_file)
                print(f"✅ Archivo seleccionado: {selected_file}")
                return filepath
            else:
                print(f"❌ Opción inválida. Seleccione entre 0 y {len(files)}")
                
        except ValueError:
            print("❌ Debe ingresar un número")
        except (EOFError, KeyboardInterrupt):
            print("\n⚠️  Operación cancelada")
            return None

def get_user_choice() -> tuple:
    """Solicita al usuario el método de entrada de IPs"""
    print("\n📋 ¿CÓMO DESEA INGRESAR LAS DIRECCIONES IP?")
    print("=" * 50)
    print("1. ✏️  Entrada manual (una IP por línea)")
    print("2. 📄 Archivo TXT desde carpeta 'Entrada/'")
    print("3. 📊 Archivo CSV desde carpeta 'Entrada/'")
    print("4. ❌ Salir del programa")
    print("=" * 50)
    
    while True:
        try:
            choice = input("\n👆 Seleccione una opción (1-4): ").strip()
            
            if choice == '1':
                return 'manual', None
            elif choice == '2':
                return 'txt', None
            elif choice == '3':
                return 'csv', None
            elif choice == '4':
                print("👋 Saliendo del programa...")
                return 'exit', None
            else:
                print("❌ Opción inválida. Seleccione 1, 2, 3 o 4")
                
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Programa terminado")
            return 'exit', None

def get_file_path(file_type: str) -> str:
    """Solicita la ruta del archivo al usuario - DEPRECADO - Usar select_file_from_entrada"""
    print(f"\n⚠️  Esta función está deprecada. Use select_file_from_entrada()")
    return None

def load_ips_based_on_choice() -> List[str]:
    """Carga IPs basado en la elección del usuario"""
    choice, _ = get_user_choice()
    
    if choice == 'exit':
        return []
    
    ips = []
    
    if choice == 'manual':
        ips = manual_ip_input()
    
    elif choice == 'txt':
        # Asegurar que existe el directorio Entrada
        create_input_directory()
        
        # Seleccionar archivo de la carpeta Entrada
        filepath = select_file_from_entrada('txt')
        if filepath:
            ips = load_ips_from_file(filepath)
        else:
            print("\n💡 No se seleccionó ningún archivo")
    
    elif choice == 'csv':
        # Asegurar que existe el directorio Entrada
        create_input_directory()
        
        # Seleccionar archivo de la carpeta Entrada
        filepath = select_file_from_entrada('csv')
        if filepath:
            ips = load_ips_from_csv(filepath)
        else:
            print("\n💡 No se seleccionó ningún archivo")
    
    return ips

def main():
    """Función principal"""
    # Lista de IPs de ejemplo (puedes modificar esta lista o cargar desde archivo)
    default_ips = [
        "98.84.31.88",
        "8.8.8.8",
        "1.1.1.1",
        "208.67.222.222",
        "185.228.168.9",
        "94.140.14.14"
    ]
    
    print("ANALIZADOR DE GEOLOCALIZACIÓN DE IPs")
    print("=" * 40)
    
    # Opción para cargar IPs desde archivo
    ip_file = "ips.txt"
    if os.path.exists(ip_file):
        print(f"Se encontró el archivo '{ip_file}'. ¿Desea usarlo? (s/n): ", end="")
        try:
            choice = input().lower().strip()
            if choice == 's' or choice == 'si':
                ips = load_ips_from_file(ip_file)
                if not ips:
                    print("Usando IPs por defecto...")
                    ips = default_ips
            else:
                ips = default_ips
        except (EOFError, KeyboardInterrupt):
            ips = default_ips
    else:
        ips = default_ips
    
    # Crear analizador
    geolocator = IPGeolocator(delay=1.5)  # 1.5 segundos entre peticiones
    
    # Analizar IPs
    start_time = time.time()
    results = geolocator.analyze_ips(ips)
    end_time = time.time()
    
    # Generar resumen
    summary = geolocator.generate_summary(results)
    
    # Mostrar resultados en consola
    print("\n" + "=" * 60)
    print("RESUMEN DE RESULTADOS:")
    print("=" * 60)
    print(f"Tiempo total de análisis: {end_time - start_time:.2f} segundos")
    print(f"Total de IPs: {summary['total_ips']}")
    print(f"Exitosos: {summary['successful']}")
    print(f"Fallidos: {summary['failed']}")
    print(f"Tasa de éxito: {summary['success_rate']:.1f}%")
    print(f"Países únicos: {summary['unique_countries']}")
    
    # Generar archivos de reporte
    print("\n" + "=" * 60)
    print("GENERANDO REPORTES:")
    print("=" * 60)
    
    report_gen = ReportGenerator()
    
    # Generar reportes con timestamp en el nombre
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    report_gen.generate_txt_summary(summary, f"reporte_resumen_{timestamp}.txt")
    report_gen.generate_detailed_txt(results, f"reporte_detallado_{timestamp}.txt")
    report_gen.generate_csv(results, f"reporte_datos_{timestamp}.csv")
    
    print(f"\n✅ Análisis completado. Se generaron 3 archivos de reporte.")
    print(f"📁 Total de archivos creados en el directorio actual.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Análisis interrumpido por el usuario.")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")