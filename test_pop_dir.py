import unittest
from unittest.mock import Mock

from test_ftp_favorites import FavoritesTestBase


class PopDirTests(FavoritesTestBase):
    def _pop(self, popdir, lastpop):
        from favorites import pop_dir

        pop_dir.POPDIR = popdir
        pop_dir.LASTPOP = lastpop
        pop_dir.POPPING = False
        command = pop_dir.PopDir()
        command.pane = Mock(spec=['set_path'])
        command()
        return pop_dir, command.pane

    def test_goes_back_to_previous_directory(self):
        pop_dir, pane = self._pop(['/old', '/new'] + [''] * 8, 1)

        pane.set_path.assert_called_once_with('/old')
        self.assertEqual(0, pop_dir.LASTPOP)

    def test_wraps_around_the_ring(self):
        pop_dir, pane = self._pop(['/new'] + [''] * 8 + ['/old'], 0)

        pane.set_path.assert_called_once_with('/old')
        self.assertEqual(9, pop_dir.LASTPOP)

    def test_without_earlier_directory_stays_and_reports(self):
        pop_dir, pane = self._pop(['/only'] + [''] * 9, 0)

        pane.set_path.assert_not_called()
        self.fman.show_status_message.assert_called_once()
        self.assertEqual(0, pop_dir.LASTPOP)
        self.assertFalse(pop_dir.POPPING)


if __name__ == '__main__':
    unittest.main()
