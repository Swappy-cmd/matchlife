"""Inline charts and experiment data so dashboard.html works as one offline file."""
from pathlib import Path
import base64, json, re

HERE=Path(__file__).parent
def bundle():
    page=(HERE/'dashboard.template.html').read_text()
    for name in ('matching','density','sparsity'):
        encoded=base64.b64encode((HERE/'results'/f'{name}.svg').read_bytes()).decode('ascii')
        page=page.replace(f'src="results/{name}.svg"',f'src="data:image/svg+xml;base64,{encoded}"')
    rows=json.loads((HERE/'results'/'summary.json').read_text())
    replacement='const rows='+json.dumps(rows)+';document.querySelector("#results").innerHTML=rows.map(x=>`<tr><td>${x.n}</td><td>${x.greedy.toFixed(1)}</td><td>${x.maximum.toFixed(1)}</td><td>${x.uplift.toFixed(1)}%</td></tr>`).join("");solve();'
    page=re.sub(r"fetch\('results/summary.json'\).*?;solve\(\);",replacement,page,flags=re.S)
    (HERE/'dashboard.html').write_text(page)
if __name__=='__main__':bundle()
