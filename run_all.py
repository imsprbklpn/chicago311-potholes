"Run the source cells without a Jupyter server, one process per notebook."
from pathlib import Path
import sys, os, json, subprocess, io, contextlib, ast, base64
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
os.environ.update(MPLBACKEND="Agg",OPENBLAS_NUM_THREADS="2",OMP_NUM_THREADS="2",MKL_NUM_THREADS="2")
def run(p):
    doc=json.loads(p.read_text(encoding="utf-8"))
    ns={"__name__":"__main__"}
    i=0
    for cell in doc["cells"]:
        if cell["cell_type"]!="code": continue
        i+=1
        print(p.stem,i,flush=True)
        out=io.StringIO()
        outputs=[]
        def display_fig():
            import matplotlib.pyplot as plt
            buf=io.BytesIO()
            plt.gcf().savefig(buf,format="png",dpi=95,bbox_inches="tight")
            outputs.append(dict(output_type="display_data",metadata={},data={"image/png":base64.b64encode(buf.getvalue()).decode()}))
        with contextlib.redirect_stdout(out):
            src="".join(cell["source"])
            tree=ast.parse(src)
            if tree.body and isinstance(tree.body[-1],ast.Expr):
                expr=tree.body.pop()
                exec(compile(tree,str(p),"exec"),ns)
                val=eval(compile(ast.Expression(expr.value),str(p),"eval"),ns)
                if val is not None: print(val)
            else: exec(compile(tree,str(p),"exec"),ns)
            if "plt" in ns: ns["plt"].show=display_fig
        if out.getvalue():
            outputs.insert(0,dict(output_type="stream",name="stdout",text=out.getvalue()))
            print(out.getvalue()[:1800])
        cell.update(execution_count=i,outputs=outputs)
    p.write_text(json.dumps(doc,ensure_ascii=False,indent=1),encoding="utf-8")
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--one":
        run(Path(sys.argv[2]))
    else:
        (ROOT/"reports/results/results.json").unlink(missing_ok=True)
        for path in sorted((ROOT/"notebooks").glob("*.ipynb")):
            subprocess.run([sys.executable,"-X","utf8",__file__,"--one",str(path)],check=True)
        for script in ["src/index_figures.py","src/dashboard.py"]:
            subprocess.run([sys.executable,"-X","utf8",script],check=True)
        print("Done")
