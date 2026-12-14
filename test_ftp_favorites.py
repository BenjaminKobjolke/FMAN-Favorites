import importlib
import os
import sys
import types
import unittest
from unittest.mock import Mock


def _drop_favorites_modules():
    for name in list(sys.modules):
        if name == 'favorites' or name.startswith('favorites.'):
            sys.modules.pop(name, None)


class FavoritesTestBase(unittest.TestCase):
    def setUp(self):
        self.settings = {}
        self.bookmarks = {}
        self.connections = []
        self.saved = []
        # None stands for a missing file; tests that migrate pairs set it.
        self.layouts = {}
        self.fman = types.ModuleType('fman')
        self.fman.DirectoryPaneCommand = type('DirectoryPaneCommand', (), {})
        self.fman.DirectoryPaneListener = type('DirectoryPaneListener', (), {})
        self.fman.QuicksearchItem = lambda item, title=None, highlight=None: \
            types.SimpleNamespace(item=item, title=title or item, highlight=highlight)
        self.fman.show_prompt = Mock()
        self.fman.show_alert = Mock()
        self.fman.show_quicksearch = Mock()
        self.fman.show_status_message = Mock()
        self.fman.clear_status_message = Mock()

        self.fman_impl = types.ModuleType('fman.impl')
        self.fman_impl.__path__ = []
        self.fman_impl_util = types.ModuleType('fman.impl.util')
        self.fman_impl_util.__path__ = []
        self.fman_impl_qt = types.ModuleType('fman.impl.util.qt')
        self.fman_impl_qt.__path__ = []
        self.fman_impl_qt_thread = types.ModuleType('fman.impl.util.qt.thread')
        self.fman_impl_qt_thread.run_in_main_thread = lambda function: function

        def load_json(name, default=None, **kwargs):
            if name == 'Favorites Settings.json':
                return self.settings
            if name == 'FTP Bookmarks.json':
                return self.bookmarks
            if name == 'Favorites Layouts.json':
                return default if self.layouts is None else self.layouts
            return default

        def save_json(name, value=None):
            self.saved.append(name)
            if name == 'Favorites Layouts.json':
                self.layouts = value

        self.fman.load_json = load_json
        self.fman.save_json = save_json
        self.url_module = types.ModuleType('fman.url')
        self.url_module.as_human_readable = str
        self.url_module.as_url = str
        self.url_module.splitscheme = lambda path: ('', path)
        self.fs_module = types.ModuleType('fman.fs')
        self.fs_module.is_dir = lambda path: False
        self.core_module = types.ModuleType('core')
        self.matchers_module = types.ModuleType('core.quicksearch_matchers')
        self.matchers_module.contains_chars = lambda text, query: query in text
        self.matchers_module.contains_chars_any_order = (
            lambda text, query: all(word in text for word in query.split())
            if query.split() else None
        )
        self.ftpclient = types.ModuleType('ftpclient')
        self.ftpclient.__path__ = []
        self.commands = types.ModuleType('ftpclient.commands')
        self.commands._goto_ftp = Mock()
        self.ftp = types.ModuleType('ftpclient.ftp')
        self.ftp.FtpWrapper = type('FtpWrapper', (), {})
        self.ftp.FtpWrapper.get_open_connections = classmethod(
            lambda cls: self.connections)
        self.ftpclient.commands = self.commands
        self.ftpclient.ftp = self.ftp
        sys.modules.update({
            'fman': self.fman,
            'fman.impl': self.fman_impl,
            'fman.impl.util': self.fman_impl_util,
            'fman.impl.util.qt': self.fman_impl_qt,
            'fman.impl.util.qt.thread': self.fman_impl_qt_thread,
            'fman.url': self.url_module,
            'fman.fs': self.fs_module,
            'core': self.core_module,
            'core.quicksearch_matchers': self.matchers_module,
            'ftpclient': self.ftpclient,
            'ftpclient.commands': self.commands,
            'ftpclient.ftp': self.ftp,
        })
        _drop_favorites_modules()
        self.favorites = importlib.import_module('favorites')

    def tearDown(self):
        _drop_favorites_modules()
        for name in ('fman', 'fman.impl', 'fman.impl.util', 'fman.impl.util.qt',
                     'fman.impl.util.qt.thread', 'fman.url', 'fman.fs', 'core',
                     'core.quicksearch_matchers', 'ftpclient',
                     'ftpclient.commands', 'ftpclient.ftp'):
            sys.modules.pop(name, None)


class FtpFavoritesTests(FavoritesTestBase):

    def test_package_imports_without_fman_runtime(self):
        _drop_favorites_modules()
        for name in list(sys.modules):
            if name == 'fman' or name.startswith('fman.'):
                sys.modules.pop(name, None)
            elif name == 'core' or name.startswith('core.'):
                sys.modules.pop(name, None)

        package = importlib.import_module('favorites')

        self.assertIsNotNone(package)

    def test_missing_ftp_plugin_is_detected_and_toggle_hidden(self):
        for name in ('ftpclient', 'ftpclient.commands', 'ftpclient.ftp'):
            sys.modules.pop(name, None)
        self.assertIsNone(self.favorites.ftp_support._ftp())
        self.assertFalse(self.favorites.ToggleFtpInFavorites().is_visible())

    def test_package_exposes_every_command_class(self):
        command_names = (
            'OpenLayout', 'ToggleFtpInFavorites', 'GoToFavorite',
            'CopyToFavorite', 'MoveToFavorite', 'DeleteLayout',
            'RemoveFavoriteDirectory', 'RemoveShortenerDirectory', 'SaveLayout',
            'SetFavoriteDirectory', 'SetShortenDirectory', 'SetHotDir',
            'GoToHotDir', 'PopdirectoryListener', 'PopDir',
            'ListAllHotdirs', 'ClearHotdirs',
            'ShowFavoritesPanel', 'OpenFavoritesPanelEntry',
        )

        for name in command_names:
            with self.subTest(name=name):
                self.assertTrue(hasattr(self.favorites, name))

    def test_expand_dir_path_resolves_shortener(self):
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir:
            shortener_file = os.path.join(temp_dir, 'shorteners')
            with open(shortener_file, 'w') as file:
                file.write('work|' + temp_dir + '\n')
            self.favorites.paths.SHORTENERLIST = shortener_file

            self.assertEqual(
                os.path.normpath(os.path.join(temp_dir, 'sub')),
                os.path.normpath(
                    self.favorites.paths.expandDirPath('{{work}}/sub')),
            )

    def test_toggle_persists_new_state_and_reports_it(self):
        command = self.favorites.ToggleFtpInFavorites()

        command()

        self.assertTrue(self.settings['show_ftp'])
        self.assertEqual(['Favorites Settings.json'], self.saved)
        self.fman.show_alert.assert_called_once_with('FTP in Favorites is on.')

    def test_suggestions_include_ftp_items_only_when_enabled(self):
        alias = 'ftp://example.test'
        self.bookmarks[alias] = ('ftp://example.test', '/home')
        self.connections.append(
            ('ftp://connected.test', 'ftp://connected.test/docs'))
        command = self.favorites.GoToFavorite()

        self.assertEqual(
            [], [item.item for item in command._suggest_directory('')
                 if item.item.startswith('FTP')])
        self.settings['show_ftp'] = True
        names = [item.item for item in command._suggest_directory('')]
        self.assertIn('FTP: ' + alias, names)
        self.assertIn('FTP open: ftp://connected.test', names)

    def test_bookmark_selection_opens_url_at_bookmark_default_path(self):
        alias = 'ftp://example.test'
        self.bookmarks[alias] = ('ftp://example.test', '/home/docs')
        command = self.favorites.GoToFavorite()
        command.pane = Mock()
        self.fman.show_quicksearch.return_value = ('', 'FTP: ' + alias)

        command()

        self.commands._goto_ftp.assert_called_once_with(
            command.pane, 'ftp://example.test/home/docs')

    def test_open_connection_selection_navigates_to_last_url(self):
        base_url = 'ftp://connected.test'
        last_url = base_url + '/docs'
        self.connections.append((base_url, last_url))
        command = self.favorites.GoToFavorite()
        command.pane = Mock()
        self.fman.show_quicksearch.return_value = (
            '', 'FTP open: ' + base_url)

        command()

        command.pane.set_path.assert_called_once_with(last_url)


if __name__ == '__main__':
    unittest.main()
