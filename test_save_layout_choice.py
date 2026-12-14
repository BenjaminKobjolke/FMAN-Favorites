"""Tests for Save Layout's offer to overwrite the last opened or saved layout."""

import unittest

from test_layouts import LayoutsTestBase, _directory_pane


class SaveLayoutChoiceTests(LayoutsTestBase):
    def setUp(self):
        super().setUp()
        from favorites import layout_commands
        self.commands = layout_commands

    def _save_command(self):
        panes = [_directory_pane('/new')]
        command = self.commands.SaveLayout()
        command.pane = panes[0]
        command.pane.window = self._window(panes)
        return command

    def test_save_layout_remembers_the_name_it_saved(self):
        self.fman.show_prompt.return_value = ('Work', True)

        self._save_command()()

        self.assertEqual('Work', self.settings['last_layout'])
        self.fman.show_quicksearch.assert_not_called()

    def test_save_layout_offers_overwriting_the_last_layout(self):
        self.layouts = {'Work': {'panes': ['/old'], 'focus': 0}}
        self.settings['last_layout'] = 'Work'
        self.fman.show_quicksearch.return_value = ('', 'overwrite')
        command = self._save_command()

        command()

        items = list(self.fman.show_quicksearch.call_args.args[0](''))
        self.assertEqual(['Overwrite existing: Work', 'Create new layout'],
                         [item.title for item in items])
        self.fman.show_prompt.assert_not_called()
        self.assertEqual(['/new'], self.layouts['Work']['panes'])

    def test_save_layout_can_still_create_a_new_layout(self):
        self.layouts = {'Work': {'panes': ['/old'], 'focus': 0}}
        self.settings['last_layout'] = 'Work'
        self.fman.show_quicksearch.return_value = ('', 'new')
        self.fman.show_prompt.return_value = ('Other', True)

        self._save_command()()

        self.assertEqual(['/old'], self.layouts['Work']['panes'])
        self.assertEqual(['/new'], self.layouts['Other']['panes'])
        self.assertEqual('Other', self.settings['last_layout'])

    def test_save_layout_choice_cancelled_saves_nothing(self):
        self.layouts = {'Work': {'panes': ['/old'], 'focus': 0}}
        self.settings['last_layout'] = 'Work'
        self.fman.show_quicksearch.return_value = None

        self._save_command()()

        self.fman.show_prompt.assert_not_called()
        self.assertEqual({'Work': {'panes': ['/old'], 'focus': 0}}, self.layouts)
        self.assertEqual([], self.saved)

    def test_save_layout_prompts_when_last_layout_was_deleted(self):
        self.settings['last_layout'] = 'Gone'
        self.fman.show_prompt.return_value = ('Work', True)

        self._save_command()()

        self.fman.show_quicksearch.assert_not_called()
        self.assertIn('Work', self.layouts)

    def test_apply_layout_remembers_name_but_not_home(self):
        self.layouts = {'One': {'panes': ['/folder'], 'focus': 0}}

        self.commands.apply_layout(self._window([_directory_pane()]), 'One')
        self.assertEqual('One', self.settings['last_layout'])

        self.commands.apply_layout(
            self._window([_directory_pane(), _directory_pane()]), 'Home')
        self.assertEqual('One', self.settings['last_layout'])


if __name__ == '__main__':
    unittest.main()
