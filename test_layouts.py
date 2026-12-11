"""Tests for saved pane layout palette commands and shared layout test helpers."""

import os
import tempfile
import unittest
from unittest.mock import Mock, patch

from test_ftp_favorites import FavoritesTestBase


def _directory_pane(path='/dir'):
    pane = Mock(spec=['get_path', 'set_path', 'get_tabs', 'set_tabs', 'focus',
                      'get_mounted_widget'])
    pane.get_path.return_value = path
    pane.get_tabs.return_value = {
        'tabs': [path], 'tab_names': [None], 'active_tab': 0,
    }
    pane.get_mounted_widget.return_value = None
    return pane


def _legacy_directory_pane(path='/dir'):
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

        self.assertEqual(
            {'Work': {
                'panes': ['/a', '/b', '/c'], 'focus': 2,
                'tabs': [['/a'], ['/b'], ['/c']], 'active_tabs': [0, 0, 0],
                'tab_names': [[None], [None], [None]],
            }},
            self.layouts)

    def test_save_layout_stores_tabs_and_shortens_the_active_tab(self):
        panes = [_directory_pane('/active-left'), _directory_pane('/active-right')]
        panes[0].get_tabs.return_value = {
            'tabs': ['/left', '/active-left'],
            'tab_names': [None, 'Left work'], 'active_tab': 1,
        }
        panes[1].get_tabs.return_value = {
            'tabs': ['/active-right', '/right'],
            'tab_names': ['Right work', None], 'active_tab': 0,
        }
        command = self.commands.SaveLayout()
        command.pane = panes[0]
        command.pane.window = self._window(panes)
        self.fman.show_prompt.return_value = ('Work', True)
        with patch.object(self.commands, 'shortenDirPath',
                          side_effect=lambda path: 'short:' + path):
            command()

        self.assertEqual(
            {'Work': {
                'panes': ['short:/active-left', 'short:/active-right'],
                'focus': 0,
                'tabs': [['short:/left', 'short:/active-left'],
                         ['short:/active-right', 'short:/right']],
                'active_tabs': [1, 0],
                'tab_names': [[None, 'Left work'], ['Right work', None]],
            }},
            self.layouts)

    def test_save_layout_without_tab_api_keeps_path_only_format(self):
        panes = [_legacy_directory_pane('/a'), _legacy_directory_pane('/b')]
        command = self.commands.SaveLayout()
        command.pane = panes[0]
        command.pane.window = self._window(panes)
        self.fman.show_prompt.return_value = ('Work', True)

        command()

        self.assertEqual({'Work': {'panes': ['/a', '/b'], 'focus': 0}},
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
        self.assertEqual(
            [{'tabs': ['/x'], 'tab_names': [None], 'active_tab': 0},
             {'tabs': ['/y'], 'tab_names': [None], 'active_tab': 0},
             {'tabs': ['/z'], 'tab_names': [None], 'active_tab': 0}],
            [pane.set_tabs.call_args.args[0] for pane in panes])
        panes[2].focus.assert_called_once_with()

    def test_apply_layout_restores_tabs_and_active_indexes(self):
        self.layouts = {
            'Work': {
                'panes': ['/active-left', '/active-right'],
                'tabs': [['/left', '/active-left'], ['/active-right', '/right']],
                'active_tabs': [1, 0],
                'tab_names': [[None, 'Left work'], ['Right work', None]],
            },
        }
        panes = [_directory_pane(), _directory_pane()]

        self.commands.apply_layout(self._window(panes), 'Work')

        panes[0].set_tabs.assert_called_once_with({
            'tabs': ['/left', '/active-left'],
            'tab_names': [None, 'Left work'], 'active_tab': 1,
        })
        panes[1].set_tabs.assert_called_once_with({
            'tabs': ['/active-right', '/right'],
            'tab_names': ['Right work', None], 'active_tab': 0,
        })

    def test_apply_older_layouts_restores_unnamed_tabs_and_replaces_existing(self):
        self.layouts = {
            'OldTabs': {
                'panes': ['/active'], 'tabs': [['/first', '/active']],
                'active_tabs': [1],
            },
            'NoTabs': {'panes': ['/only'], 'focus': 0},
        }

        for name, expected in (
                ('OldTabs', {'tabs': ['/first', '/active'],
                             'tab_names': [None, None], 'active_tab': 1}),
                ('NoTabs', {'tabs': ['/only'], 'tab_names': [None],
                            'active_tab': 0})):
            with self.subTest(name=name):
                pane = _directory_pane('/existing')
                self.commands.apply_layout(self._window([pane]), name)
                pane.set_tabs.assert_called_once_with(expected)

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
        self.assertEqual(
            [{'tabs': [home], 'tab_names': [None], 'active_tab': 0},
             {'tabs': [home], 'tab_names': [None], 'active_tab': 0}],
            [pane.set_tabs.call_args.args[0] for pane in panes])

    def test_apply_layout_without_tab_api_keeps_path_behavior(self):
        self.layouts = {'One': {'panes': ['/folder'], 'focus': 0}}
        pane = _legacy_directory_pane()

        self.commands.apply_layout(self._window([pane]), 'One')

        pane.set_path.assert_called_once_with('/folder')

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
