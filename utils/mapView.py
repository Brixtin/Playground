import json
import threading
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WEB = Path(__file__).with_name("web")

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):  # keeps your game prompts clean
        pass

_world_map = []
_kingdoms = {}

def init(world_map, kingdoms):
    global _world_map, _kingdoms
    _world_map, _kingdoms = world_map, kingdoms  # references, so later changes are seen
    refresh()

def refresh():
    cells = []
    for row in _world_map:
        for land in row:
            owner = _kingdoms.get(land.owner)
            troops = ", ".join(
                str(c.level) if c.name == "Battalion" else c.name
                for c in land.charactersPresent
            )
            cells.append({
                "text": land.name + ("*" if land.is_capital else "") + "\n" + troops,
                "color": "#" + owner.color[-6:] if owner else "#D3D3D3",
            })
    (WEB / "state.json").write_text(json.dumps(cells), encoding="utf-8")

def openMap():
    handler = partial(QuietHandler, directory=str(WEB))
    server = ThreadingHTTPServer(("127.0.0.1", 5050), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    webbrowser.open("http://127.0.0.1:5050/map.html")