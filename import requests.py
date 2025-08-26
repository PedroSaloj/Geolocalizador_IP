import requests
from collections import defaultdict

# Lista de IPs (recorta tu lista o carga desde archivo)
ips = [
    "1.10.247.120", "1.12.246.6", "1.22.230.154", "1.227.83.100",
    "100.29.192.103", "103.10.121.239", "181.113.114.60", "190.104.195.171"
]

# Diccionario para agrupar
paises = defaultdict(list)

for ip in ips:
    try:
        url = f"http://ip-api.com/json/{ip}?fields=country"
        resp = requests.get(url, timeout=5).json()
        pais = resp.get("country", "Desconocido")
        paises[pais].append(ip)
    except Exception as e:
        paises["Error"].append(ip)

# Mostrar agrupado
for pais, lista_ips in paises.items():
    print(f"\n{pais} ({len(lista_ips)}):")
    for ip in lista_ips:
        print(f"  - {ip}")
