"""Build one offline HTML file, no server or external dependencies."""
from base64 import b64encode
from pathlib import Path

folder = Path(__file__).resolve().parent
output = folder.parents[1] / "dist" / "QingyunClicker-v2.2-Web.html"
output.parent.mkdir(exist_ok=True)
html = (folder / "index.html").read_text(encoding="utf-8")
css = (folder / "style.css").read_text(encoding="utf-8")
js = (folder / "app.js").read_text(encoding="utf-8")
logo = b64encode((folder.parent / "assets" / "qingyun.png").read_bytes()).decode()
html = html.replace('<link rel="stylesheet" href="style.css">', f"<style>{css}</style>")
html = html.replace('<script src="app.js"></script>', f"<script>{js}</script>")
output.write_text(html.replace("../assets/qingyun.png","data:image/png;base64," + logo), encoding="utf-8")
print(output)
