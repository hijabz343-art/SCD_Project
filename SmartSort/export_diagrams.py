import os
import json
import urllib.request
import re

md_file = "uml_diagrams.md"
out_dir = "diagram_images"

if not os.path.exists(out_dir):
    os.makedirs(out_dir)

with open(md_file, "r", encoding="utf-8") as f:
    content = f.read()

pattern = re.compile(r"```mermaid\n(.*?)\n```", re.DOTALL)
matches = pattern.findall(content)

names = [
    "1_UseCase",
    "2_ClassDiagram",
    "3_SequenceDiagram",
    "4_ActivityDiagram",
    "5_ERD"
]

for i, match in enumerate(matches):
    diagram = match.strip()
    name = names[i] if i < len(names) else f"diagram_{i}"
    
    payload = json.dumps({
        "diagram_source": diagram,
        "diagram_type": "mermaid",
        "output_format": "png"
    }).encode("utf-8")
    
    req = urllib.request.Request("https://kroki.io/", data=payload, headers={
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/115.0.0.0 Safari/537.36"
    })
    try:
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                out_path = os.path.join(out_dir, f"{name}.png")
                with open(out_path, "wb") as out_f:
                    out_f.write(response.read())
                print(f"Saved {out_path}")
            else:
                print(f"Failed to generate {name}")
    except Exception as e:
        print(f"Error on {name}: {e}")

print("Done.")
