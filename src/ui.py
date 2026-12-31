import ttkbootstrap as ttk
import tkinter as tk
from datetime import datetime
from state import state
import psutil
import func
import ext
import os
import constants

from functools import partial
from ttkbootstrap.dialogs import Messagebox, Querybox
from ttkbootstrap.widgets import ToolTip


def create_window():
    root = ttk.Window(themename=state.theme)
    root.title("FilePilot")
    root.geometry("1280x720")
    root.resizable(True, True)
    root.iconphoto(False, tk.PhotoImage(file=state.file_path + "light/app.png"))
    return root


def refresh(query_names):
    # Refresh Header
    state.cwd_label.config(text=" " + os.getcwd().replace('\\', "  >  "), font=("TkDefaultFont", state.font_size, "bold"))
    # --Refresh Header

    # Refresh Browse
    file_sizes_sum = 0
    if query_names:  # if user gave query and pressed enter
        state.file_names = query_names
    else:
        state.file_names = os.listdir(os.getcwd())
    file_types = [""] * len(state.file_names)
    file_sizes = [""] * len(state.file_names)
    file_date_modified = []
    for i in state.items.get_children():  # delete data from previous directory
        state.items.delete(i)
    for i in range(len(state.file_names)):
        try:
            # modification time of file
            file_date_modified.append(
                datetime.fromtimestamp(os.path.getmtime(state.file_names[i])).strftime(
                    constants.DATE_FORMAT
                )
            )
            # size of file
            file_sizes[i] = str(
                round(os.stat(state.file_names[i]).st_size / constants.BYTES_IN_KB)
            )  # str->round->size of file in KB
            file_sizes_sum += int(file_sizes[i])
            file_sizes[i] = str(round(os.stat(state.file_names[i]).st_size / constants.BYTES_IN_KB)) + " KB"
            # check file type
            ext.extensions(file_types, state.file_names, i)

            # insert
            if file_types[i] == "Directory":
                state.items.insert(
                    parent="",
                    index=i,
                    values=(state.file_names[i], file_date_modified[i], file_types[i], ""),
                    image=state.icons["Folder-icon"],
                )
            else:
                state.items.insert(
                    parent="",
                    index=i,
                    values=(
                        state.file_names[i],
                        file_date_modified[i],
                        file_types[i],
                        file_sizes[i],
                    ),
                    image=state.icons["File-icon"],
                )
        except (OSError, ValueError, IndexError) as e:
            print(e)
    # --Refresh Browse

    # Draw browse
    state.items.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    # --Draw browse

    # Refresh Footer
    state.footer.config(
        text=" "
        + str(len(state.file_names))
        + " items | "
        + str(round(file_sizes_sum / constants.KB_IN_MB, 1))
        + " MB Total"
    )
    state.footer.pack(fill=tk.BOTH)
    # --Refresh Footer


def load_icons():
    folder = state.file_path + state.theme_mode + "/"
    for name in constants.ICON_NAMES:
        state.icons[name] = tk.PhotoImage(file=folder + name + ".png")


def create_browser(window):
    browse_frame = ttk.Frame(window)
    scroll = ttk.Scrollbar(browse_frame, orient="vertical")
    state.items = ttk.Treeview(
        browse_frame,
        columns=("Name", "Date modified", "Type", "Size"),
        yscrollcommand=scroll.set,
        height=15,
        style="Custom.Treeview",
    )
    scroll.config(command=state.items.yview)  # scroll with mouse drag
    scroll.pack(side=tk.RIGHT, fill=tk.BOTH)
    return browse_frame


def create_footer(window):
    footer_frame = ttk.Frame(window)
    state.footer = ttk.Label(footer_frame)
    grip = ttk.Sizegrip(footer_frame, bootstyle=state.theme_mode)
    grip.pack(side=tk.RIGHT, fill=tk.BOTH, padx=2, pady=2)
    return footer_frame


def create_header(window):
    header_frame = ttk.Frame()
    state.cwd_label = ttk.Label(
        header_frame,
        text=" " + os.getcwd(),
        relief="flat",
    )
    search_entry = ttk.Entry(header_frame, width=30, font=("TkDefaultFont", state.font_size))
    search_entry.insert(0, constants.SEARCH_PLACEHOLDER)
    search_entry.bind("<Button-1>", partial(func.click, search_entry))
    search_entry.bind("<FocusOut>", partial(func.focus_out, search_entry, window))
    back_button = ttk.Button(
        header_frame,
        image=state.icons["back"],
        command=func.go_back,
        bootstyle=state.theme_mode,
    )
    forward_button = ttk.Button(
        header_frame,
        image=state.icons["front"],
        command=func.go_forward,
        bootstyle=state.theme_mode,
    )
    refresh_button = ttk.Button(
        header_frame,
        command=partial(refresh, []),
        image=state.icons["reload"],
        bootstyle=state.theme_mode,
    )

    # tooltips for buttons
    ToolTip(back_button, text="Back", bootstyle=("default", "inverse"))
    ToolTip(forward_button, text="Forward", bootstyle=("default", "inverse"))
    ToolTip(refresh_button, text="Refresh", bootstyle=("default", "inverse"))

    back_button.pack(side=tk.LEFT, padx=5, pady=10, fill=tk.BOTH)
    forward_button.pack(side=tk.LEFT, padx=5, pady=10, fill=tk.BOTH)
    state.cwd_label.pack(side=tk.LEFT, padx=5, pady=10, fill=tk.BOTH, expand=True)
    refresh_button.pack(side=tk.LEFT, padx=1, pady=10, fill=tk.BOTH)
    search_entry.pack(side=tk.LEFT, padx=5, pady=10, fill=tk.BOTH)

    search_entry.bind(
        "<Return>",
        partial(func.search, search_entry),
    )  # on enter press, run search
    return header_frame


def create_menu(parent):
    return ttk.Menu(parent, tearoff=False, font=("TkDefaultFont", state.font_size))


def create_context_menu(window):
    menu = create_menu(window)
    menu.add_command(
        label="Open",
        image=state.icons["app"],
        compound="left",
        command=func.on_double_click,
    )
    menu.add_separator()
    menu.add_command(
        label="New file", image=state.icons["File-icon"], compound="left", command=new_file_popup
    )
    menu.add_command(
        label="New directory", image=state.icons["Folder-icon"], compound="left", command=new_dir_popup
    )
    menu.add_separator()
    menu.add_command(
        label="Copy",
        image=state.icons["copy"],
        compound="left",
        command=func.copy,
    )
    menu.add_command(
        label="Paste", image=state.icons["paste"], compound="left", command=func.paste
    )
    menu.add_command(
        label="Delete",
        image=state.icons["delete"],
        compound="left",
        command=del_file_popup,
    )
    menu.add_command(
        label="Rename",
        image=state.icons["rename"],
        compound="left",
        command=rename_popup,
    )
    menu.add_separator()
    menu.add_command(
        label="Refresh",
        image=state.icons["reload"],
        compound="left",
        command=partial(refresh, []),
    )
    return menu


def configure_styles(style):
    style.configure(".", font=("TkDefaultFont", state.font_size))  # set font size
    style.configure("Treeview", rowheight=constants.DEFAULT_ROW_HEIGHT)  # customize treeview
    style.configure(
        "Treeview.Heading", font=("TkDefaultFont", str(int(state.font_size) + 1), "bold")
    )
    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])  # remove borders


def configure_table(context_menu):
    state.items.column("#0", width=40, stretch=tk.NO)
    state.items.column("Name", anchor=tk.W, width=150, minwidth=120)
    state.items.column("Date modified", anchor=tk.CENTER, width=200, minwidth=120)
    state.items.column("Size", anchor=tk.CENTER, width=80, minwidth=60)
    state.items.column("Type", anchor=tk.CENTER, width=120, minwidth=60)
    state.items.heading(
        "Name",
        text="Name",
        anchor=tk.CENTER,
        command=partial(func.sort_col, "Name", False),
    )
    state.items.heading(
        "Date modified",
        text="Date modified",
        anchor=tk.CENTER,
        command=partial(func.sort_col, "Date modified", False),
    )
    state.items.heading(
        "Type",
        text="Type",
        anchor=tk.CENTER,
        command=partial(func.sort_col, "Type", False),
    )
    state.items.heading(
        "Size",
        text="Size",
        anchor=tk.CENTER,
        command=partial(func.sort_col, "Size", False),
    )
    state.items.bind(
        "<Double-1>",
        func.on_double_click,
    )  # command on double click
    state.items.bind("<ButtonRelease-1>", func.select_item)
    state.items.bind("<Button-3>", partial(func.on_right_click, context_menu))  # command on right click
    state.items.bind("<Up>", func.up_key)  # bind up arrow key
    state.items.bind("<Down>", func.down_key)  # bind down arrow key


def create_file_menu(bar, window):
    menu = create_menu(bar)
    menu.add_command(
        label="Open",
        image=state.icons["app"],
        compound="left",
        command=func.on_double_click,
    )
    menu.add_command(
        label="New file",
        image=state.icons["File-icon"],
        compound="left",
        command=new_file_popup,
    )
    menu.add_command(
        label="New directory", image=state.icons["Folder-icon"], compound="left", command=new_dir_popup
    )
    menu.add_separator()
    menu.add_command(
        label="Copy Selected",
        image=state.icons["copy"],
        compound="left",
        command=func.copy,
    )
    menu.add_command(
        label="Paste Selected", image=state.icons["paste"], compound="left", command=func.paste
    )
    menu.add_command(
        label="Delete selected",
        image=state.icons["delete"],
        compound="left",
        command=del_file_popup,
    )
    menu.add_command(
        label="Rename selected",
        image=state.icons["rename"],
        compound="left",
        command=rename_popup,
    )
    menu.add_separator()
    menu.add_command(
        label="Exit",
        image=state.icons["exit"],
        compound="left",
        command=window.destroy,
    )
    return menu


def create_drives_menu(bar):
    menu = create_menu(bar)
    for drive in state.available_drives:
        menu.add_command(
            label=drive,
            image=state.icons["drive"],
            compound="left",
            command=partial(func.cd_drive, drive, []),
        )
    return menu


def create_system_menu(bar, window):
    menu = create_menu(bar)
    menu.add_command(
        label="Drives",
        image=state.icons["pie"],
        compound="left",
        command=partial(drive_stats, window),
    )
    menu.add_command(
        label="CPU", image=state.icons["cpu"], compound="left", command=cpu_stats
    )
    menu.add_command(
        label="Memory", image=state.icons["memory"], compound="left", command=memory_stats
    )
    menu.add_command(
        label="Network", image=state.icons["network"], compound="left", command=network_stats
    )
    menu.add_command(
        label="Processes",
        image=state.icons["process"],
        compound="left",
        command=partial(processes_win, window),
    )
    return menu


def create_themes_menu(bar):
    menu = create_menu(bar)
    menu.add_command(label="Darkly", command=partial(func.write_theme, constants.DARKLY))
    menu.add_command(label="Solar Dark", command=partial(func.write_theme, constants.SOLAR))
    menu.add_command(
        label="Superhero Dark", command=partial(func.write_theme, constants.SUPERHERO)
    )
    menu.add_command(label="Cyborg Dark", command=partial(func.write_theme, constants.CYBORG))
    menu.add_command(label="Vapor Dark", command=partial(func.write_theme, constants.VAPOR))
    menu.add_separator()
    menu.add_command(label="Litera Light", command=partial(func.write_theme, constants.LITERA))
    menu.add_command(label="Minty Light", command=partial(func.write_theme, constants.MINTY))
    menu.add_command(label="Morph Light", command=partial(func.write_theme, constants.MORPH))
    menu.add_command(label="Yeti Light", command=partial(func.write_theme, constants.YETI))
    return menu


def create_font_menu(bar):
    menu = create_menu(bar)
    menu.add_command(label="14", command=partial(change_font_popup, 14))
    menu.add_command(label="12", command=partial(change_font_popup, 12))
    menu.add_command(label="11", command=partial(change_font_popup, 11))
    menu.add_command(
        label="10 - default", command=partial(change_font_popup, 10)
    )
    menu.add_command(label="9", command=partial(change_font_popup, 9))
    menu.add_command(label="8", command=partial(change_font_popup, 8))
    menu.add_command(label="7", command=partial(change_font_popup, 7))
    return menu


def create_scale_menu(bar, style):
    menu = create_menu(bar)
    menu.add_command(label="150%", command=partial(func.change_scale, 1.5, style))
    menu.add_command(label="125%", command=partial(func.change_scale, 1.25, style))
    menu.add_command(label="100%", command=partial(func.change_scale, 1.0, style))
    menu.add_command(label="75%", command=partial(func.change_scale, 0.75, style))
    menu.add_command(label="50%", command=partial(func.change_scale, 0.5, style))
    return menu


def create_preferences_menu(bar, style):
    themes_menu = create_themes_menu(bar)
    font_menu = create_font_menu(bar)
    scale_menu = create_scale_menu(bar, style)

    menu = create_menu(bar)
    menu.add_cascade(
        label="Themes", image=state.icons["themes"], compound="left", menu=themes_menu
    )
    menu.add_cascade(
        label="Scale", image=state.icons["scale"], compound="left", menu=scale_menu
    )
    menu.add_cascade(
        label="Font size", image=state.icons["font"], compound="left", menu=font_menu
    )
    return menu


def create_help_menu(bar):
    menu = create_menu(bar)
    menu.add_command(
        label="Keybinds", image=state.icons["info"], compound="left", command=keybinds
    )
    return menu


def create_about_menu(bar):
    menu = create_menu(bar)
    menu.add_command(
        label="About FilePilot", command=about_popup, image=state.icons["info"], compound="left"
    )
    return menu


def create_menu_bar(window, style):
    bar = ttk.Menu(window, font=("TkDefaultFont", state.font_size))
    window.config(menu=bar)

    file_menu = create_file_menu(bar, window)
    drives_menu = create_drives_menu(bar)
    system_menu = create_system_menu(bar, window)
    preferences_menu = create_preferences_menu(bar, style)
    help_menu = create_help_menu(bar)
    about_menu = create_about_menu(bar)

    bar.add_cascade(label="File", menu=file_menu, underline=0)
    bar.add_cascade(label="Drives", menu=drives_menu, underline=0)
    bar.add_cascade(label="System", menu=system_menu, underline=0)
    bar.add_cascade(label="Preferences", menu=preferences_menu, underline=0)
    bar.add_cascade(label="Help", menu=help_menu, underline=0)
    bar.add_cascade(label="About", menu=about_menu, underline=0)


def bind_keys(window):
    window.bind("<F5>", wrap_refresh)
    window.bind("<Delete>", wrap_del)
    window.bind("<Control-c>", wrap_copy)
    window.bind("<Control-v>", wrap_paste)
    window.bind("<Control-Shift-N>", wrap_new_dir)


def create_widgets(window):
    style = ttk.Style()
    load_icons()

    browse_frame = create_browser(window)
    footer_frame = create_footer(window)
    header_frame = create_header(window)
    context_menu = create_context_menu(window)
    configure_styles(style)  # must follow create_header: affects search field width
    configure_table(context_menu)
    create_menu_bar(window, style)

    header_frame.pack(fill=tk.X)
    browse_frame.pack(fill=tk.BOTH, expand=True)
    footer_frame.pack(side=tk.BOTTOM, fill=tk.BOTH)

    bind_keys(window)


# func wrappers
def wrap_refresh(event):  # wrapper for F5 bind
    refresh([])


def wrap_new_dir(event):
    new_dir_popup()


def wrap_copy(event):  # wrapper for ctrl+c keybinds
    func.copy()


def wrap_paste(event):  # wrapper for ctrl+v keybinds
    func.paste()


def wrap_del(event):  # wrapper for delete keybind
    del_file_popup()


# popups
def warning_popup():
    Messagebox.show_info(
        message="Please restart the application to apply changes.", title="Info"
    )


def change_font_popup(size):
    warning_popup()
    func.change_font_size(size)


def keybinds():
    Messagebox.ok(
        message="Copy - <Control + C>\nPaste - <Control + V>\nDelete - <Del>\n"
        + "New Directory - <Control + Shift + N>\nRefresh - <F5>\n"
        + "Select up - <Arrow key up>\nSelect down - <Arrow key down>",
        title="Info",
    )


def about_popup():  # popup window
    Messagebox.ok(
        message="FilePilot\nMade by: Chris Tsouchlakis\nVersion 0.6.0\nMIT License",
        title="About",
    )


def new_file_popup():
    name = Querybox.get_string(prompt="Name: ", title="New file")
    if name is None:
        name = ""
    if name != "":
        try:
            f = open(os.getcwd() + "/" + name, "x")
            f.close()
            refresh([])
        except OSError as e:
            print(e)


def new_dir_popup():
    name = Querybox.get_string(prompt="Name: ", title="New directory")
    if name is None:
        name = ""
    if name != "":
        try:
            os.mkdir(os.getcwd() + "/" + name)
            refresh([])
        except OSError as e:
            print(e)


def rename_popup():
    if state.items.focus() != "":
        try:
            name = Querybox.get_string(prompt="Name: ", title="Rename")
            old = os.getcwd() + "/" + state.selected_item
            if name is None:
                name = ""
            os.rename(old, name)
            refresh([])
        except (OSError, TypeError) as e:
            print(e)
    else:
        Messagebox.show_info(
            message="There is no selected file or directory.", title="Info"
        )


def paste_popup(t1):
    top = ttk.Toplevel(title="Progress")
    top.geometry("250x50")
    top.resizable(False, False)

    gauge = ttk.Floodgauge(
        top, bootstyle="success", mode="indeterminate", text="Copying files.."
    )
    gauge.pack(fill=tk.BOTH, expand=tk.YES)
    gauge.start()
    t1.join()
    refresh([])
    top.destroy()


def del_file_popup():
    if state.items.focus() != "":  # if there is a focused item
        answer = Messagebox.yesno(
            message="Are you sure?\nThis file/directory will be deleted permanently.",
            alert=True,
        )
        if answer == "Yes":
            func.del_file()
            refresh([])
        else:
            return
    else:
        Messagebox.show_info(
            message="There is no selected file or directory.", title="Info"
        )


# System menu
def drive_stats(window):
    top = ttk.Toplevel(window)
    top.resizable(False, False)
    top.iconphoto(False, state.icons["info"])
    top.title("Drives")

    meters = []
    for drive in state.available_drives:
        meters.append(
            ttk.Meter(
                top,
                bootstyle="default",
                metersize=180,
                meterthickness=15,
                stripethickness=2,
                padding=5,
                metertype="full",
                subtext="GB Used",
                textright="/ "
                + str(
                    round(psutil.disk_usage(drive).total / constants.BYTES_IN_GB)
                ),  # converts bytes to GB
                textleft=drive,
                interactive=False,
                amounttotal=round(
                    psutil.disk_usage(drive).total / constants.BYTES_IN_GB
                ),  # converts bytes to GB
                amountused=round(
                    psutil.disk_usage(drive).used / constants.BYTES_IN_GB
                ),  # converts bytes to GB
            )
        )
    top.geometry(str(len(meters) * 200) + "x200")  # Add 200px width for every drive
    for meter in meters:
        meter.pack(side=tk.LEFT, expand=True, fill=tk.X)


def cpu_stats():
    cpu_count_log = psutil.cpu_count()
    cpu_count = psutil.cpu_count(logical=False)
    cpu_per = psutil.cpu_percent()
    cpu_freq = round(psutil.cpu_freq().current / 1000, 2)
    Messagebox.ok(
        message="Usage: "
        + str(cpu_per)
        + "%"
        + "\nLogical Processors: "
        + str(cpu_count)
        + "\nCores: "
        + str(cpu_count_log)
        + "\nFrequency: "
        + str(cpu_freq)
        + " GHz",
        title="CPU",
    )


def memory_stats():
    memory_per = psutil.virtual_memory().percent
    memory_total = round(psutil.virtual_memory().total / constants.BYTES_IN_GB, 2)
    memory_used = round(psutil.virtual_memory().used / constants.BYTES_IN_GB, 2)
    memory_avail = round(psutil.virtual_memory().available / constants.BYTES_IN_GB, 2)
    Messagebox.ok(
        message="Usage: "
        + str(memory_per)
        + "%"
        + "\nTotal: "
        + str(memory_total)
        + " GB"
        + "\nUsed: "
        + str(memory_used)
        + " GB"
        + "\nAvailable: "
        + str(memory_avail)
        + " GB",
        title="Memory",
    )


def network_stats():
    net = psutil.net_io_counters(pernic=True)
    mes = ""
    for key, value in net.items():
        mes += (
            str(key)
            + ":\n"
            + "Sent: "
            + str(round(value.bytes_sent / constants.BYTES_IN_GB, 2))
            + " GB\n"
            + "Received: "
            + str(round(value.bytes_recv / constants.BYTES_IN_GB, 2))
            + " GB\n\n"
        )
    Messagebox.ok(message=mes, title="Network")


def processes_win(window):
    top = ttk.Toplevel(window)
    top.geometry("1024x600")
    top.resizable(True, True)
    top.iconphoto(False, state.icons["process"])
    top.title("Processes")
    scroll = ttk.Scrollbar(top, orient="vertical")

    processes_list = []
    for i in psutil.pids():
        p = psutil.Process(i)
        processes_list.append(
            (p.name(), p.pid, p.status(), str(round(p.memory_info().rss / constants.BYTES_IN_KB)) + "KB")
        )

    processes = ttk.Treeview(
        top,
        columns=("Name", "PID", "Status", "Memory"),
        yscrollcommand=scroll.set,
        style="Custom.Treeview",
    )
    for p in processes_list:
        processes.insert(parent="", index=0, values=p)
    processes.heading("Name", text="Name", anchor="w")
    processes.heading("PID", text="PID", anchor="w")
    processes.heading("Status", text="Status", anchor="w")
    processes.heading("Memory", text="Memory", anchor="w")
    scroll.config(command=processes.yview)
    scroll.pack(side=tk.RIGHT, fill=tk.BOTH)
    processes.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
