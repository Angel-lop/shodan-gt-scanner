# Shodan Guatemala Scanner

Script de consola en Python que usa la **API de Shodan** para ejecutar búsquedas dirigidas a **Guatemala** aplicando un filtro elegido por el usuario (p. ej., `city:"Jalapa"`) y generar un **resumen** con:
- Total de direcciones IP identificadas.
- Total de IPs por puerto abierto.
- En la salida incluye: **número de carnet, nombre completo, curso y sección**.

> **Restricción:** Está **prohibido** usar filtros por organización (`org:`) en la consulta.

---

## Requisitos
- Python 3.8+
- Cuenta de Shodan y API Key
- Paquete `shodan`

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Configure su API key en una variable de entorno:
```bash
export SHODAN_API_KEY="SU_API_KEY_AQUI"      # Linux/Mac
setx SHODAN_API_KEY "SU_API_KEY_AQUI"        # Windows (PowerShell: $env:SHODAN_API_KEY="...")
```

---

## Uso

### Consulta por ciudad (ejemplo requerido por la tarea)
```bash
python shodan_scan.py \
  --filter 'city:"Jalapa"' \
  --carnet 202012345 \
  --nombre "Nombre Apellido" \
  --curso "Seguridad de Redes" \
  --seccion "A"
```

### Otros ejemplos (siempre dirigido a Guatemala)
> Puede combinar varios `--filter`. **No use** `org:`.
```bash
# Dispositivos con puerto 80 filtrando por producto Apache, en Guatemala
python shodan_scan.py \
  --filter 'port:80' \
  --query 'product:"Apache"' \
  --carnet 202012345 --nombre "Nombre Apellido" --curso "Seguridad" --seccion "A"

# Múltiples filtros (ciudad + puerto)
python shodan_scan.py \
  --filter 'city:"Guatemala"' \
  --filter 'port:443' \
  --carnet 202012345 --nombre "Nombre Apellido" --curso "Seguridad" --seccion "A"
```

### Guardar resultados en JSON (opcional)
```bash
python shodan_scan.py \
  --filter 'city:"Jalapa"' \
  --save-json resultados_jalapa.json \
  --carnet 202012345 --nombre "Nombre Apellido" --curso "Seguridad" --seccion "A"
```

### Límite de resultados (solo para pruebas)
```bash
python shodan_scan.py --filter 'city:"Jalapa"' --max-results 50 ... 
```
> Por defecto recorre **todas** las páginas usando `search_cursor`.

---

## ¿Qué hace el script?
1. Construye la consulta uniendo `country:GT` + sus filtros + su consulta extra.
2. **Valida** que usted no esté usando `org:`.
3. Itera **todas** las páginas de Shodan (paginación automática) y **muestra cada resultado en consola**.
4. Calcula:
   - Total de **IP únicas** encontradas.
   - **IPs por puerto abierto** (`port -> #IPs`).
5. Muestra al final el **resumen** y su información (carnet, nombre, curso, sección).
6. Opcionalmente guarda todos los resultados crudos en JSON.

---

## Estructura del repositorio
```
shodan-gt-scanner/
├── shodan_scan.py
├── README.md
├── requirements.txt
└── .gitignore
```

---

## Recomendaciones para la entrega
- Suba este proyecto a un repositorio en **GitHub** y comparta la URL.
- En el **README.md** incluya capturas de pantalla de:
  - Ejecución del script mostrando resultados en consola.
  - Resumen final.
  - (Opcional) Archivo JSON generado.
- Incluya su **carnet, nombre, curso y sección** en los comandos de ejemplo y en las capturas.

---

## Notas
- Si su cuenta es gratuita, Shodan puede **limitar** la cantidad de resultados. El script funciona igual.
- No se usa `org:` por requerimiento de la actividad (pero sí se puede **mostrar** el campo `org` en la salida si Shodan lo devuelve).
- Respete buenas prácticas: **no** suba su API key al repositorio.
