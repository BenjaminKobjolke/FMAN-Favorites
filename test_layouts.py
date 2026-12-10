"""Tests for saved pane layouts: store, migration and palette commands."""

import os
import tempfile
import unittest
from unittest.mock import Mock, patch

from test_ftp_favorites import FavoritesTestBase

LAYOUTS_FILE = 'Favorites Layouts.json'


def _directory_pane(path='/dir'):
    pane = Mock(spec=['get_path', 'set_path', 'focus', 'get_mounted_widget'])
    pane.get_path.return_value = path
    pane.get_mounted_widget.return_value = None
    return pane


def _panel_pane():
    pane = Mock(spec=['get_path', 'set_path', 'focus', 'get_mounted_widget'])
    pane.get_mounted_widget.return_value = object()
    return pane


class LayoutsTestBase(FavoritesTestBase):
    def setUp(self):
        super().setUp()
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.pair_file = os.path.join(temp_dir.name, 'pairs')
        from favorites import layout_store
        self.layout_store = layout_store
        patcher = patch.object(layout_store, 'FAVORITEPAIRS', self.pair_file)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _window(self, panes):
        window = Mock(spec=['get_panes', 'add_pane', 'remove_pane'])
        window.get_panes.side_effect = lambda: list(panes)

        def add_pane():
            pane = _directory_pane()
            panes.append(pane)
            return pane

        window.add_pane.side_effect = add_pane
        window.remove_pane.side_effect = panes.remove
        return window


class LayoutStoreTests(LayoutsTestBase):
    def test_migrates_pairs_once_when_layouts_file_is_missing(self):
        Layout = self.layout_store.Layout
        self.layouts = None
        with open(self.pair_file, 'w') as file:
            file.write('Code|~/code|~/other\nbroken line\n')

        self.assertEqual({'Code': Layout(['~/code', '~/other'], 0)},
                         self.layout_store.load_layouts())
        self.assertEqual([LAYOUTS_FILE], self.saved)

        self.layouts = {}
        self.assertEqual({}, self.layout_store.load_layouts())
        self.assertEqual([LAYOUTS_FILE], self.saved)

    def test_invalid_entries_are_skipped_and_focus_is_clamped(self):
        Layout = self.layout_store.Layout
        self.layouts = {
            'NoPanes': {'focus': 0},
            'Empty': {'panes': []},
            'NotStrings': {'panes': [1, 2]},
            'NotDict': 'x',
            'Wide': {'panes': ['~/a', '~/b'], 'focus': 5},
        }

        self.assertEqual({'Wide': Layout(['~/a', '~/b'], 0)},
                         self.layout_store.load_layouts())

    def test_layout_names_start_with_built_in_home(self):
        self.layouts = {'Work': {'panes': ['~/w'], 'focus': 0}}

        self.assertEqual(['Home', 'Work'], self.layout_store.layout_names())


class LayoutCommandTests(LayoutsTestBase):
    def setUp(self):
        super().setUp()
        from favorites import layout_commands
        self.commands = layout_commands

    def test_save_layout_stores_directory_panes_and_focus(self):
        panes = [_directory_pane('/a'), _panel_pane(), _directory_pane('/b'),
                 _directory_pane('/c')]
        command = self.commands.SaveLayout()
        command.pane = panes[3]
        command.pane.window = self._window(panes)
        self.fman.show_prompt.return_value = ('Work', True)

        command()

        self.assertEqual({'Work': {'panes': ['/a', '/b', '/c'], 'focus': 2}},
                         self.layouts)

    def test_save_layout_ignores_cancelled_or_empty_name(self):
        panes = [_directory_pane('/a')]
        command = self.commands.SaveLayout()
        command.pane = panes[0]
        command.pane.window = self._window(panes)

        for answer in (('Work', False), ('  ', True)):
            with self.subTest(answer=answer):
                self.fman.show_prompt.return_value = answer
                command()
                self.assertEqual({}, self.layouts)
                self.assertEqual([], self.saved)

    def test_apply_layout_adds_missing_panes_and_focuses_saved_pane(self):
        self.layouts = {'Three': {'panes': ['/x', '/y', '/z'], 'focus': 2}}
        panes = [_directory_pane(), _directory_pane()]
        window = self._window(panes)

        self.commands.apply_layout(window, 'Three')

        window.add_pane.assert_called_once_with()
        self.assertEqual(['/x', '/y', '/z'],
                         [pane.set_path.call_args.args[0] for pane in panes])
        panes[2].focus.assert_called_once_with()

    def test_apply_layout_removes_extra_directory_panes_but_keeps_panel(self):
        self.layouts = {'Two': {'panes': ['/x', '/y'], 'focus': 0}}
        panel = _panel_pane()
        panes = [_directory_pane(), panel, _directory_pane(),
                 _directory_pane(), _directory_pane()]
        extra = panes[3:]
        window = self._window(panes)

        self.commands.apply_layout(window, 'Two')

        self.assertEqual([extra[0], extra[1]],
                         [call.args[0] for call in window.remove_pane.call_args_list])
        self.assertIn(panel, panes)
        panel.set_path.assert_not_called()
        panes[0].focus.assert_called_once_with()

    def test_apply_home_layout_sets_two_panes_to_home(self):
        panes = [_directory_pane(), _directory_pane()]

        self.commands.apply_layout(self._window(panes), 'Home')

        home = os.path.expanduser('~')
        self.assertEqual([home, home],
                         [pane.set_path.call_args.args[0] for pane in panes])

    def test_delete_layout_removes_picked_name_and_hides_home(self):
        self.layouts = {'Work': {'panes': ['/w'], 'focus': 0},
                        'Play': {'panes': ['/p'], 'focus': 0}}
        command = self.commands.DeleteLayout()
        command.pane = _directory_pane()

        self.assertEqual(['Work', 'Play'],
                         [item.item for item in command._suggest_layout('')])
        self.fman.show_quicksearch.return_value = ('', 'Work')
        command()

        self.assertEqual({'Play': {'panes': ['/p'], 'focus': 0}}, self.layouts)

    def test_open_layout_matches_words_in_any_order(self):
        self.layouts = {'Downloads to Projects': {'panes': ['/d'], 'focus': 0}}
        command = self.commands.OpenLayout()

        names = [item.item for item in command._suggest_layout('projects down')]

        self.assertEqual(['Downloads to Projects'], names)


if __name__ == '__main__':
    unittest.main()
