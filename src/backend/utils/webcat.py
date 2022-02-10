import websocket, json, threading, random, time

websocket_connection = {
    "status": False
}
class WebsocketClient:
    def __init__(self, port: str):
        self.callback = {}
        self.call_id = 0
        self.connection = websocket_connection
        url = f"ws://localhost:{port}/eel?page=index.html"
        self.wss = websocket.WebSocketApp(
            url, on_message=self.on_message,
            on_error=self.on_error, on_close=self.on_close,
            on_open=self.on_open)
        
    def connect(self):
        websocket_connection['status'] = -1
        thread = threading.Thread(target=self.wss.run_forever, 
            kwargs = { "ping_interval": 5}, daemon = True)
        thread.start()

        while True:
            try:
                if websocket_connection['status'] == 0:
                    return False
                elif websocket_connection['status'] == 1:
                    return True
            except: pass

    def pedir_catalogacao(self, *args, **kwargs):
        self.call_id += 1
        callback_id = self.call_id + random.randint(0, 1000)
        self.wss.send(json.dumps({ 
            "call": callback_id, 
            "name": "get_catalogacao", 
            "args": [*args, *kwargs]}))
        cont = 0
        while self.callback.get("return", 0) != callback_id:
            time.sleep(0.1)
            cont += 1
            if cont == 10: break
        return self.callback.get("value", {})

    def on_message(self, message):
        """Method to process websocket messages."""
        message = json.loads(str(message))
        self.callback = message

    @staticmethod
    def on_error(wss, error):
        print(error)

    @staticmethod
    def on_open(wss):
        print("Websocket client connected.")
        websocket_connection["status"] = 1

    @staticmethod
    def on_close(wss):
        print("Websocket connection closed.")
        websocket_connection["status"] = 0
