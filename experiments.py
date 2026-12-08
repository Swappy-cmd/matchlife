"""Reproducible synthetic experiments; CSV and vector/raster figures."""
import csv, os, statistics, subprocess, json
from pathlib import Path
from data import make_pool
from algorithms import greedy, ford_fulkerson, edmonds_karp

HERE=Path(__file__).parent
OUT=HERE/"results"; OUT.mkdir(exist_ok=True)
SIZES=[20,50,100,200,350,500]

def run():
    rows=[]
    for n in SIZES:
        vals=[]
        # Ten seeds for smaller pools; five at the largest sizes to keep the
        # full Python comparison bounded on a laptop.
        seeds=range(5 if n >= 350 else 10)
        for seed in seeds:
            d,r,e=make_pool(n,seed)
            g=greedy(r,d,e); f=ford_fulkerson(r,d,e); k=edmonds_karp(r,d,e)
            uplift=(100*(k['size']-g['size'])/g['size']) if g['size'] else 0.0
            vals.append((g['size'],k['size'],uplift,f,k,len(e)))
            rows.append({"n_each":n,"seed":seed,"eligible_edges":len(e),"greedy_matches":g['size'],"max_matches":k['size'],"uplift_pct":round(uplift,3),"ff_paths":f['augmenting_paths'],"ff_edge_visits":f['edge_visits'],"ff_ms":round(f['runtime_ms'],3),"ek_paths":k['augmenting_paths'],"ek_edge_visits":k['edge_visits'],"ek_ms":round(k['runtime_ms'],3)})
        print(f"n={n:3d}: greedy {statistics.mean(x[0] for x in vals):.1f}; max {statistics.mean(x[1] for x in vals):.1f}; uplift {statistics.mean(x[2] for x in vals):.2f}% ({len(vals)} seeds)")
    with (OUT/"matching.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    # Density sweep uses seeded uniformly sampled bipartite edges; 5 graphs per cell.
    dens=[]
    for n in (50,100,200):
        for density in (.05,.10,.20,.40,.70):
            import random
            for seed in range(3):
                rng=random.Random(9000+n*20+int(density*100)+seed)
                d=[{"id":f"D{i}"} for i in range(n)];r=[{"id":f"R{i}"} for i in range(n)]
                e={(x['id'],y['id']) for x in r for y in d if rng.random()<density}
                f=ford_fulkerson(r,d,e);k=edmonds_karp(r,d,e)
                dens.append({"n_each":n,"density":density,"seed":seed,"edges":len(e),"ff_paths":f['augmenting_paths'],"ff_edge_visits":f['edge_visits'],"ff_ms":round(f['runtime_ms'],3),"ek_paths":k['augmenting_paths'],"ek_edge_visits":k['edge_visits'],"ek_ms":round(k['runtime_ms'],3)})
    with (OUT/"density.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=dens[0]);w.writeheader();w.writerows(dens)
    avg=[]
    for n in SIZES:
        group=[x for x in rows if x['n_each']==n]
        avg.append((n,statistics.mean(x['greedy_matches'] for x in group),statistics.mean(x['max_matches'] for x in group),statistics.mean(x['ff_ms'] for x in group),statistics.mean(x['ek_ms'] for x in group),statistics.mean(x['ff_paths'] for x in group),statistics.mean(x['ek_paths'] for x in group)))
    plot_lines(OUT/"matching.svg",avg)
    plot_density(OUT/"density.svg",dens)
    plot_runtime(OUT/"runtime.svg",avg)
    plot_path_counts(OUT/"paths.svg",avg)
    plot_path_density(OUT/"paths-density.svg",dens)
    plot_runtime_density(OUT/"runtime-density.svg",dens)
    # Crossmatch-failure sweep models a sparser eligible graph. Ten independent
    # seeds per cell; this remains a synthetic sensitivity analysis.
    sparse=[]
    for n in (20,50,100):
        for fail in (.08,.30,.50,.70):
            for seed in range(10):
                d,r,e=make_pool(n,seed,crossmatch_fail=fail)
                g=greedy(r,d,e);k=edmonds_karp(r,d,e)
                uplift=100*(k['size']-g['size'])/g['size'] if g['size'] else 0.0
                sparse.append({"n_each":n,"crossmatch_fail":fail,"seed":seed,
                    "eligible_edges":len(e),"greedy_matches":g['size'],
                    "max_matches":k['size'],"uplift_pct":round(uplift,3)})
    with (OUT/"sparsity.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=sparse[0]);w.writeheader();w.writerows(sparse)
    plot_sparsity(OUT/"sparsity.svg",sparse)
    plot_uplift(OUT/"uplift.svg",rows)
    plot_work(OUT/"work.svg",rows)
    summary=[{"n":n,"seeds":len([x for x in rows if x['n_each']==n]),
              "greedy":g,"maximum":m,
              "uplift":statistics.mean(float(x['uplift_pct']) for x in rows if x['n_each']==n),
              "ff_ms":ft,"ek_ms":kt,"ff_paths":fp,"ek_paths":kp} for n,g,m,ft,kt,fp,kp in avg]
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2))
    for p in (OUT/"matching.svg",OUT/"density.svg",OUT/"runtime.svg",OUT/"paths.svg",OUT/"paths-density.svg",OUT/"runtime-density.svg",OUT/"sparsity.svg",OUT/"uplift.svg",OUT/"work.svg"):
        subprocess.run(["magick", "-density", "160", str(p), str(p.with_suffix('.png'))],check=True)
    # Save exact summary figures used by report.
    with (OUT/"summary.txt").open("w") as f:
        f.write("Synthetic only; uplift is the mean of per-seed relative gains.\n")
        for r in summary: f.write(f"n={r['n']} ({r['seeds']} seeds): greedy={r['greedy']:.1f}, maximum={r['maximum']:.1f}, uplift={r['uplift']:.2f}%\n")
        f.write("\nAll timings are single-run Python wall times; interpret cautiously.\n")
    from bundle_dashboard import bundle
    bundle()
    return rows,avg,dens

def svg_start(title,subtitle):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="700" viewBox="0 0 1120 700"><rect width="100%" height="100%" fill="#f7f9fc"/><text x="72" y="54" font-family="Arial" font-size="30" font-weight="700" fill="#14233b">{title}</text><text x="72" y="84" font-family="Arial" font-size="15" fill="#53647a">{subtitle}</text>']
def plot_lines(path,avg):
    W,H=1120,700; x0,y0=100,570; cw,ch=930,410; maxy=max(a[2] for a in avg)*1.15
    s=svg_start("Greedy baseline vs maximum matching","Synthetic blood groups; 10 seeds through n=200 and 5 at n=350/500")
    for tick in range(6):
        y=y0-tick*ch/5; val=maxy*tick/5
        s.append(f'<path d="M{x0} {y}H{x0+cw}" stroke="#d8e0ea"/><text x="80" y="{y+5}" text-anchor="end" font-family="Arial" font-size="14" fill="#53647a">{val:.0f}</text>')
    for i,a in enumerate(avg):
        x=x0+i*cw/(len(avg)-1);s.append(f'<text x="{x}" y="600" text-anchor="middle" font-family="Arial" font-size="14" fill="#53647a">{a[0]}</text>')
    for col,idx,label in [("#70839c",1,"Greedy"),("#087e8b",2,"Maximum matching")]:
        pts=[]
        for i,a in enumerate(avg): pts.append((x0+i*cw/(len(avg)-1),y0-a[idx]/maxy*ch))
        s.append('<polyline fill="none" stroke="%s" stroke-width="5" points="%s"/>'%(col," ".join(f"{x},{y}" for x,y in pts)))
        for x,y in pts:s.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{col}"/>')
    s+=['<rect x="700" y="110" width="350" height="74" rx="10" fill="white" stroke="#d8e0ea"/>','<circle cx="724" cy="135" r="7" fill="#70839c"/><text x="744" y="140" font-family="Arial" font-size="15">Greedy first-fit</text>','<circle cx="724" cy="162" r="7" fill="#087e8b"/><text x="744" y="167" font-family="Arial" font-size="15">Maximum bipartite matching</text>','<text x="550" y="656" text-anchor="middle" font-family="Arial" font-size="15" fill="#53647a">Number of synthetic recipients (and donors)</text>','</svg>']
    path.write_text("".join(s))
def plot_density(path,dens):
    s=svg_start("Augmenting-path work vs graph density","Edmonds-Karp and Ford-Fulkerson; n=100 per side; 3 random graphs per density")
    group=[]
    for de in (.05,.10,.20,.40,.70):
        a=[x for x in dens if x['n_each']==100 and x['density']==de]
        group.append((de,statistics.mean(x['ff_edge_visits'] for x in a),statistics.mean(x['ek_edge_visits'] for x in a),statistics.mean(x['ff_ms'] for x in a),statistics.mean(x['ek_ms'] for x in a)))
    x0,y0,cw,ch=100,570,930,410; maxy=max(max(x[1],x[2]) for x in group)*1.1
    for i in range(6):
        y=y0-i*ch/5;s.append(f'<path d="M{x0} {y}H{x0+cw}" stroke="#d8e0ea"/><text x="80" y="{y+5}" text-anchor="end" font-family="Arial" font-size="14" fill="#53647a">{maxy*i/5:.0f}</text>')
    for col,idx in [("#d77a00",1),("#087e8b",2)]:
        pts=[]
        for i,a in enumerate(group):
            x=x0+i*cw/4;y=y0-a[idx]/maxy*ch;pts.append((x,y));s.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{col}"/><text x="{x}" y="600" text-anchor="middle" font-family="Arial" font-size="14" fill="#53647a">{a[0]:.2f}</text>')
        s.append('<polyline fill="none" stroke="%s" stroke-width="5" points="%s"/>'%(col," ".join(f"{x},{y}" for x,y in pts)))
    s+=['<rect x="690" y="112" width="340" height="74" rx="10" fill="white" stroke="#d8e0ea"/>','<circle cx="714" cy="137" r="7" fill="#d77a00"/><text x="734" y="142" font-family="Arial" font-size="15">Ford-Fulkerson (DFS)</text>','<circle cx="714" cy="164" r="7" fill="#087e8b"/><text x="734" y="169" font-family="Arial" font-size="15">Edmonds-Karp (BFS)</text>','<text x="550" y="656" text-anchor="middle" font-family="Arial" font-size="15" fill="#53647a">Eligible-edge probability (density)</text>','</svg>']
    path.write_text("".join(s))
def _simple_plot(path,title,subtitle,labels,series,ylabel):
    s=svg_start(title,subtitle);x0,y0,cw,ch=105,570,910,410
    top=max(max(v for v in vals) for _,_,vals,_ in series)*1.1 or 1
    for i in range(6):
        y=y0-i*ch/5;s.append(f'<path d="M{x0} {y}H{x0+cw}" stroke="#d8e0ea"/><text x="85" y="{y+5}" text-anchor="end" font-family="Arial" font-size="14" fill="#53647a">{top*i/5:.2g}</text>')
    colors=["#d77a00","#087e8b"]
    for si,(name,idx,vals,_) in enumerate(series):
        pts=[]
        for i,v in enumerate(vals):
            x=x0+i*cw/(len(vals)-1);y=y0-v/top*ch;pts.append((x,y))
        s.append('<polyline fill="none" stroke="%s" stroke-width="5" points="%s"/>'%(colors[si]," ".join(f"{x},{y}" for x,y in pts)))
        for x,y in pts:s.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{colors[si]}"/>')
        lx=735;ly=112+si*27;s.append(f'<circle cx="{lx}" cy="{ly}" r="7" fill="{colors[si]}"/><text x="{lx+18}" y="{ly+5}" font-family="Arial" font-size="15">{name}</text>')
    for i,label in enumerate(labels):
        x=x0+i*cw/(len(labels)-1);s.append(f'<text x="{x}" y="600" text-anchor="middle" font-family="Arial" font-size="14" fill="#53647a">{label}</text>')
    s.append(f'<text x="550" y="656" text-anchor="middle" font-family="Arial" font-size="15" fill="#53647a">{ylabel}</text></svg>');path.write_text("".join(s))
def plot_runtime(path,avg):
    _simple_plot(path,"Solver runtime vs pool size","Mean single-run Python wall time; environment-specific",[str(a[0]) for a in avg],[("Ford-Fulkerson (DFS)",0,[a[3] for a in avg],0),("Edmonds-Karp (BFS)",1,[a[4] for a in avg],0)],"Recipients (and donors) per side")
def plot_path_counts(path,avg):
    _simple_plot(path,"Augmenting paths vs pool size","Mean count; both methods find one path per matched pair in this unit-capacity model",[str(a[0]) for a in avg],[("Ford-Fulkerson (DFS)",0,[a[5] for a in avg],0),("Edmonds-Karp (BFS)",1,[a[6] for a in avg],0)],"Recipients (and donors) per side")
def plot_path_density(path,dens):
    grouped=[]
    for density in (.05,.10,.20,.40,.70):
        a=[x for x in dens if x['n_each']==100 and x['density']==density]
        grouped.append((density,statistics.mean(x['ff_paths'] for x in a),statistics.mean(x['ek_paths'] for x in a)))
    _simple_plot(path,"Augmenting paths vs density","n=100 per side; mean of 3 uniform random graphs per density",[f"{a[0]:.2f}" for a in grouped],[("Ford-Fulkerson (DFS)",0,[a[1] for a in grouped],0),("Edmonds-Karp (BFS)",1,[a[2] for a in grouped],0)],"Eligible-edge probability")
def plot_runtime_density(path,dens):
    grouped=[]
    for density in (.05,.10,.20,.40,.70):
        a=[x for x in dens if x['n_each']==100 and x['density']==density]
        grouped.append((density,statistics.mean(x['ff_ms'] for x in a),statistics.mean(x['ek_ms'] for x in a)))
    _simple_plot(path,"Runtime vs density","n=100 per side; mean single-run Python wall time",[f"{a[0]:.2f}" for a in grouped],[("Ford-Fulkerson (DFS)",0,[a[1] for a in grouped],0),("Edmonds-Karp (BFS)",1,[a[2] for a in grouped],0)],"Eligible-edge probability")
def plot_sparsity(path,rows):
    fails=(.08,.30,.50,.70); sizes=(20,50,100); colors=("#087e8b","#d77a00","#7356a8")
    groups=[]
    for fail in fails:
        groups.append([statistics.mean(x['uplift_pct'] for x in rows if x['n_each']==n and x['crossmatch_fail']==fail) for n in sizes])
    top=max(max(g) for g in groups)*1.18 or 1
    s=svg_start("Greedy gap as synthetic edges become sparse","Mean per-seed uplift; 10 seeds per pool size and failure setting")
    x0,y0,cw,ch=105,570,900,390
    for i in range(6):
        y=y0-i*ch/5;s.append(f'<path d="M{x0} {y}H{x0+cw}" stroke="#d8e0ea"/><text x="85" y="{y+5}" text-anchor="end" font-family="Arial" font-size="14" fill="#53647a">{top*i/5:.0f}%</text>')
    groupw=cw/4;barw=45
    for gi,fail in enumerate(fails):
        center=x0+(gi+.5)*groupw
        s.append(f'<text x="{center}" y="606" text-anchor="middle" font-family="Arial" font-size="14" fill="#53647a">{fail:.0%} failure</text>')
        for j,n in enumerate(sizes):
            v=groups[gi][j];x=center+(j-1)*barw
            h=v/top*ch;s.append(f'<rect x="{x}" y="{y0-h}" width="{barw-5}" height="{h}" rx="4" fill="{colors[j]}"/><text x="{x+(barw-5)/2}" y="{y0-h-7}" text-anchor="middle" font-family="Arial" font-size="11" fill="#334155">{v:.1f}%</text>')
    for j,n in enumerate(sizes):s.append(f'<rect x="{730+j*110}" y="116" width="12" height="12" fill="{colors[j]}"/><text x="{749+j*110}" y="127" font-family="Arial" font-size="13" fill="#53647a">n={n}</text>')
    s.append(f'<text x="550" y="665" text-anchor="middle" font-family="Arial" font-size="15" fill="#53647a">Independent synthetic crossmatch-failure probability</text></svg>')
    path.write_text("".join(s))
def plot_uplift(path,rows):
    vals=[];labels=[]
    for n in SIZES:
        a=[x for x in rows if x['n_each']==n]
        vals.append(statistics.mean(x['uplift_pct'] for x in a));labels.append(str(n))
    top=max(vals)*1.22 or 1;x0,y0,cw,ch=92,570,940,390
    s=svg_start("Maximum-matching uplift by pool size","Mean per-seed relative gain over greedy; 10 seeds through n=200, 5 at n=350/500")
    for i in range(6):
        y=y0-i*ch/5;s.append(f'<path d="M{x0} {y}H{x0+cw}" stroke="#d8e0ea"/><text x="75" y="{y+5}" text-anchor="end" font-family="Arial" font-size="14" fill="#53647a">{top*i/5:.1f}%</text>')
    bw=92;gap=cw/len(vals)
    for i,v in enumerate(vals):
        x=x0+i*gap+(gap-bw)/2;h=v/top*ch;s.append(f'<rect x="{x}" y="{y0-h}" width="{bw}" height="{h}" rx="5" fill="#087e8b"/><text x="{x+bw/2}" y="{y0-h-9}" text-anchor="middle" font-family="Arial" font-size="14" font-weight="700" fill="#14233b">+{v:.2f}%</text><text x="{x+bw/2}" y="600" text-anchor="middle" font-family="Arial" font-size="14" fill="#53647a">n={labels[i]}</text>')
    s.append(f'<text x="560" y="665" text-anchor="middle" font-family="Arial" font-size="15" fill="#53647a">Recipients and donors per side</text></svg>');path.write_text("".join(s))
def plot_work(path,rows):
    labels=[];ff=[];ek=[]
    for n in SIZES:
        a=[x for x in rows if x['n_each']==n];labels.append(str(n))
        ff.append(statistics.mean(x['ff_edge_visits'] for x in a));ek.append(statistics.mean(x['ek_edge_visits'] for x in a))
    _simple_plot(path,"Residual edge visits by pool size","Mean adjacency entries examined; search-work count, not elapsed time",labels,[("Ford-Fulkerson DFS",0,ff,0),("Edmonds-Karp BFS",1,ek,0)],"Recipients and donors per side")
if __name__=="__main__": run()
