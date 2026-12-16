"""Pruebas de la lista de tareas. Ejecuta: python3 test.py"""

import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock

import app


def run_and_capture(function, *args):
    """Ejecuta una función y devuelve lo que imprimió."""
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        function(*args)
    return output.getvalue()


class TodoTestCase(unittest.TestCase):
    def setUp(self):
        app.todos.clear()
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.csv_path = os.path.join(self.tmp_dir.name, "todos.csv")

    def tearDown(self):
        app.todos.clear()
        self.tmp_dir.cleanup()


class AddOneTaskTests(TodoTestCase):
    def test_adds_tasks_in_order(self):
        app.add_one_task("Llamar al proveedor")
        app.add_one_task("Revisar el inventario")
        self.assertEqual(app.todos, ["Llamar al proveedor", "Revisar el inventario"])

    def test_strips_spaces(self):
        self.assertEqual(app.add_one_task("  Enviar factura  "), "Enviar factura")

    def test_rejects_empty_title(self):
        with self.assertRaises(ValueError):
            app.add_one_task("   ")
        self.assertEqual(app.todos, [])

    def test_adds_as_many_tasks_as_needed(self):
        for number in range(1, 51):
            app.add_one_task(f"Tarea {number}")
        self.assertEqual(len(app.todos), 50)


class PrintListTests(TodoTestCase):
    def test_prints_numbered_tasks_in_order(self):
        app.add_one_task("Llamar al proveedor")
        app.add_one_task("Revisar el inventario")
        output = run_and_capture(app.print_list)
        self.assertEqual(output, "1. Llamar al proveedor\n2. Revisar el inventario\n")

    def test_empty_list_message(self):
        self.assertIn("No hay tareas", run_and_capture(app.print_list))


class DeleteTaskTests(TodoTestCase):
    def setUp(self):
        super().setUp()
        for task in ["Uno", "Dos", "Tres"]:
            app.add_one_task(task)

    def test_deletes_task_by_position(self):
        self.assertEqual(app.delete_task(2), "Dos")
        self.assertEqual(app.todos, ["Uno", "Tres"])

    def test_positions_are_renumbered(self):
        app.delete_task(1)
        self.assertEqual(run_and_capture(app.print_list), "1. Dos\n2. Tres\n")

    def test_accepts_number_as_text(self):
        self.assertEqual(app.delete_task("3"), "Tres")

    def test_rejects_invalid_positions(self):
        for position in (0, 4, -1):
            with self.assertRaises(IndexError):
                app.delete_task(position)
        with self.assertRaises(ValueError):
            app.delete_task("dos")
        self.assertEqual(app.todos, ["Uno", "Dos", "Tres"])


class SaveAndLoadTests(TodoTestCase):
    def test_save_writes_csv_with_header(self):
        app.add_one_task("Llamar al proveedor")
        app.add_one_task("Revisar el inventario")
        self.assertEqual(app.save_todos(self.csv_path), 2)
        with open(self.csv_path, encoding="utf-8") as file:
            self.assertEqual(file.read().splitlines(), ["title", "Llamar al proveedor", "Revisar el inventario"])

    def test_save_and_load_round_trip(self):
        tasks = ["Tarea simple", "Con coma, en el título", 'Con "comillas"', "Con acentos: ñandú"]
        for task in tasks:
            app.add_one_task(task)
        app.save_todos(self.csv_path)

        app.todos.clear()
        self.assertEqual(app.load_todos(self.csv_path), len(tasks))
        self.assertEqual(app.todos, tasks)

    def test_load_replaces_current_list(self):
        app.add_one_task("Guardada")
        app.save_todos(self.csv_path)
        app.add_one_task("Sin guardar")
        app.load_todos(self.csv_path)
        self.assertEqual(app.todos, ["Guardada"])

    def test_load_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            app.load_todos(os.path.join(self.tmp_dir.name, "no-existe.csv"))


class CliFlowTests(TodoTestCase):
    def run_cli(self, answers):
        """Ejecuta el menú con las respuestas dadas y devuelve la salida."""
        with mock.patch("builtins.input", side_effect=answers), \
                mock.patch.object(app, "TODOS_FILE", self.csv_path), \
                mock.patch.object(app.save_todos, "__defaults__", (self.csv_path,)), \
                mock.patch.object(app.load_todos, "__defaults__", (self.csv_path,)):
            return run_and_capture(app.main)

    def test_full_flow(self):
        output = self.run_cli([
            "1", "Llamar al proveedor",
            "1", "Revisar el inventario",
            "1", "Enviar factura",
            "2", "2",
            "3",
            "4",
            "6",
        ])
        self.assertIn("Tarea eliminada: Revisar el inventario", output)
        self.assertIn("1. Llamar al proveedor\n2. Enviar factura", output)
        self.assertIn("Se guardaron 2 tareas", output)

        app.todos.clear()
        output = self.run_cli(["5", "3", "6"])
        self.assertIn("Se cargaron 2 tareas", output)
        self.assertEqual(app.todos, ["Llamar al proveedor", "Enviar factura"])

    def test_invalid_input_does_not_crash(self):
        output = self.run_cli(["9", "2", "1", "   ", "5", "6"])
        self.assertIn("Opción no válida", output)
        self.assertIn("No hay tareas que eliminar", output)
        self.assertIn("no puede estar vacío", output)
        self.assertIn("Todavía no existe", output)

    def test_exits_cleanly_on_ctrl_d(self):
        with mock.patch("builtins.input", side_effect=EOFError):
            self.assertIn("Hasta pronto", run_and_capture(app.main))


if __name__ == "__main__":
    unittest.main(verbosity=2)
