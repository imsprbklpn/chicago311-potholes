from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[1]
sources={}
for p in sorted((root/"notebooks").glob("*.ipynb")):
    i=0
    for cell in json.loads(p.read_text(encoding="utf8"))["cells"]:
        if cell["cell_type"]!="code":continue
        i+=1
        for name in re.findall(r'savefig\(fig,\s*"(fig\w+)"', "".join(cell["source"])):
            sources[name]={"notebook":p.name,"code_cell":i}
assert all((root/"reports/figures"/(k+".png")).is_file() for k in sources)
(root/"reports/results/figure_sources.json").write_text(json.dumps(sources,indent=2),encoding="utf8")
