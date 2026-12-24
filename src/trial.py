"""Package the static classroom as one file that opens without a server."""
from base64 import b64encode
import json
import posixpath
import re

from .demo import assets
from .planner import TMP


def build():
    files = {name: body.decode("utf-8") for name, body in assets()}
    page = files["index.html"]
    data = files["demo.json"].replace("<", r"\u003c")
    # A data URL has no relative base. Map every local module reference,
    # including lazy imports, to a name in the shared demo asset list.
    imports = {}
    for name, source in files.items():
        if not name.endswith(".js"):
            continue
        def resolve(match):
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), match[1]))
            if target not in files:
                raise ValueError(f"Missing module {target} imported by {name}")
            return f"'ws/{target}'"

        source = re.sub(r"""['"]((?:\.{1,2}/)[a-z0-9./-]+\.js)['"]""", resolve, source)
        imports["ws/" + name] = "data:text/javascript;base64," + b64encode(source.encode()).decode()
    mapping = json.dumps({"imports": imports}, separators=(",", ":"))
    page = re.sub(r'<link rel="stylesheet" href="([a-z0-9/-]+\.css)">',
                  lambda m: "<style>" + files[m[1]] + "</style>", page)
    policy = ("default-src 'none'; script-src 'unsafe-inline' data:; style-src 'unsafe-inline'; "
              "img-src data: blob:; connect-src 'none'; form-action 'none'; base-uri 'none'")
    charset = '<meta charset="utf-8">'
    entry = '<script type="module" src="app.js"></script>'
    if page.count(charset) != 1 or page.count(entry) != 1:
        raise ValueError("Missing demo charset or module entry point")
    page = page.replace(charset, charset + f'\n  <meta http-equiv="Content-Security-Policy" content="{policy}">')
    return page.replace(entry, f"""<script type="application/json" id="demoData">{data}</script>
  <script type="importmap">{mapping}</script>
  <script type="module">import 'ws/app.js';</script>""")


if __name__ == "__main__":
    TMP.mkdir(exist_ok=True)
    path = TMP / "whitescroll-trial.html"
    path.write_text(build(), encoding="utf-8")
    print(path)
