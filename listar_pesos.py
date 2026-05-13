import os
import sys
from pathlib import Path

def get_dir_size(path):
    """Calcula el tamaño total de un directorio en bytes."""
    total_size = 0
    try:
        with os.scandir(path) as it:
            for entry in it:
                if entry.is_file(follow_symlinks=False):
                    total_size += entry.stat().st_size
                elif entry.is_dir(follow_symlinks=False):
                    total_size += get_dir_size(entry.path)
    except (PermissionError, FileNotFoundError):
        # Ignorar carpetas sin permisos o que desaparecieron durante el proceso
        pass
    return total_size

def list_folder_sizes(root_path):
    """Lista las carpetas inmediatas y sus pesos en GB."""
    root = Path(root_path)
    
    if not root.exists() or not root.is_dir():
        print(f"Error: La ruta '{root_path}' no es un directorio válido.")
        return

    print(f"\nAnalizando subcarpetas en: {root.absolute()}\n")
    print(f"{'Nombre de Carpeta':<50} | {'Peso (GB)':<12}")
    print("-" * 65)

    results = []
    
    try:
        # Obtener solo las carpetas directas dentro de la ruta raíz
        subdirs = [d for d in root.iterdir() if d.is_dir()]
        
        if not subdirs:
            print("No se encontraron subcarpetas.")
            return

        for subdir in subdirs:
            print(f" > Analizando: {subdir.name[:30]:<30}...", end="\r")
            size_bytes = get_dir_size(subdir)
            size_gb = size_bytes / (1024**3)
            results.append((subdir.name, size_gb))
        
        # Limpiar la línea de progreso
        print(" " * 70, end="\r")

        # Ordenar por tamaño de mayor a menor
        results.sort(key=lambda x: x[1], reverse=True)

        for name, size_gb in results:
            # Truncar nombre si es muy largo
            display_name = (name[:47] + '..') if len(name) > 50 else name
            print(f"{display_name:<50} | {size_gb:>9.4f} GB")

    except Exception as e:
        print(f"Ocurrió un error inesperado: {e}")

if __name__ == "__main__":
    # Permite pasar la ruta como argumento o pedirla por consola
    if len(sys.argv) > 1:
        target_path = sys.argv[1]
    else:
        target_path = input("Introduce la ruta de la carpeta a analizar: ").strip()
        # Limpiar comillas si el usuario arrastró la carpeta a la terminal
        target_path = target_path.replace('"', '').replace("'", "")
    
    list_folder_sizes(target_path)
