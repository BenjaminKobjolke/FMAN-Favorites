"""Palette commands that save, open and delete named pane layouts."""

from typing import Any, Callable, Iterator

from fman import (
    DirectoryPaneCommand, QuicksearchItem, clear_status_message,
    show_prompt, show_quicksearch, show_status_message,
)
from fman.url import as_human_readable
from .layout_store import (
    HOME_LAYOUT_NAME, Layout, delete_layout, find_layout, last_layout_name,
    layout_names, load_layouts, remember_last_layout, save_layout,
)
from .matching import match_query
from .paths import expand_to_url, shortenDirPath

# Fixed values keep a layout named like an action from being mistaken for it.
_OVERWRITE = 'overwrite'
_CREATE_NEW = 'new'


def _directory_panes(window: Any) -> list[Any]:
    # Panes with a mounted widget (the Favorites panel) are not part of a layout.
    return [pane for pane in window.get_panes()
            if pane.get_mounted_widget() is None]


def _has_tab_api(pane: Any) -> bool:
    return hasattr(pane, 'get_tabs')


def _suggest(names: list[str], query: str) -> Iterator[Any]:
    for name in names:
        match = match_query(name, query)
        if match or not query:
            yield QuicksearchItem(name, highlight=match)


def _pick_layout(status: str, suggest: Callable[[str], Iterator[Any]]) -> str | None:
    show_status_message(status)
    try:
        result = show_quicksearch(suggest)
        return result[1] if result else None
    finally:
        clear_status_message()


def apply_layout(window: Any, name: str) -> None:
    """Match the window's directory panes to the named layout and focus its pane."""
    layout = find_layout(name)
    if layout is None:
        return
    panes = _directory_panes(window)
    while len(panes) < len(layout.panes):
        panes.append(window.add_pane())
    for pane in panes[len(layout.panes):]:
        window.remove_pane(pane)
    for index, (pane, path) in enumerate(zip(panes, layout.panes)):
        if hasattr(pane, 'set_tabs'):
            locations = layout.tabs[index] if layout.tabs is not None else [path]
            names = (layout.tab_names[index] if layout.tab_names is not None
                     else [None] * len(locations))
            active_index = (layout.active_tabs[index]
                            if layout.active_tabs is not None else 0)
            pane.set_tabs({
                'tabs': [expand_to_url(location) for location in locations],
                'tab_names': names,
                'active_tab': active_index,
            })
        else:
            pane.set_path(expand_to_url(path))
    panes[layout.focus].focus()
    if name != HOME_LAYOUT_NAME:
        remember_last_layout(name)


def _current_layout(current_pane: Any) -> Layout:
    """Describe the window's directory panes, their tabs and the focused pane."""
    panes = _directory_panes(current_pane.window)
    focus = panes.index(current_pane) if current_pane in panes else 0
    if panes and all(_has_tab_api(pane) for pane in panes):
        tabs = []
        active_tabs = []
        tab_names = []
        for pane in panes:
            settings = pane.get_tabs()
            locations = settings['tabs']
            tabs.append([shortenDirPath(as_human_readable(location))
                         for location in locations])
            tab_names.append(settings['tab_names'])
            active_tabs.append(settings['active_tab'])
        paths = [pane_tabs[active_index]
                 for pane_tabs, active_index in zip(tabs, active_tabs)]
        return Layout(paths, focus, tabs, active_tabs, tab_names)
    paths = [shortenDirPath(as_human_readable(pane.get_path())) for pane in panes]
    return Layout(paths, focus)


def _ask_new_name() -> str | None:
    name, checked = show_prompt('Name this layout:')
    name = (name or '').strip()
    return name if checked and name else None


def _choose_name(last: str) -> str | None:
    """Offer overwriting the last layout or naming a new one; None when cancelled."""
    items = [QuicksearchItem(_OVERWRITE, 'Overwrite existing: ' + last),
             QuicksearchItem(_CREATE_NEW, 'Create new layout')]
    choice = _pick_layout('Save Layout', lambda query: iter(items))
    if choice == _OVERWRITE:
        return last
    return _ask_new_name() if choice == _CREATE_NEW else None


class SaveLayout(DirectoryPaneCommand):
    """Save every directory pane's folder and the focused pane under a name."""

    def __call__(self) -> None:
        last = last_layout_name()
        name = _ask_new_name() if last is None else _choose_name(last)
        if name is None:
            return
        save_layout(name, _current_layout(self.pane))
        remember_last_layout(name)


class OpenLayout(DirectoryPaneCommand):
    """Pick a saved layout and open it."""

    def __call__(self) -> None:
        name = _pick_layout('Layout Selection', self._suggest_layout)
        if name is not None:
            apply_layout(self.pane.window, name)

    def _suggest_layout(self, query: str) -> Iterator[Any]:
        return _suggest(layout_names(), query)


class DeleteLayout(DirectoryPaneCommand):
    """Pick a saved layout and delete it."""

    def __call__(self) -> None:
        name = _pick_layout('Delete Layout', self._suggest_layout)
        if name is not None:
            delete_layout(name)

    def _suggest_layout(self, query: str) -> Iterator[Any]:
        return _suggest(list(load_layouts()), query)
