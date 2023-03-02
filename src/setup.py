from cx_Freeze import setup, Executable
import sys

# Rum python -m eel .\main.py frontend -w -i .\frontend\images\favicon.ico -F --hidden-import talib.stream
# Or run this script with: python setup.py build

build_exe_options = {
    "packages": ["talib.stream"], 
    "excludes": ["ipython", "PySide2", "Eel", "gunicorn", "jedi"],
    "include_files": ["./frontend", "./config"],
    "include_msvcr": True,
}

base = None
if sys.platform == "win32":
    base = "Win32GUI"

setup(  
    name = "Bear Server",
    version = "3.0",
    description = "Backend server to IQ Desktop bot",
    options = {
        "build_exe": build_exe_options
    },
    executables = [Executable(
        "main.py", base=base, 
        icon = "./frontend/images/favicon.ico"
    )]
)
