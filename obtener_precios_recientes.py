"""Script para obtener los precios más recientes de los precios-historicos.csv"""

from datetime import datetime
import os
import pandas as pd
from tqdm import tqdm


def get_file_size(file_path):
    """Obtiene el tamaño del archivo en un formato legible."""
    size_bytes = os.path.getsize(file_path)
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def procesar_precios_recientes():
    # Cargar el archivo CSV
    print("Cargando datos desde precios-historicos.csv...")

    # Leer el archivo especificando el formato de fecha como string
    df = pd.read_csv("precios-historicos.csv", dtype={"fecha_vigencia": str})

    # Mostrar información inicial
    print("Total de registros cargados:", len(df))

    # Convertir la columna de fecha a datetime, manejando errores
    print("Procesando fechas...")
    df["fecha_vigencia"] = pd.to_datetime(
        df["fecha_vigencia"],
        dayfirst=True,
        errors="coerce",  # Convierte fechas inválidas a NaT
    )

    # Obtener la fecha actual
    fecha_actual = pd.Timestamp.now()

    # Identificar fechas inválidas (NaT) o futuras
    fechas_invalidas = df["fecha_vigencia"].isna()
    fechas_futuras = df["fecha_vigencia"] > fecha_actual

    # Contar registros con problemas
    total_invalidos = fechas_invalidas.sum()
    total_futuros = fechas_futuras.sum()

    # Mostrar advertencias si hay fechas inválidas o futuras
    if total_invalidos > 0 or total_futuros > 0:
        if total_invalidos > 0:
            print(
                f"Advertencia: Se encontraron {total_invalidos} registros con fechas inválidas."
            )
            print("Ejemplo de registros con fechas inválidas:")
            print(df[fechas_invalidas].head())

        if total_futuros > 0:
            print(
                "\nAdvertencia: Se encontraron",
                total_futuros,
                f"registros con fechas futuras (posteriores a {fecha_actual.strftime('%Y-%m-%d %H:%M:%S')}).",
            )
            print("Ejemplo de registros con fechas futuras:")
            print(df[fechas_futuras].head())

        # Filtrar solo registros con fechas válidas y no futuras
        df = df[~fechas_invalidas & ~fechas_futuras].copy()
        print("\nTotal de registros válidos después de filtrar:", len(df))
    else:
        print("Todas las fechas son válidas y no hay fechas futuras.")

    # Ordenar por idempresa, idproducto y fecha_vigencia (más reciente primero)
    print("\nProcesando precios más recientes...")

    # Usar tqdm para mostrar el progreso durante el ordenamiento
    with tqdm(total=100, desc="Ordenando datos", unit="%") as pbar:
        df_ordenado = df.sort_values(
            ["idempresa", "idproducto", "fecha_vigencia"], ascending=[True, True, False]
        )
        pbar.update(30)  # 30% completado

        # Mantener solo el registro más reciente para cada combinación de idempresa e idproducto
        precios_recientes = df_ordenado.drop_duplicates(
            subset=["idempresa", "idproducto"]
        )
        pbar.update(30)  # 60% completado

        # Ordenar el resultado final para mejor legibilidad
        precios_recientes = precios_recientes.sort_values(["empresa", "producto"])
        pbar.update(40)  # 100% completado

    # Asegurarse de que las columnas de fecha estén en formato string para evitar problemas al guardar
    for col in precios_recientes.select_dtypes(include=["datetime64"]).columns:
        precios_recientes[col] = precios_recientes[col].dt.strftime("%Y-%m-%d %H:%M:%S")

    # Guardar los resultados en un nuevo archivo CSV
    print("\nGuardando resultados...")
    nombre_archivo_salida = "precios-vigentes.csv"

    # Mostrar barra de progreso mientras se guarda el archivo
    with tqdm(total=1, desc="Guardando archivo", unit="archivo") as pbar:
        precios_recientes.to_csv(nombre_archivo_salida, index=False, encoding="utf-8")
        pbar.update(1)

    # Obtener estadísticas finales
    total_estaciones = precios_recientes["empresa"].nunique()
    total_productos = precios_recientes["producto"].nunique()
    tamano_archivo = get_file_size(nombre_archivo_salida)

    # Mostrar resumen
    print("\n" + "=" * 60)
    print("RESUMEN DEL PROCESO".center(60))
    print("=" * 60)
    print(f"• Total de registros procesados: {len(df):,}")
    print(f"• Total de registros únicos (más recientes): {len(precios_recientes):,}")
    print(f"• Total de estaciones únicas: {total_estaciones:,}")
    print(f"• Total de productos únicos: {total_productos}")
    print(f"• Tamaño del archivo generado: {tamano_archivo}")
    print(f"\n✓ Resultados guardados en: {nombre_archivo_salida}")
    print("=" * 60)

    # Mostrar una muestra de los datos


if __name__ == "__main__":
    procesar_precios_recientes()
