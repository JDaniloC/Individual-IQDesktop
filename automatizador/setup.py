from cx_Freeze import setup, Executable
import sys

# Run this script with: python setup.py build

build_exe_options = {
    "packages": [], 
    "excludes": [],
    "include_files": [
        "./assets", "./config"
    ],
    "include_msvcr": True
}

base = None
if sys.platform == "win32":
    base = "Win32GUI"

setup(  
    name = "Em Trader Bot",
    version = "5.5",
    description = "Automatizador de entradas na IQ Option",
    options = {
        "build_exe": build_exe_options
    },
    executables = [Executable(
        "bot.py", base=base, 
        icon = "assets/icone.ico"
    )]
)
