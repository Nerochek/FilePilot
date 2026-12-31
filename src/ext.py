import os


def get_file_type(name):
    if os.path.isdir(os.getcwd() + "/" + name):
        return "Directory"
    extension = os.path.splitext(name)[1]
    if extension == "":
        return "Unknown file"
    return extension.upper()[1:] + " file"
