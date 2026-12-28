"""Ejecuta las celdas con IPython en un solo proceso y guarda salidas de Jupyter."""

import os
from pathlib import Path

import matplotlib
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.core.pylabtools import select_figure_formats
from IPython.utils.capture import capture_output


def ejecutar(ruta):
    directorio_anterior = Path.cwd()
    try:
        os.chdir(ruta.parent)
        cuaderno = nbformat.read(ruta, as_version=4)
        matplotlib.use("module://matplotlib_inline.backend_inline")
        shell = InteractiveShell.instance()
        select_figure_formats(shell, {"png"})
        numero = 0
        for celda in cuaderno.cells:
            if celda.cell_type != "code":
                continue
            numero += 1
            print(f"Ejecutando celda de código {numero}…", flush=True)
            with capture_output() as captura:
                estado = shell.run_cell(celda.source, store_history=False)
            if estado.error_before_exec or estado.error_in_exec:
                raise RuntimeError(f"Falló la celda {numero}") from (
                    estado.error_before_exec or estado.error_in_exec
                )
            celda.execution_count = numero
            celda.outputs = []
            for nombre, datos in [
                ("stdout", captura.stdout),
                ("stderr", captura.stderr),
            ]:
                if datos:
                    celda.outputs.append(
                        nbformat.v4.new_output("stream", name=nombre, text=datos)
                    )
            for salida in captura.outputs:
                celda.outputs.append(
                    nbformat.v4.new_output(
                        "display_data", data=salida.data, metadata=salida.metadata or {}
                    )
                )
        nbformat.validate(cuaderno)
        copia = ruta.with_suffix(".nuevo.ipynb")
        nbformat.write(cuaderno, copia)
        copia.replace(ruta)
        print(f"Cuaderno completo: {ruta.name}")
    finally:
        os.chdir(directorio_anterior)


if __name__ == "__main__":
    ejecutar(Path(__file__).resolve().with_name("ACA1_Olist_Grupo20.ipynb"))
