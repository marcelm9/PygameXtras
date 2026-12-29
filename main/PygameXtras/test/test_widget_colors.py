import unittest

import pygame

from ..src.classes.Button import Button
from ..src.classes.Entry import Entry
from ..src.classes.Label import Label


class TestWidgetColors(unittest.TestCase):
    def make_widget(self, widget, **kwargs):
        return widget(pygame.Surface((240, 80)), "Test", 24, (120, 40), **kwargs)

    def test_invalid_color_identifies_widget_and_option(self):
        for widget in (Label, Button, Entry):
            for name, alias in (
                ("textcolor", "tc"),
                ("backgroundcolor", "bgc"),
                ("bordercolor", "bc"),
            ):
                with self.subTest(widget=widget, option=alias):
                    with self.assertRaises(ValueError) as error:
                        self.make_widget(widget, **{alias: (-10, -10, -10)})
                    message = str(error.exception)
                    self.assertIn(widget.__name__, message)
                    self.assertIn(name, message)
                    self.assertIn(f"({alias})", message)
                    self.assertIn("0-255", message)
                    self.assertIn("(-10, -10, -10)", message)

    def test_invalid_update_identifies_option_and_preserves_color(self):
        label = self.make_widget(Label, backgroundcolor=128)
        with self.assertRaisesRegex(ValueError, "backgroundcolor.*256"):
            label.update_colors(backgroundcolor=256)
        self.assertEqual(label.backgroundcolor, (128, 128, 128))
