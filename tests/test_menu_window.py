from unittest import TestCase
from unittest.mock import Mock, patch

from panda3d.core import WindowProperties

from game.ui import menu


class MenuWindowTests(TestCase):
    def test_cursor_changes_do_not_move_or_resize_the_window(self):
        win = Mock()
        with (
            patch.object(menu.application, "base", win=win),
            patch.object(menu, "mouse") as mouse,
        ):
            for locked in (True, False, True):
                menu.set_cursor_lock(locked)
                props = win.requestProperties.call_args.args[0]
                expected = WindowProperties()
                expected.set_cursor_hidden(locked)
                expected.set_mouse_mode(
                    WindowProperties.M_confined
                    if locked
                    else WindowProperties.M_absolute
                )
                self.assertEqual(props, expected)
                self.assertEqual(mouse._locked, locked)
                self.assertTrue(mouse._locked_mouse_last_frame)
