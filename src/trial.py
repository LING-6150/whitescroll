"""Build the standalone classroom trial from the same browser modules as the server."""
from base64 import b64encode
import json
import re

from .classroom import SQUARE_EXPLANATIONS, force_explanation
from .planner import ART, LAYOUTS, RESOURCES, ROOT, TMP
from .vectors import RAMP


WEB = ROOT / "web"


def directions():
    """Use the calculator's answers and axes for both motions in the preset."""
    rows = []
    for motion, sign in (("down", "-1"), ("up", "1")):
        topic = f"Friction on a 2 kg wooden block sliding {motion} a 30° ramp, μₖ = 0.20, g = 9.8 m/s²."
        for label in ("Friction", "Normal", "Weight"):
            axis = RAMP["directions"][sign]["axis"] if label == "Friction" else RAMP[label.lower()]
            selection = {"objects": [{"type": "arrow", "label": label, "points": [0, 0, *axis]}]}
            answers = [force_explanation(dict(selection=selection, question=q, topic=topic))
                       for q in ("Why does it point this way?", "它为什么朝这个方向？")]
            if not all(answers):
                raise ValueError("The preset no longer matches the ramp calculator.")
            rows.append(dict(motion=motion, label=label, axis=axis, answers=answers))
    return rows


def modules():
    # Data URLs have no relative base. Map the client's own module references
    # to import-map names, including lazy imports such as the class reader.
    files = {"app.js", "trial.js"}
    imports = {}
    specifier = re.compile(r"""['"]\./([a-z0-9-]+\.js)['"]""")

    def reference(match):
        name = match[1]
        if "ws/" + name not in imports:
            files.add(name)
        return "'ws/" + name + "'"

    while files:
        name = min(files)
        files.remove(name)
        source = (WEB / name).read_text(encoding="utf-8")
        source = specifier.sub(reference, source)
        if name != "trial.js" and "fetch(" in source:
            source = "import {trialRequest as fetch} from 'ws/trial.js';\n" + source
        imports["ws/" + name] = "data:text/javascript;base64," + b64encode(source.encode()).decode()
    return json.dumps({"imports": imports}, separators=(",", ":"))


def build():
    resources = {"/art.json": ART, "/api/resources": LAYOUTS, "/api/illustrations": [],
                 "/api/example": json.loads((RESOURCES / "photosynthesis.json").read_text(encoding="utf-8")),
                 "/api/status": {"state": "off", "model": "Offline demo", "provider": "local"}}
    data = json.dumps(dict(resources=resources, forces=directions(), algebra=SQUARE_EXPLANATIONS),
                      ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    page = (WEB / "index.html").read_text(encoding="utf-8")
    page = re.sub(r'<link rel="stylesheet" href="([a-z-]+\.css)">',
                  lambda m: "<style>" + (WEB / m[1]).read_text(encoding="utf-8") + "</style>", page)
    policy = ("default-src 'none'; script-src 'unsafe-inline' data:; style-src 'unsafe-inline'; "
              "img-src data: blob:; connect-src 'none'; form-action 'none'; base-uri 'none'")
    page = page.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n'
                        f'<meta http-equiv="Content-Security-Policy" content="{policy}">')
    entry = '<script type="module" src="app.js"></script>'
    if entry not in page:
        raise ValueError("Missing classroom entry point")
    return page.replace(entry, f"""<style>{(WEB / 'trial.css').read_text(encoding='utf-8')}</style>
  <script type="application/json" id="trialData">{data}</script>
  <script type="importmap">{modules()}</script>
  <script type="module">
    import {{startTrial}} from 'ws/trial.js';
    import 'ws/app.js';
    startTrial();
  </script>""")


if __name__ == "__main__":
    TMP.mkdir(exist_ok=True)
    path = TMP / "whitescroll-trial.html"
    path.write_text(build(), encoding="utf-8")
    print(path)
