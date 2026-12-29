import unittest

import pygame

from ..src.classes.Entry import Entry


class TestEntry(unittest.TestCase):
    def make_entry(self, **kwargs):
        surface = pygame.Surface((240, 80))
        return Entry(surface, "", 24, (120, 40), fd=(200, 40), **kwargs)

    def test_cursor_replaces_placeholder_until_focus_is_lost(self):
        entry = self.make_entry(twe="Name", ast=True)
        self.assertEqual(entry.text, "Name")
        self.assertTrue(entry.italic)

        entry.update(
            [pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(120, 40))]
        )
        self.assertTrue(entry.get_state())
        self.assertEqual(entry.text, "|")
        self.assertEqual(entry.get(), "")
        self.assertFalse(entry.italic)

        entry.update([pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(0, 0))])
        self.assertEqual(entry.text, "Name")
        self.assertTrue(entry.italic)

    def test_backspace_leaves_cursor_in_empty_entry(self):
        entry = self.make_entry(text_when_empty="Name", auto_style=True)
        entry.set_state(True)
        entry.update([])
        entry.set("a")
        self.assertEqual(entry.text, "a|")
        self.assertEqual(entry.get(), "a")

        entry.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_BACKSPACE)])
        self.assertEqual(entry.text, "|")
        self.assertEqual(entry.get(), "")
        self.assertFalse(entry.italic)

    def test_hidden_cursor_keeps_placeholder_and_restores_input_style(self):
        entry = self.make_entry(twe="Name", ast=True, show_cursor=False, bold=True)
        entry.set_state(True)
        entry.update([])
        self.assertEqual(entry.text, "Name")
        self.assertEqual(entry.get(), "")

        entry.set("Ada")
        self.assertEqual(entry.text, "Ada")
        self.assertFalse(entry.italic)
        self.assertTrue(entry.bold)
        entry.clear()
        self.assertEqual(entry.text, "Name")
        self.assertTrue(entry.italic)

    def test_clear_resets_a_moved_cursor(self):
        entry = self.make_entry(twe="Name")
        entry.set("abc")
        entry.set_state(True)
        entry.update([])
        entry.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_LEFT)])
        self.assertEqual(entry.text, "ab|c")

        entry.clear()
        entry.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_BACKSPACE)])
        self.assertEqual(entry.text, "|")
        self.assertEqual(entry.get(), "")

    def test_entry_options_do_not_reach_label(self):
        entry = self.make_entry(
            text_when_empty="Name", twe="Other", sc=False, mc=3, min=1, si="str"
        )
        self.assertEqual(entry.text, "Name")
        self.assertFalse(entry.show_cursor)
        self.assertEqual(entry.max_chars, 3)
        self.assertEqual(entry.min_chars, 1)
        self.assertEqual(entry.strict_input, "str")

    def test_max_chars_keeps_text_after_cursor(self):
        entry = self.make_entry(max_chars=3)
        entry.set("ac")
        entry.set_state(True)
        entry.update([])
        entry.update([pygame.event.Event(pygame.KEYUP, key=pygame.K_LEFT)])
        entry.update(
            [
                pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b),
                pygame.event.Event(pygame.KEYDOWN, key=pygame.K_x),
            ]
        )
        self.assertEqual(entry.get(), "abc")
        self.assertEqual(entry.text, "ab|c")

        entry.update([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_x)])
        self.assertEqual(entry.get(), "abc")
        self.assertEqual(entry.text, "ab|c")

    def test_min_chars_stops_backspace_but_allows_clear(self):
        for show_cursor in (True, False):
            with self.subTest(show_cursor=show_cursor):
                entry = self.make_entry(min_chars=1, show_cursor=show_cursor)
                entry.set("ab")
                entry.set_state(True)
                backspace = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_BACKSPACE)
                entry.update([backspace, backspace])
                self.assertEqual(entry.get(), "a")
                entry.clear()
                self.assertEqual(entry.get(), "")

    def test_focus_does_not_truncate_text_set_by_the_caller(self):
        entry = self.make_entry(mc=2)
        entry.set("abc")
        entry.set_state(True)
        entry.update([])
        self.assertEqual(entry.get(), "abc")

    def test_unknown_keyword_is_still_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown_option"):
            self.make_entry(twe="Name", unknown_option=True)
