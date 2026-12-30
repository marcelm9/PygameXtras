import unittest

import pygame

from ..src.classes.Button import Button
from ..src.classes.Entry import Entry
from ..src.classes.Label import Label

RED = pygame.Color("red")
BLACK = pygame.Color("black")


class TestWidgetBorders(unittest.TestCase):
    def make_widget(self, widget=Label, **kwargs):
        return widget(
            pygame.Surface((40, 30)), "", 12, (20, 15), fd=(30, 20), bc="red", **kwargs
        )

    def test_top_and_bottom_only(self):
        for widget in (Label, Button, Entry):
            with self.subTest(widget=widget):
                label = self.make_widget(
                    widget, borderwidth_top=1, borderwidth_bottom=2
                )
                label.draw()
                rect = label.background_rect
                for y in range(rect.height):
                    expected = RED if y == 0 or y >= rect.height - 2 else BLACK
                    for x in (rect.left, rect.centerx, rect.right - 1):
                        pixel = label.surface.get_at((x, rect.top + y))
                        self.assertEqual(pixel, expected)

    def test_side_overrides_follow_the_widget_and_survive_width_updates(self):
        label = self.make_widget(bw=1, bwl=0, borderwidth_right=3)
        label.draw_to(pygame.Surface((40, 30)))
        label.update_borderwidth(2)
        label.update_pos((16, 12))
        target = pygame.Surface((40, 30))
        label.draw_to(target)
        rect = label.background_rect
        for y in range(rect.height):
            for x in range(rect.width):
                border = y < 2 or y >= rect.height - 2 or x >= rect.width - 3
                self.assertEqual(
                    target.get_at((rect.left + x, rect.top + y)),
                    RED if border else BLACK,
                )
        self.assertEqual(label.surface.get_at(rect.topleft), BLACK)

    def test_rounded_border_respects_and_restores_the_target_clip(self):
        label = self.make_widget(br=6, bwb=2)
        rect = label.background_rect
        clip = pygame.Rect(rect.centerx, 0, 20, 30)
        label.surface.set_clip(clip)
        label.draw()
        self.assertEqual(label.surface.get_clip(), clip)
        y = rect.bottom - 1
        self.assertEqual(label.surface.get_at((rect.centerx - 1, y)), BLACK)
        self.assertEqual(label.surface.get_at((rect.centerx, y)), RED)
        self.assertEqual(label.surface.get_at((rect.right - 1, y)), BLACK)

    def test_disabling_the_bottom_keeps_the_top_corners_connected(self):
        full = self.make_widget(bw=1, br=8)
        partial = self.make_widget(bw=1, br=8, bwb=0)
        full.draw()
        partial.draw()
        rect = full.background_rect
        for y in range(rect.top, rect.centery):
            for x in range(rect.left, rect.right):
                self.assertEqual(
                    partial.surface.get_at((x, y)), full.surface.get_at((x, y))
                )
        self.assertEqual(partial.surface.get_at((rect.centerx, rect.bottom - 1)), BLACK)

    def test_bottom_border_changes_color_without_covering_the_background(self):
        label = self.make_widget(template={"bwb": 2}, bgc="white")
        label.draw()
        x, y = label.background_rect.midbottom
        self.assertEqual(label.surface.get_at((x, y - 1)), RED)
        label.update_colors(bordercolor="blue")
        label.draw()
        self.assertEqual(label.surface.get_at((x, y - 1)), pygame.Color("blue"))
        self.assertEqual(label.surface.get_at((x, y - 3)), pygame.Color("white"))

    def test_invalid_side_width(self):
        for width in (-1, 1.5):
            with self.subTest(width=width):
                with self.assertRaisesRegex(ValueError, r"Label\.borderwidth_left"):
                    self.make_widget(borderwidth_left=width)
