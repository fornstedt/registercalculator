"""Exercise the field panel without starting the main event loop."""

import io
import json
import tkinter as tk
import unittest
from tkinter import ttk

from registercalculator import RegisterCalculator
from registercalculator.register import DataRegister


class TestRemoveField(unittest.TestCase):
    def setUp(self):
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"Tk display unavailable: {error}")
        root.withdraw()
        self.addCleanup(root.destroy)
        self.app = RegisterCalculator.__new__(RegisterCalculator)
        self.app.register = DataRegister(value=0xAB)
        self.app.bottomframe = tk.Frame(root)
        self.app.fields = []

    def remove_row(self, row):
        buttons = [
            widget
            for widget in self.app.bottomframe.grid_slaves(row=row)
            if isinstance(widget, ttk.Button) and widget["text"] == "Remove"
        ]
        self.assertEqual(len(buttons), 1)
        buttons[0].invoke()

    def test_remove_middle_field(self):
        app = self.app
        app._add_field(7, 4, "high")
        app._add_field(0, 0, "flag")
        app._add_field(3, 0, "low")
        high, flag, low = app.fields

        self.remove_row(2)
        self.assertEqual(app.fields, [high, low])
        self.assertFalse(flag.checkbox.winfo_exists())
        self.assertEqual(low.name_entry.grid_info()["row"], 2)
        self.assertEqual(app.register.value, 0xAB)
        app.register.value = 0x34
        self.assertEqual(high.hex_entry.get(), "3")
        self.assertEqual(low.hex_entry.get(), "4")

        output = io.StringIO()
        app._export_fields(output)
        fields = json.loads(output.getvalue())["fields"]
        self.assertEqual([field["name"] for field in fields], ["high", "low"])

        app._add_field(2, 2, "new")
        self.assertEqual(app.fields[-1].name_entry.grid_info()["row"], 3)
        self.remove_row(2)
        self.assertEqual(app.fields[-1].name_entry.get(), "new")

    def test_remove_last_field(self):
        app = self.app
        app._add_field(3, 0)
        self.remove_row(1)
        self.assertEqual(app.fields, [])
        self.assertEqual(app.bottomframe.winfo_children(), [])
        app._add_field(7, 4)
        self.assertEqual(app.fields[0].hex_entry.get(), "A")
        self.assertEqual(app.fields[0].name_entry.grid_info()["row"], 1)
