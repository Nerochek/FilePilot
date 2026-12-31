from dataclasses import dataclass, field

import ttkbootstrap as ttk


@dataclass(slots=True)
class AppState:
    """Data shared by the whole program while it is running."""

    file_names: list = field(default_factory=list)
    file_path: str = ""  # path of the icons folder
    last_directory: str = ""
    selected_item: str = ""  # focused item on Treeview
    src: str = ""  # temp path for copying
    theme: str = ""  # current theme
    theme_mode: str = ""  # light or dark
    icons: dict = field(default_factory=dict)  # icon name -> loaded image
    curr_drive: str = ""
    available_drives: list = field(default_factory=list)
    font_size: str = "10"  # default is 10
    items: ttk.Treeview | None = None  # holds treeview items
    cwd_label: ttk.Label | None = None
    footer: ttk.Label | None = None


state = AppState()
