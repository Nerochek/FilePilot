import os

def extensions(file_types, file_names, i):
    split = os.path.splitext(file_names[i])  # split file extension
    path = os.getcwd() + "/" + file_names[i]
    ext = split[1]

    if os.path.isdir(path):
        file_types[i] = "Directory"
    else:
        if ext == "":
            file_types[i] = "Unknown file"
        else:
            file_types[i] = ext.upper()[1:] + " file"
