# Todo List CLI en Python

Herramienta de terminal para que el equipo de operaciones gestione tareas pendientes: agregar, listar y eliminar tareas, y guardarlas en `todos.csv` para recuperarlas en otra sesión.

Proyecto *Todo List CLI con Python* · 4Geeks Academy · módulo *Coding Fundamentals with Python*. Solo usa la librería estándar de Python.

## Uso

Requisitos: Python 3.9 o superior. También se puede abrir en GitHub Codespaces, que configura el entorno automáticamente.

```bash
python3 app.py    # inicia la aplicación
python3 test.py   # ejecuta las pruebas
```

```
=== Lista de tareas ===

Elige una opción:
  1. Agregar una tarea
  2. Eliminar una tarea
  3. Ver la lista de tareas
  4. Guardar las tareas en todos.csv
  5. Cargar las tareas desde todos.csv
  6. Salir

Opción: 3
1. Llamar al proveedor
2. Revisar el inventario
3. Enviar factura a cliente

Opción: 2
¿Qué número de tarea quieres eliminar? 2
Tarea eliminada: Revisar el inventario

Opción: 4
Se guardaron 2 tareas en todos.csv.
```

## Requisitos del proyecto

| Requisito | Implementación en [`app.py`](app.py) |
| --- | --- |
| Agregar una tarea por título | `add_one_task(title)`: la añade al final de la lista; rechaza títulos vacíos |
| Mostrar las tareas con su posición | `print_list()`: lista numerada desde 1, en orden de llegada |
| Eliminar una tarea por su posición | `delete_task(number_to_delete)`: acepta el número como entero o texto; avisa si la posición no existe |
| Guardar en `todos.csv` | `save_todos()`: CSV con cabecera `title` y una tarea por fila (admite comas, comillas y acentos) |
| Cargar desde `todos.csv` | `load_todos()`: sustituye la lista en memoria por la guardada |
| Agregar tantas tareas como haga falta y usarlo todo desde la terminal | Menú en bucle hasta elegir "Salir"; las entradas no válidas muestran un aviso sin cerrar el programa |

Editar tareas queda fuera del alcance: se elimina y se vuelve a crear.

## Pruebas

[`test.py`](test.py) usa `unittest` y cubre cada función y el flujo completo del menú (crear, listar, eliminar, guardar y cargar), con entradas no válidas y archivos temporales, sin tocar tu `todos.csv`.

## Decisiones

- **Lista en memoria única.** Las funciones modifican `todos` en el sitio (`append`, `pop`, `todos[:] = …`), sin usar `global`.
- **Errores separados de la interfaz.** Las funciones lanzan `ValueError`, `IndexError` o `FileNotFoundError`, y el menú los convierte en mensajes claros. Así son fáciles de probar y reutilizar.
- **`todos.csv` no se sube al repositorio** (está en `.gitignore`), porque son datos de cada usuario.
