"""Lista de tareas para la terminal.

Permite agregar, listar y eliminar tareas, y guardarlas o cargarlas desde
un archivo CSV. Solo usa la librería estándar de Python.

Uso:
    python3 app.py
"""

import csv

TODOS_FILE = "todos.csv"
CSV_HEADER = ["title"]

# Lista de tareas en memoria. Las funciones la modifican en el sitio,
# así cualquier módulo que la importe ve siempre los datos actuales.
todos = []


def add_one_task(title):
    """Agrega una tarea al final de la lista y la devuelve."""
    task = str(title).strip()
    if not task:
        raise ValueError("El título de la tarea no puede estar vacío.")
    todos.append(task)
    return task


def print_list():
    """Muestra las tareas numeradas desde 1, en el orden en que se agregaron."""
    if not todos:
        print("No hay tareas pendientes.")
        return
    for position, task in enumerate(todos, start=1):
        print(f"{position}. {task}")


def delete_task(number_to_delete):
    """Elimina la tarea que ocupa la posición indicada (empezando en 1) y la devuelve."""
    try:
        position = int(number_to_delete)
    except (TypeError, ValueError):
        raise ValueError("La posición debe ser un número entero.") from None

    if not 1 <= position <= len(todos):
        raise IndexError(f"No existe la tarea número {position}.")
    return todos.pop(position - 1)


def save_todos(filename=TODOS_FILE):
    """Guarda las tareas en un CSV (una por fila, con cabecera) y devuelve cuántas se guardaron."""
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(CSV_HEADER)
        writer.writerows([task] for task in todos)
    return len(todos)


def load_todos(filename=TODOS_FILE):
    """Sustituye la lista en memoria por las tareas del CSV y devuelve cuántas se cargaron."""
    with open(filename, newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))

    if rows and rows[0] == CSV_HEADER:
        rows = rows[1:]

    todos[:] = [row[0].strip() for row in rows if row and row[0].strip()]
    return len(todos)


MENU = f"""
Elige una opción:
  1. Agregar una tarea
  2. Eliminar una tarea
  3. Ver la lista de tareas
  4. Guardar las tareas en {TODOS_FILE}
  5. Cargar las tareas desde {TODOS_FILE}
  6. Salir
"""


def handle_option(option):
    """Ejecuta una opción del menú. Devuelve False cuando el usuario quiere salir."""
    if option == "1":
        title = input("¿Qué tarea quieres agregar? ")
        try:
            print(f"Tarea agregada: {add_one_task(title)}")
        except ValueError as error:
            print(error)

    elif option == "2":
        if not todos:
            print("No hay tareas que eliminar.")
            return True
        print_list()
        number = input("¿Qué número de tarea quieres eliminar? ")
        try:
            print(f"Tarea eliminada: {delete_task(number)}")
        except (ValueError, IndexError) as error:
            print(error)

    elif option == "3":
        print_list()

    elif option == "4":
        try:
            print(f"Se guardaron {save_todos()} tareas en {TODOS_FILE}.")
        except OSError as error:
            print(f"No se pudo guardar {TODOS_FILE}: {error}")

    elif option == "5":
        try:
            print(f"Se cargaron {load_todos()} tareas desde {TODOS_FILE}.")
        except FileNotFoundError:
            print(f"Todavía no existe {TODOS_FILE}. Guarda tus tareas primero (opción 4).")
        except OSError as error:
            print(f"No se pudo leer {TODOS_FILE}: {error}")

    elif option == "6":
        print("¡Hasta pronto!")
        return False

    else:
        print("Opción no válida. Escribe un número del 1 al 6.")

    return True


def main():
    print("=== Lista de tareas ===")
    running = True
    while running:
        print(MENU)
        try:
            option = input("Opción: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n¡Hasta pronto!")
            break
        running = handle_option(option)


if __name__ == "__main__":
    main()
