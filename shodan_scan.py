#!/usr/bin/env python3
"""
Shodan Guatemala Scanner
------------------------
Script de consola que usa la API de Shodan para ejecutar búsquedas dirigidas a Guatemala,
aplicando un filtro elegido por el usuario (p. ej., city:"Jalapa") y generando un resumen.

Requisitos:
- Python 3.8+
- shodan (pip install shodan)
- Variable de entorno SHODAN_API_KEY con una API key válida

Uso básico:
    python3 shodan_scan.py --filter 'city:"Jalapa"' --carnet 202012345 --nombre 'Nombre Apellido' --curso 'Seguridad' --seccion 'A'

Notas:
- Está PROHIBIDO usar filtros de organización (org:). El script detecta y evita su uso.
- Siempre añade country:GT a la consulta.
- Muestra todos los resultados mediante search_cursor (paginación automática).
"""

import os
import sys
import argparse
from collections import defaultdict
from shodan import Shodan, APIError

def build_query(user_filters: list[str], extra_query: str | None) -> str:
    base = ['country:GT']  # Enfoque exclusivo a Guatemala
    for f in user_filters or []:
        if 'org:' in f.lower():
            raise ValueError("El uso de filtros por organización (org:) está prohibido por las instrucciones.")
        base.append(f.strip())
    if extra_query:
        if 'org:' in extra_query.lower():
            raise ValueError("El uso de filtros por organización (org:) está prohibido por las instrucciones.")
        base.append(extra_query.strip())
    return ' '.join(base)

def print_banner(args, query):
    print("="*80)
    print(" SHODAN GUATEMALA SCANNER ".center(80, "="))
    print("="*80)
    print(f"Carnet : {args.carnet}")
    print(f"Nombre : {args.nombre}")
    print(f"Curso  : {args.curso}")
    print(f"Sección: {args.seccion}")
    print("-"*80)
    print(f"Consulta Shodan: {query}")
    print("-"*80)

def print_match(idx, m):
    ip = m.get('ip_str') or m.get('ip')
    port = m.get('port')
    transport = m.get('transport')
    hostnames = m.get('hostnames') or []
    product = m.get('product') or m.get('http', {}).get('server')
    asn = m.get('asn')
    cpe = m.get('cpe') or []
    location = m.get('location') or {}
    city = location.get('city')
    org = m.get('org')  # solo para mostrar; NO se usa como filtro
    banner = m.get('data')
    line1 = f"[{idx}] {ip}:{port} ({transport})  city={city or '-'} hostnames={','.join(hostnames) or '-'}"
    line2 = f"      product={product or '-'}  asn={asn or '-'}  org={org or '-'}  cpe={','.join(cpe) or '-'}"
    print(line1)
    print(line2)
    if banner:
        # Limitar banner para no saturar la consola
        snippet = banner.strip().splitlines()
        snippet = "\n".join(snippet[:3])  # primeras líneas
        if len(snippet) > 0:
            print("      banner:")
            for ln in snippet.splitlines():
                print(f"        {ln}")
    print("-"*80)

def main():
    parser = argparse.ArgumentParser(
        description="Busca en Shodan apuntando a Guatemala y genera un resumen por puertos."
    )
    parser.add_argument("--filter", dest="filters", action="append", default=[],
                        help="Filtro(s) Shodan a aplicar (ej.: city:\"Jalapa\"). Se puede repetir.")
    parser.add_argument("--query", dest="extra_query", default=None,
                        help="Consulta adicional (ej.: product:\"Apache\"). No usar org:.")
    parser.add_argument("--max-results", type=int, default=0,
                        help="Máximo de resultados a procesar (0 = todos).")
    parser.add_argument("--save-json", default=None,
                        help="Ruta para guardar los resultados crudos en JSON (opcional).")
    parser.add_argument("--carnet", required=True, help="Número de carnet del estudiante.")
    parser.add_argument("--nombre", required=True, help="Nombre completo del estudiante.")
    parser.add_argument("--curso", required=True, help="Curso.")
    parser.add_argument("--seccion", required=True, help="Sección.")

    args = parser.parse_args()

    api_key = os.getenv("SHODAN_API_KEY")
    if not api_key:
        print("ERROR: Debe definir la variable de entorno SHODAN_API_KEY con su API key de Shodan.", file=sys.stderr)
        sys.exit(2)

    try:
        query = build_query(args.filters, args.extra_query)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(2)

    print_banner(args, query)

    api = Shodan(api_key)

    unique_ips = set()
    ports_to_ips = defaultdict(set)
    raw_results = []

    count = 0
    try:
        # search_cursor itera todas las páginas automáticamente
        for m in api.search_cursor(query):
            count += 1
            ip = m.get('ip_str') or m.get('ip')
            port = m.get('port')
            if ip:
                unique_ips.add(ip)
            if ip is not None and port is not None:
                ports_to_ips[port].add(ip)

            print_match(count, m)
            raw_results.append(m)

            if args.max_results and count >= args.max_results:
                break
    except APIError as e:
        print(f"ERROR de API Shodan: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrumpido por el usuario.", file=sys.stderr)

    # Resumen
    print("\n" + "="*80)
    print(" RESUMEN ".center(80, "="))
    print("="*80)
    print(f"Total de direcciones IP identificadas: {len(unique_ips)}")
    print("Total de IPs por puerto abierto:")
    if ports_to_ips:
        # Ordenar por cantidad descendente
        for port, ips in sorted(ports_to_ips.items(), key=lambda kv: len(kv[1]), reverse=True):
            print(f"  - Puerto {port}: {len(ips)} IP(s)")
    else:
        print("  (sin datos)")

    print("-"*80)
    print(f"Carnet: {args.carnet} | Nombre: {args.nombre} | Curso: {args.curso} | Sección: {args.seccion}")
    print("="*80)

    # Guardar JSON si se solicitó
    if args.save_json:
        try:
            with open(args.save_json, 'w', encoding='utf-8') as f:
                import json
                json.dump(raw_results, f, ensure_ascii=False, indent=2)
            print(f"Resultados guardados en: {args.save_json}")
        except Exception as ex:
            print(f"No se pudo guardar el JSON: {ex}", file=sys.stderr)

if __name__ == "__main__":
    main()
