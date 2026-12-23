"""Şehri tek HTML dosyasında toplar (telefona indirmek için): python tools/build_single.py"""
import base64, json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent
b64 = lambda p, mime: f"data:{mime};base64," + base64.b64encode((R / p).read_bytes()).decode()
html = (R / "index.html").read_text()
css = re.sub(r"url\((assets/[^)]+)\)", lambda m: f"url({b64(m[1], 'font/woff2')})", (R / "style.css").read_text())
html = html.replace('<link rel="stylesheet" href="style.css">', f"<style>{css}</style>")
assets = {n: b64("assets/" + n, "image/webp") for n in ("city.webp", "front.webp", "windows.webp")}
html = re.sub(r'<script src="([^"]+)"></script>', lambda m: "<script>" + (R / m[1]).read_text().replace("</script", "<\\/script") + "</script>", html)
html = html.replace("<script>", f"<script>window.ASSETS={json.dumps(assets)}</script><script>", 1)
assert 'src="js/' not in html and "url(assets/" not in html
(R / "sahilkent.html").write_text(html)
