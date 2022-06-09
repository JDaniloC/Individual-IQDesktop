import PyInstaller.__main__ as pyi
import os

config_folder = '%s%s%s' % ("config", os.pathsep, "config")
web_folder_arg = '%s%s%s' % ("frontend", os.pathsep, "frontend")

needed_args = ['--hidden-import', 'bottle_websocket',
               '--hidden-import', 'talib.stream',
               '--add-data', web_folder_arg, "-F", 
               "--add-data", config_folder, "-w",
               "-i", "frontend/images/favicon.ico"]
full_args = ["main.py"] + needed_args

pyi.run(full_args)
