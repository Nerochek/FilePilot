import os
import shutil
import state
import threading
import subprocess
import string
import constants
from datetime import datetime

from functools import partial
from sys import platform
import ui


def check_platform():
    if platform == "win32":
        state.available_drives = [
            letter + ":" for letter in string.ascii_uppercase if os.path.exists(letter + ":")
        ]
        state.curr_drive = state.available_drives[0]  # current selected drive
    elif platform == "linux":
        state.available_drives = "/"
        state.curr_drive = state.available_drives


def read_theme():
    with open(state.file_path + "../res/theme.txt") as f:  # closes file automatically
        state.theme = f.readline()
        if (state.theme == state.literaL or state.theme == state.mintyL 
            or state.theme == state.morphL or state.theme == state.yetiL):
            state.theme_mode = "light"
        else:
            state.theme_mode = "dark"
    if state.theme == "":  # if theme.txt is empty, set default theme
        state.theme = state.literaL
        state.theme_mode = "light"


def read_font():
    with open(state.file_path + "../res/font.txt") as f:  # closes file automatically
        state.font_size = f.readline()
    if state.font_size == "":  # if font.txt is empty, set default font
        state.font_size = constants.DEFAULT_FONT_SIZE


def click(search_entry, event):
    if search_entry.get() == constants.SEARCH_PLACEHOLDER:
        search_entry.delete(0, "end")


def focus_out(search_entry, window, event):
    search_entry.delete(0, "end")
    search_entry.insert(0, constants.SEARCH_PLACEHOLDER)
    window.focus()


def go_back():
    state.last_directory = os.getcwd()
    os.chdir("../")
    ui.refresh([])


def go_forward():
    try:
        os.chdir(state.last_directory)
        ui.refresh([])
    except Exception as e:
        print(e)


def on_double_click(event=None):
    iid = state.items.focus()
    if iid == "":  # if double click on blank, don't do anything
        return
    for item in state.items.selection():
        temp_dictionary = state.items.item(item)
        temp_name = temp_dictionary["values"][0]  # get first value of dictionary
    try:
        new_path = os.getcwd() + "/" + temp_name
        if os.path.isdir(
            new_path
        ):  # if file is directory, open directory else open file
            os.chdir(new_path)
        else:
            if platform == "win32":
                os.startfile(new_path)
            elif platform == "linux":
                subprocess.Popen(["xdg-open", new_path])
        ui.refresh([])
    except Exception as e:
        print(e)
        new_path = new_path.replace(temp_name, "")
        os.chdir("../")


def on_right_click(m, event):
    select_item(event)
    try:
        m.tk_popup(event.x_root + 1, event.y_root + 1)
    finally:
        m.grab_release()


def search(search_entry, event):
    file_names = os.listdir()
    query = search_entry.get()  # get query from text box
    query = query.lower()
    query_names = []

    for name in file_names:
        if name.lower().find(query) != -1:  # if query in name
            query_names.append(name)
    ui.refresh(query_names)


def del_file():
    if os.path.isfile(os.getcwd() + "/" + state.selected_item):
        os.remove(os.getcwd() + "/" + state.selected_item)
    elif os.path.isdir(os.getcwd() + "/" + state.selected_item):
        shutil.rmtree(os.getcwd() + "/" + state.selected_item)


def copy():
    if state.items.focus() != "":  # if there is a focused item
        state.src = os.getcwd() + "/" + state.selected_item


def paste():
    dest = os.getcwd() + "/"
    if not os.path.isdir(state.src) and state.src != "": # if is file
        try:
            t1 = threading.Thread(
                target=shutil.copy2, args=(state.src, dest)
            )  # use threads so gui does not hang on large file copy
            t1.start()
            ui.paste_popup(t1)
        except Exception as e:
            print(e)
    elif os.path.isdir(state.src) and state.src != "": # if is directory
        try:
            new_dest_dir = os.path.join(dest, os.path.basename(state.src))
            os.makedirs(new_dest_dir)
            t1 = threading.Thread(  # use threads so gui does not hang on large directory copy
                target=shutil.copytree,
                args=(state.src, new_dest_dir, False, None, shutil.copy2, False, True),
            )
            t1.start()
            ui.paste_popup(t1)
        except Exception as e:
            print(e)


def up_key(event):
    iid = state.items.focus()
    iid = state.items.prev(iid)
    if iid:
        state.items.selection_set(iid)
        state.selected_item = state.items.item(iid)["values"][0]
        print(state.selected_item)


def down_key(event):
    iid = state.items.focus()
    iid = state.items.next(iid)
    if iid:
        state.items.selection_set(iid)
        state.selected_item = state.items.item(iid)["values"][0]
        print(state.selected_item)


def sort_col(col, reverse):
    l = [(state.items.set(k, col), k) for k in state.items.get_children("")]
    if col == "Name" or col == "Type":
        l.sort(reverse=reverse)
    elif col == "Date modified":
        l = sorted(l, key=sort_key_dates, reverse=reverse)
    elif col == "Size":
        l = sorted(l, key=sort_key_size, reverse=reverse)

    # rearrange items in sorted positions
    for index, (val, k) in enumerate(l):
        state.items.move(k, "", index)

    # reverse sort next time
    state.items.heading(col, command=partial(sort_col, col, not reverse))


def sort_key_dates(item):
    return datetime.strptime(item[0], constants.DATE_FORMAT)


def sort_key_size(item):
    num_size = item[0].split(" ")[0]
    if num_size != "":
        return int(num_size)
    else:
        return -1  # if it's a directory, give it negative size value, for sorting


def select_item(event):
    iid = state.items.identify_row(event.y)
    if iid:
        state.items.selection_set(iid)
        state.selected_item = state.items.item(iid)["values"][0]
        print(state.selected_item)
        state.items.focus(iid)  # Give focus to iid


def cd_drive(drive, query_names):
    state.cwd_label.config(text=" " + drive)
    state.curr_drive = drive
    state.file_names = os.listdir(state.curr_drive)
    os.chdir(state.curr_drive + "/")
    ui.refresh(query_names)


def write_theme(theme):
    with open(
        state.file_path + "../res/theme.txt", "w"
    ) as f:  # closes file automatically
        f.write(theme)
    ui.warning_popup()


def change_scale(multiplier, s):
    scale = round(multiplier * constants.DEFAULT_ROW_HEIGHT)
    s.configure("Treeview", rowheight=scale)


def change_font_size(size):
    with open(
        state.file_path + "../res/font.txt", "w"
    ) as f:  # closes file automatically
        f.write(str(size))
