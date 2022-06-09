from .handler import connect_websocket, spawn, _javascript_call
import eel.browsers as brw
import bottle_websocket
import bottle, os, sys

_start_args = {
    'mode':             'chrome',                   # What browser is used
    'host':             'localhost',                # Hostname use for Bottle server
    'page':             'frontend',                 # Hostname use for Bottle server
    'port':             8080,                       # Port used for Bottle server (use 0 for auto)
    'cmdline_args':     ['--disable-http-cache'],   # Extra cmdline flags to pass to browser start
    'app_mode':  True,                              # (Chrome specific option)
    'disable_cache': True,                          # Sets the no-store response header when serving assets
    'app': bottle.default_app(),                    # Allows passing in a custom Bottle instance, e.g. with middleware
}

def start(port = 4949, block = True, quiet = True):
    global root_path
    root_path = _get_real_path(_start_args["page"])
    
    _start_args["port"] = port
    brw.open(["index.html"], _start_args)
    
    def run_server():
        return bottle.run(
            port = port,
            quiet = quiet,
            host = "localhost",
            app = bottle.default_app(),
            server = bottle_websocket.GeventWebSocketServer,
        )

    if block:
        run_server()
    else:
        spawn(run_server)

def _set_response_headers(response):
    if _start_args['disable_cache']:
        response.set_header('Cache-Control', 'no-store')

def _get_real_path(path):
    if getattr(sys, 'frozen', False):
        # return os.path.join("./", path) # When use cx_freeze
        return os.path.join(sys._MEIPASS, path)
    else:
        return os.path.abspath(path)

def _static(path):
    response = bottle.static_file(path, root = root_path)
    _set_response_headers(response)
    return response

bottle.route(
    path = '/', 
    callback = connect_websocket, 
    apply = (bottle_websocket.websocket,)
)

bottle.route(
    path = '/<path:path>', 
    callback = _static
)
