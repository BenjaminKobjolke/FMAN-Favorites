"""Expose commands and listeners that fman registers from this package."""

try:
    from .favorite_commands import (
        GoToFavorite,
        CopyToFavorite,
        MoveToFavorite,
        RemoveFavoriteDirectory,
        SetFavoriteDirectory,
    )
    from .ftp_support import ToggleFtpInFavorites
    from .favorites_panel import OpenFavoritesPanelEntry, ShowFavoritesPanel
    from .hot_dirs import (
        ClearHotdirs,
        GoToHotDir,
        ListAllHotdirs,
        SetHotDir,
    )
    from .layout_commands import DeleteLayout, OpenLayout, SaveLayout
    from .pop_dir import PopDir, PopdirectoryListener
    from .shortener_commands import RemoveShortenerDirectory, SetShortenDirectory
except ModuleNotFoundError as error:
    if error.name not in {"core", "fman"}:
        raise
    # fman's core runtime is only available inside fman; unittest discovery
    # imports this package while looking for tests outside that runtime.
    __all__ = []
else:
    __all__ = [
        "OpenLayout",
        "ToggleFtpInFavorites",
        "GoToFavorite",
        "CopyToFavorite",
        "MoveToFavorite",
        "DeleteLayout",
        "RemoveFavoriteDirectory",
        "RemoveShortenerDirectory",
        "SaveLayout",
        "SetFavoriteDirectory",
        "SetShortenDirectory",
        "SetHotDir",
        "GoToHotDir",
        "PopdirectoryListener",
        "PopDir",
        "ListAllHotdirs",
        "ClearHotdirs",
        "ShowFavoritesPanel",
        "OpenFavoritesPanelEntry",
    ]
