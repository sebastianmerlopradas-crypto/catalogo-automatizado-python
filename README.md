# Narea · Catálogo de baño desde Excel

Una tarifa, una carpeta de imágenes y un PDF con índice navegable. Cada fila de Excel genera una ficha con medidas, acabado, precio de tarifa, descuento y neto sin IVA.

[Ver el catálogo de seis páginas](catalogo.pdf) · [Tarifa editable](tarifa.xlsx) · [Código Python](catalogo.py)

<img src="imagenes/NA-100.jpg" width="360" alt="Duna, mueble suspendido en roble natural"> <img src="imagenes/NA-080.jpg" width="360" alt="Junco, mueble verde salvia">

## Ejecutar en Windows

Descarga el ZIP del repositorio y extrae todos los archivos. Abre esa carpeta en VS Code. En la terminal PowerShell con Conda instalado, ejecuta cada línea por separado.

~~~powershell
conda create -n catalogo python=3.12
conda activate catalogo
python -m pip install -r requirements.txt
python catalogo.py
python -m unittest
~~~

En las siguientes sesiones activa el entorno catalogo antes de ejecutar el programa.

## Actualizar precios

1. Abre la hoja Productos de tarifa.xlsx y cambia G4 de 620 a 700. Mantén el 15 % en H4.
2. Guarda el libro y cierra el PDF anterior.
3. Ejecuta de nuevo python catalogo.py. Se sustituye el PDF completo. En la página 3 el neto de Duna pasa de 527,00 € a 595,00 €. El resto de los modelos mantiene sus precios.

Para añadir un modelo, agrega una fila con los mismos campos debajo de la tabla y guarda una imagen cuadrada en imagenes con el nombre de la referencia y extensión .jpg. Usa referencias únicas de hasta 14 letras mayúsculas, dígitos o guiones. Mantén la cabecera en la fila 3 y las medidas en centímetros.

Pandas y openpyxl leen la hoja. Pillow comprueba las imágenes. ReportLab compone las páginas. El cálculo usa aritmética decimal y redondea el neto a céntimos. La validación rechaza referencias duplicadas, campos incompletos, dimensiones no positivas y descuentos fuera de 0–100 %.

Proyecto demostrativo de [Sebastián Merlo Pradas](https://sebastianweb.es). Marca, productos y precios ficticios. Imágenes generadas con IA. Mantén las tarifas privadas fuera del repositorio público.
