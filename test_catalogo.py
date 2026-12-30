import shutil
import tempfile
import unittest
from pathlib import Path
from openpyxl import load_workbook
from catalogo import BASE, generar, leer, precio, euros


class CatalogoTest(unittest.TestCase):
    def test_descuento(self):
        self.assertEqual(euros(precio(620, 0.15)), "527,00 €")

    def test_tarifa(self):
        with tempfile.TemporaryDirectory() as carpeta:
            destino = Path(carpeta)
            shutil.copytree(BASE / "imagenes", destino / "imagenes")
            libro = load_workbook(BASE / "tarifa.xlsx")
            hoja = libro["Productos"]
            hoja["G4"], hoja["H4"] = 700, 0.15
            libro.save(destino / "tarifa.xlsx")
            generar(destino)
            producto = leer(destino)[0]
            self.assertEqual(precio(producto.Tarifa, producto.Descuento), 595)
            hoja["H4"] = 1.1
            libro.save(destino / "tarifa.xlsx")
            with self.assertRaises(ValueError):
                generar(destino)
