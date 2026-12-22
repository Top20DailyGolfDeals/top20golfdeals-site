"""DJ's full mascot picture with the Santa cap, as a transparent PNG. Usage: python3 tools/viral/santa_png.py img/mascot-full.png OUT.png"""
import base64, pathlib, subprocess, sys, tempfile
import cv2
import rig

DX, DY, UP = 27, 5, 125                            # where mascot-full.png sits in the layers' picture, and extra height for the cap
src, out = map(pathlib.Path, sys.argv[1:3])
h, w = cv2.imread(str(src), -1).shape[:2]
page = pathlib.Path(tempfile.mkdtemp()) / "p.html"
page.write_text(f'<body style="margin:0;background:transparent"><svg width="{w}" height="{h + UP}" viewBox="0 {-UP} {w} {h + UP}" style="display:block"><defs>{rig.art()}</defs>'
                f'<image width="{w}" height="{h}" href="data:image/png;base64,{base64.b64encode(src.read_bytes()).decode()}"/><g transform="translate({-DX},{-DY})">{rig.santa()}</g></svg>')
subprocess.run(["node", "-e", "const{chromium}=require('playwright');(async()=>{const[,u,o,w,h]=process.argv,b=await chromium.launch(),p=await b.newPage({viewport:{width:+w,height:+h}});"
                "await p.goto('file://'+u);await p.waitForTimeout(400);await p.screenshot({path:o,omitBackground:true});await b.close()})()", str(page), str(out), str(w), str(h + UP)], check=True)
