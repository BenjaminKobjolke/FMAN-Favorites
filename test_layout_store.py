"""Tests for the saved pane layout store: parsing, validation and migration."""

import unittest

from test_layouts import LayoutsTestBase

LAYOUTS_FILE = 'Favorites Layouts.json'


class LayoutStoreTests(LayoutsTestBase):
    def test_layout_serializes_tab_data_only_when_present(self):
        Layout = self.layout_store.Layout

        self.assertEqual({'panes': ['/a'], 'focus': 0},
                         Layout(['/a']).to_json())
        self.assertEqual(
            {'panes': ['/b'], 'focus': 0, 'tabs': [['/a', '/b']],
             'active_tabs': [1]},
            Layout(['/b'], tabs=[['/a', '/b']], active_tabs=[1]).to_json())
        self.assertEqual(
            {'panes': ['/b'], 'focus': 0, 'tabs': [['/a', '/b']],
             'active_tabs': [1], 'tab_names': [[None, 'Work']]},
            Layout(['/b'], tabs=[['/a', '/b']], active_tabs=[1],
                   tab_names=[[None, 'Work']]).to_json())

    def test_last_layout_name_only_returns_stored_layouts(self):
        self.layouts = {'Work': {'panes': ['/w'], 'focus': 0}}

        for stored, expected in ((None, None), (3, None), ('Gone', None),
                                 ('Home', None), ('Work', 'Work')):
            with self.subTest(stored=stored):
                self.settings['last_layout'] = stored
                self.assertEqual(expected, self.layout_store.last_layout_name())

    def test_remember_last_layout_saves_settings(self):
        self.layout_store.remember_last_layout('Work')

        self.assertEqual('Work', self.settings['last_layout'])
        self.assertEqual(['Favorites Settings.json'], self.saved)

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

    def test_tab_data_is_loaded_only_when_all_fields_are_valid(self):
        Layout = self.layout_store.Layout
        self.layouts = {
            'Valid': {'panes': ['/b'], 'tabs': [['/a', '/b']],
                      'active_tabs': [1]},
            'Empty': {'panes': ['/a'], 'tabs': [[]], 'active_tabs': [0]},
            'Mismatched': {'panes': ['/a'], 'tabs': [['/a']],
                           'active_tabs': []},
            'NonString': {'panes': ['/a'], 'tabs': [['/a', 1]],
                          'active_tabs': [0]},
            'NonInteger': {'panes': ['/a'], 'tabs': [['/a']],
                           'active_tabs': ['0']},
            'BooleanIndex': {'panes': ['/a'], 'tabs': [['/a']],
                             'active_tabs': [True]},
            'OutOfRange': {'panes': ['/a'], 'tabs': [['/a']],
                           'active_tabs': [1]},
            'MissingActive': {'panes': ['/a'], 'tabs': [['/a']]},
        }

        loaded = self.layout_store.load_layouts()

        self.assertEqual(Layout(['/b'], tabs=[['/a', '/b']], active_tabs=[1]),
                         loaded['Valid'])
        for name in ('Empty', 'Mismatched', 'NonString', 'NonInteger',
                     'BooleanIndex', 'OutOfRange', 'MissingActive'):
            with self.subTest(name=name):
                self.assertEqual(Layout(['/a']), loaded[name])

    def test_malformed_tab_names_are_dropped_without_losing_tabs(self):
        Layout = self.layout_store.Layout
        tabs = [['/a', '/b'], ['/c']]
        active_tabs = [1, 0]
        valid = {'panes': ['/b', '/c'], 'tabs': tabs,
                 'active_tabs': active_tabs}
        self.layouts = {
            'WrongPaneCount': {**valid, 'tab_names': [['A', 'B']]},
            'WrongTabCount': {**valid, 'tab_names': [['A'], ['C']]},
            'InvalidName': {**valid, 'tab_names': [['A', 1], ['C']]},
            'Valid': {**valid, 'tab_names': [[None, 'B'], ['C']]},
        }

        loaded = self.layout_store.load_layouts()

        for name in ('WrongPaneCount', 'WrongTabCount', 'InvalidName'):
            with self.subTest(name=name):
                self.assertEqual(Layout(['/b', '/c'], tabs=tabs,
                                        active_tabs=active_tabs), loaded[name])
        self.assertEqual(
            Layout(['/b', '/c'], tabs=tabs, active_tabs=active_tabs,
                   tab_names=[[None, 'B'], ['C']]),
            loaded['Valid'])

    def test_layout_names_start_with_built_in_home(self):
        self.layouts = {'Work': {'panes': ['~/w'], 'focus': 0}}

        self.assertEqual(['Home', 'Work'], self.layout_store.layout_names())


if __name__ == '__main__':
    unittest.main()
