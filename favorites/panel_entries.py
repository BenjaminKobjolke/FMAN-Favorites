"""Build the typed, Qt-free sections shown by the favorites panel."""

from dataclasses import dataclass
from enum import Enum

from .favorite_commands import favorite_items
from .layout_store import layout_names
from .pop_dir import recent_dirs


class EntryKind(str, Enum):
    FAVORITE = 'favorite'
    LAYOUT = 'layout'
    HISTORY = 'history'


@dataclass(frozen=True)
class PanelEntry:
    kind: EntryKind
    label: str
    value: str


@dataclass(frozen=True)
class PanelSection:
    title: str
    entries: tuple[PanelEntry, ...]


FAVORITES_SECTION = 'Favorites'
LAYOUTS_SECTION = 'Layouts'
HISTORY_SECTION = 'History'


def build_panel_sections() -> list[PanelSection]:
    """Return favorite, layout, and recent-directory sections in display order."""
    favorites = tuple(
        PanelEntry(EntryKind.FAVORITE, name, name)
        for name in favorite_items())
    layouts = tuple(
        PanelEntry(EntryKind.LAYOUT, name, name)
        for name in layout_names())
    history = tuple(
        PanelEntry(EntryKind.HISTORY, path, path)
        for path in recent_dirs())
    return [
        PanelSection(FAVORITES_SECTION, favorites),
        PanelSection(LAYOUTS_SECTION, layouts),
        PanelSection(HISTORY_SECTION, history),
    ]
