import ttkbootstrap as ttk

file_names = []
file_path = ""  # path of main.py
last_directory = ""
selected_item = ""  # focused item on Treeview
src = ""  # temp path for copying
theme = ""  # current theme
theme_mode = "" # light or dark
icons = {}  # icon name -> loaded image
curr_drive = ""
available_drives = []
font_size = "10"  # default is 10
items: ttk.Treeview  # holds treeview items
cwd_label: ttk.Label
footer: ttk.Label
