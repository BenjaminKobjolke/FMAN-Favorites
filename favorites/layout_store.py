"""Saved pane layouts, kept in a JSON settings file.

fman's Settings Sync can carry that file between machines.
"""

import os
from dataclasses import dataclass
from typing import Any

import fman

from .paths import FAVORITEPAIRS

LAYOUTS_FILE = 'Favorites Layouts.json'
SETTINGS_FILE = 'Favorites Settings.json'
LAST_LAYOUT_KEY = 'last_layout'
HOME_LAYOUT_NAME = 'Home'


@dataclass(frozen=True)
class Layout:
    """Pane folders from left to right and the index of the focused pane."""
    panes: list[str]
    focus: int = 0
    tabs: list[list[str]] | None = None
    active_tabs: list[int] | None = None
    tab_names: list[list[str | None]] | None = None

    def to_json(self) -> dict[str, Any]:
        value: dict[str, Any] = {'panes': list(self.panes), 'focus': self.focus}
        if self.tabs is not None:
            value['tabs'] = self.tabs
            value['active_tabs'] = self.active_tabs
            if self.tab_names is not None:
                value['tab_names'] = self.tab_names
        return value


HOME_LAYOUT = Layout(['~', '~'])


def _parse_layout(value: Any) -> Layout | None:
    """Return the stored entry as a Layout, or None when synced data is malformed."""
    if not isinstance(value, dict):
        return None
    panes = value.get('panes')
    if not isinstance(panes, list) or not panes or \
            not all(isinstance(path, str) for path in panes):
        return None
    focus = value.get('focus', 0)
    if not isinstance(focus, int) or not 0 <= focus < len(panes):
        focus = 0
    tabs = value.get('tabs')
    active_tabs = value.get('active_tabs')
    if not isinstance(tabs, list) or not isinstance(active_tabs, list) or \
            len(tabs) != len(panes) or len(active_tabs) != len(panes) or \
            not all(isinstance(tab, list) and tab and
                    all(isinstance(path, str) for path in tab) for tab in tabs) or \
            not all(isinstance(index, int) and not isinstance(index, bool) and
                    0 <= index < len(tab)
                    for tab, index in zip(tabs, active_tabs)):
        tabs = None
        active_tabs = None
    tab_names = value.get('tab_names')
    if tab_names is not None and (
            tabs is None or not isinstance(tab_names, list) or
            len(tab_names) != len(panes) or
            not all(isinstance(names, list) and len(names) == len(tab) and
                    all(name is None or isinstance(name, str) for name in names)
                    for names, tab in zip(tab_names, tabs or []))):
        tab_names = None
    return Layout(list(panes), focus, tabs, active_tabs, tab_names)


def _migrated_pairs() -> dict[str, Any]:
    """Turn the legacy `name|left|right` pairs into two-pane layouts."""
    layouts: dict[str, Any] = {}
    if os.path.isfile(FAVORITEPAIRS):
        with open(FAVORITEPAIRS, 'r') as file:
            for line in file:
                parts = line.strip().split('|')
                if len(parts) >= 3:
                    layouts[parts[0]] = Layout(parts[1:3]).to_json()
    return layouts


def _stored() -> dict[str, Any]:
    raw = fman.load_json(LAYOUTS_FILE, default=None)
    if raw is None:
        # The pairs file stays untouched because an Alfred workflow still reads it.
        raw = _migrated_pairs()
        fman.save_json(LAYOUTS_FILE, raw)
    return dict(raw) if isinstance(raw, dict) else {}


def load_layouts() -> dict[str, Layout]:
    """Return the valid stored layouts by name, migrating old pairs on first use."""
    layouts = {}
    for name, value in _stored().items():
        layout = _parse_layout(value)
        if layout is not None:
            layouts[name] = layout
    return layouts


def layout_names() -> list[str]:
    """Return the built-in Home layout followed by the stored layout names."""
    return [HOME_LAYOUT_NAME] + list(load_layouts())


def find_layout(name: str) -> Layout | None:
    """Return the named layout, Home included, or None when it is unknown."""
    if name == HOME_LAYOUT_NAME:
        return HOME_LAYOUT
    return load_layouts().get(name)


def save_layout(name: str, layout: Layout) -> None:
    """Store the layout under its name, replacing an older one."""
    stored = _stored()
    stored[name] = layout.to_json()
    fman.save_json(LAYOUTS_FILE, stored)


def remember_last_layout(name: str) -> None:
    """Store the layout last opened or saved, so Save Layout can offer it."""
    settings = fman.load_json(SETTINGS_FILE, default={}, save_on_quit=True)
    settings[LAST_LAYOUT_KEY] = name
    fman.save_json(SETTINGS_FILE)


def last_layout_name() -> str | None:
    """Return the remembered layout name while that layout is still stored."""
    name = fman.load_json(SETTINGS_FILE, default={}).get(LAST_LAYOUT_KEY)
    # Home is built in: find_layout ignores a stored copy, so overwriting it is useless.
    if not isinstance(name, str) or name == HOME_LAYOUT_NAME or \
            name not in load_layouts():
        return None
    return name


def delete_layout(name: str) -> None:
    """Remove the named layout when it is stored."""
    stored = _stored()
    if stored.pop(name, None) is not None:
        fman.save_json(LAYOUTS_FILE, stored)
