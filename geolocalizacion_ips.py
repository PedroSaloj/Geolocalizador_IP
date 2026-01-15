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
        self.delay = delay
        self.api_url = "http://ip-api.com/json/{ip}?fields=country,countryCode,region,regionName,city,isp,as,query,status,message"
        self.user_agent = "Python-GeoIP-Analyzer/2.0"
        self.timeout = 10
        
    def get_ip_info(self, ip: str) -> Dict:
        try:
            url = self.api_url.format(ip=ip)
            request = urllib.request.Request(url)
            request.add_header('User-Agent', self.user_agent)
            
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = response.read().decode('utf-8')
                resp = json.loads(data)
                
            if resp.get('status') == 'fail':
                return {
                    'ip': ip, 'status': 'error',
                    'error': resp.get('message', 'Error desconocido'),
                    'country': 'Error API', 'country_code': '', 'region': '',
                    'region_name': '', 'city': '', 'isp': '', 'as': ''
                }
            
            return {
                'ip': ip, 'status': 'success',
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
            return {'ip': ip, 'status': 'error', 'error': f'HTTP Error {e.code}', 'country': 'Error HTTP', 'country_code': '', 'region': '', 'region_name': '', 'city': '', 'isp': '', 'as': ''}
        except urllib.error.URLError as e:
            return {'ip': ip, 'status': 'error', 'error': f'Conexión: {e.reason}', 'country': 'Error de conexión', 'country_code': '', 'region': '', 'region_name': '', 'city': '', 'isp': '', 'as': ''}
        except json.JSONDecodeError:
            return {'ip': ip, 'status': 'error', 'error': 'Respuesta JSON inválida', 'country': 'Respuesta inválida', 'country_code': '', 'region': '', 'region_name': '', 'city': '', 'isp': '', 'as': ''}
        except Exception as e:
            return {'ip': ip, 'status': 'error', 'error': str(e), 'country': 'Error', 'country_code': '', 'region': '', 'region_name': '', 'city': '', 'isp': '', 'as': ''}
    
    def analyze_ips(self, ips: List[str]) -> List[Dict]:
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
            
            if i < total_ips:
                time.sleep(self.delay)
        
        return results
    
    def group_by_country(self, results: List[Dict]) -> Dict[str, List[Dict]]:
        countries = defaultdict(list)
        for result in results:
            countries[result['country']].append(result)
        return dict(countries)
    
    def generate_summary(self, results: List[Dict]) -> Dict:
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
    def generate_txt_summary(summary: Dict, filename: str):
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
            
            sorted_countries = sorted(summary['countries'].items(), key=lambda x: len(x[1]), reverse=True)
            for country, ips in sorted_countries:
                f.write(f"\n{country} ({len(ips)} IPs):\n")
                for ip_info in ips:
                    if ip_info['status'] == 'success':
                        f.write(f"  • {ip_info['ip']}")
                        if ip_info['city']: f.write(f" - {ip_info['city']}")
                        if ip_info['region_name']: f.write(f", {ip_info['region_name']}")
                        if ip_info['isp']: f.write(f" ({ip_info['isp']})")
                        f.write("\n")
                    else:
                        f.write(f"  • {ip_info['ip']} - ERROR: {ip_info['error']}\n")
        print(f"✓ Reporte resumen guardado en: {filename}")
    
    @staticmethod
    def generate_detailed_txt(results: List[Dict], filename: str):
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
                    if result['country_code']: f.write(f" ({result['country_code']})")
                    f.write("\n")
                    if result['city']: f.write(f"Ciudad: {result['city']}\n")
                    if result['region_name']: f.write(f"Región: {result['region_name']} ({result['region']})\n")
                    if result['isp']: f.write(f"ISP: {result['isp']}\n")
                    if result['as']: f.write(f"AS: {result['as']}\n")
                else:
                    f.write(f"Error: {result['error']}\n")
                f.write("\n")
        print(f"✓ Reporte detallado guardado en: {filename}")
    
    @staticmethod
    def generate_csv(results: List[Dict], filename: str):
        import csv
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['ip', 'status', 'country', 'country_code', 'city', 'region_name', 'region', 'isp', 'as', 'error']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for result in results:
                writer.writerow(result)
        print(f"✓ Reporte CSV guardado en: {filename}")

# --- Funciones Auxiliares de Sistema de Archivos ---

def create_output_directory():
    output_dir = "output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    return output_dir

def create_input_directory():
    input_dir = "Entrada"
    if not os.path.exists(input_dir):
        os.makedirs(input_dir)
        print(f"✓ Directorio '{input_dir}' creado automáticamente.")
        print(f"💡 RECOMENDACIÓN: Coloque sus archivos TXT o CSV en la carpeta '{input_dir}/'")
    return input_dir

def create_report_directory():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = create_output_directory() # Asegura que output existe
    report_dir = os.path.join(output_dir, f"analisis_{timestamp}")
    
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
    return report_dir

# --- Funciones de Carga de Datos ---

def load_ips_from_csv(filename: str) -> List[str]:
    import csv
    ips = []
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            sample = f.read(1024)
            f.seek(0)
            has_header = 'ip' in sample.lower().split('\n')[0]
            reader = csv.reader(f)
            if has_header: next(reader)
            for row in reader:
                if row and row[0].strip():
                    ip = row[0].strip()
                    if ip and not ip.startswith('#'): ips.append(ip)
        print(f"✓ Cargadas {len(ips)} IPs desde CSV: {filename}")
        return ips
    except Exception as e:
        print(f"✗ Error leyendo CSV: {e}")
        return []

def load_ips_from_file(filename: str) -> List[str]:
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            ips = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        print(f"✓ Cargadas {len(ips)} IPs desde TXT: {filename}")
        return ips
    except Exception as e:
        print(f"✗ Error leyendo TXT: {e}")
        return []

def manual_ip_input() -> List[str]:
    print("\n📝 ENTRADA MANUAL DE IPs (Enter vacío para terminar)")
    ips = []
    try:
        while True:
            ip = input(f"IP #{len(ips)+1}: ").strip()
            if not ip:
                if ips: break
                else: 
                    print("⚠️ Debe ingresar al menos una IP")
                    continue
            ips.append(ip)
    except (EOFError, KeyboardInterrupt):
        pass
    return ips

# --- Funciones de Menú y Selección ---

def list_files_in_entrada(extension: str = None) -> List[str]:
    input_dir = "Entrada"
    if not os.path.exists(input_dir): return []
    files = []
    for filename in os.listdir(input_dir):
        if os.path.isfile(os.path.join(input_dir, filename)):
            if extension:
                if filename.lower().endswith(extension.lower()): files.append(filename)
            else:
                files.append(filename)
    return sorted(files)

def select_file_from_entrada(file_type: str) -> Optional[str]:
    input_dir = "Entrada"
    ext_map = {'txt': '.txt', 'csv': '.csv'}
    files = list_files_in_entrada(ext_map.get(file_type, ''))
    
    if not files:
        print(f"\n❌ No se encontraron archivos {file_type.upper()} en '{input_dir}/'")
        return None
    
    print(f"\n📁 ARCHIVOS {file_type.upper()} DISPONIBLES:")
    for i, filename in enumerate(files, 1):
        print(f"  {i}. {filename}")
    print(f"  0. ❌ Cancelar")
    
    while True:
        try:
            choice = int(input(f"\n👆 Seleccione un archivo (0-{len(files)}): ").strip())
            if choice == 0: return None
            if 1 <= choice <= len(files):
                return os.path.join(input_dir, files[choice - 1])
            print("❌ Opción inválida.")
        except ValueError:
            print("❌ Debe ingresar un número.")

def get_user_choice() -> str:
    print("\n📋 MENÚ PRINCIPAL")
    print("=" * 50)
    print("1. ✏️  Entrada manual de IPs")
    print("2. 📄 Cargar archivo TXT (desde carpeta 'Entrada')")
    print("3. 📊 Cargar archivo CSV (desde carpeta 'Entrada')")
    print("4. ❌ Salir")
    print("=" * 50)
    
    while True:
        choice = input("\nSeleccione una opción: ").strip()
        if choice in ['1', '2', '3', '4']: return choice
        print("❌ Opción inválida.")

def load_ips_based_on_choice() -> List[str]:
    # Asegurar que los directorios existen antes de mostrar el menú
    create_input_directory()
    
    while True:
        choice = get_user_choice()
        
        if choice == '4': # Salir
            return []
        
        if choice == '1': # Manual
            ips = manual_ip_input()
            if ips: return ips
            
        elif choice == '2': # TXT
            filepath = select_file_from_entrada('txt')
            if filepath:
                ips = load_ips_from_file(filepath)
                if ips: return ips
        
        elif choice == '3': # CSV
            filepath = select_file_from_entrada('csv')
            if filepath:
                ips = load_ips_from_csv(filepath)
                if ips: return ips
        
        print("\n⚠️ No se cargaron IPs o se canceló la operación. Volviendo al menú...")

# --- FUNCIÓN PRINCIPAL MODIFICADA ---

def main():
    print("\n" + "█" * 60)
    print("   ANALIZADOR DE GEOLOCALIZACIÓN DE IPs")
    print("█" * 60)

    # 1. Obtener IPs a través del menú interactivo (Nucleo del cambio)
    ips = load_ips_based_on_choice()

    # 2. Si no hay IPs (Usuario eligió Salir), terminar programa
    if not ips:
        print("\n👋 Programa finalizado. ¡Hasta luego!")
        return

    # 3. Iniciar Análisis
    geolocator = IPGeolocator(delay=1.5)
    
    print("\n🚀 INICIANDO ANÁLISIS...")
    start_time = time.time()
    results = geolocator.analyze_ips(ips)
    end_time = time.time()
    
    # 4. Generar Resumen
    summary = geolocator.generate_summary(results)
    
    print("\n" + "=" * 60)
    print("RESUMEN DE RESULTADOS:")
    print("=" * 60)
    print(f"Tiempo total: {end_time - start_time:.2f} segundos")
    print(f"Total IPs: {summary['total_ips']} | Éxito: {summary['successful']} | Fallos: {summary['failed']}")
    print(f"Países encontrados: {summary['unique_countries']}")
    
    # 5. Generar Reportes en Carpeta Organizada
    print("\n📝 GENERANDO REPORTES...")
    
    # Crear carpeta específica para esta ejecución dentro de 'output'
    report_dir = create_report_directory()
    report_gen = ReportGenerator()
    
    # Rutas de los archivos (usando join para compatibilidad de SO)
    txt_summary_path = os.path.join(report_dir, "resumen.txt")
    txt_detailed_path = os.path.join(report_dir, "detallado.txt")
    csv_path = os.path.join(report_dir, "datos.csv")
    
    report_gen.generate_txt_summary(summary, txt_summary_path)
    report_gen.generate_detailed_txt(results, txt_detailed_path)
    report_gen.generate_csv(results, csv_path)
    
    print(f"\n✅ PROCESO COMPLETADO EXITOSAMENTE")
    print(f"📁 Los reportes se han guardado en la carpeta:")
    print(f"   📂 {report_dir}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Análisis interrumpido por el usuario.")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")