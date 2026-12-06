#!/usr/bin/env python3
"""Interactive flamegraph of a --profile run's folded stacks (PROF_FOLDED=path).

usage: flame_html.py path [out.html] [--title T] [--min SECONDS] [--embed] [--view td|bf|bk]
reads `path` (main drone = the run's time) and `path.all` (every drone, drone-seconds) if present,
writes one self-contained HTML page: click a frame to zoom, search highlights matches, a toggle
switches between the main drone and all drones. Top down: stretch (named by the unlock that ends
it, numbered in run order) -> call stack -> source line -> what the time went on (move, harvest,
compute, polling, wait_for, ...). Bottom up (drawn as an icicle, root on top): the innermost
function (its self time) -> its callers outward -> stretch; or what the time went on -> source
line -> innermost function -> callers -> stretch.
"""
import json
import os
import sys


def bu_fn(p):
    # bottom up from the innermost function: fn, caller, ..., top level, stretch
    return p[-3:0:-1] + [p[0]]


def bu_kind(p):
    # bottom up from what the time went on: category, line, fn, caller, ..., stretch
    return [p[-1], p[-2]] + p[-3:0:-1] + [p[0]]


def load(path, order=None):
    root = {"n": "run", "v": 0.0, "c": {}}
    with open(path) as f:
        for ln in f:
            ln = ln.rstrip("\n")
            if not ln:
                continue
            k, _, x = ln.rpartition(" ")
            v = float(x)
            node = root
            node["v"] += v
            parts = k.split(";")
            if order:
                parts = order(parts)
            for part in parts:
                ch = node["c"].get(part)
                if ch is None:
                    ch = node["c"][part] = {"n": part, "v": 0.0, "c": {}}
                ch["v"] += v
                node = ch
    return root


def pack(node, mn=0.0, td=True):
    # children as a list, stretches in run order, everything else largest first; children under
    # `mn` seconds are merged into one "(smaller frames)" leaf
    kids = list(node["c"].values())
    small = [c for c in kids if c["v"] < mn]
    if len(small) > 1:
        kids = [c for c in kids if c["v"] >= mn] + [{"n": "(smaller frames)", "v": sum(c["v"] for c in small), "c": {}}]
    if td and node["n"] == "run":
        kids.sort(key=lambda c: c["n"])
    else:
        kids.sort(key=lambda c: -c["v"])
    out = [node["n"], round(node["v"], 4)]
    if kids:
        out.append([pack(c, mn, td) for c in kids])
    return out


def main():
    args = sys.argv[1:]
    title = "Reset run flamegraph"
    mn = 0.0
    embed = "--embed" in args
    if embed:
        args.remove("--embed")
    if "--min" in args:
        i = args.index("--min")
        mn = float(args[i + 1])
        del args[i:i + 2]
    view = "td"
    if "--view" in args:
        i = args.index("--view")
        view = args[i + 1]
        del args[i:i + 2]
    if "--title" in args:
        i = args.index("--title")
        title = args[i + 1]
        del args[i:i + 2]
    src = args[0]
    out = args[1] if len(args) > 1 else src + ".html"
    data = {}
    for key, path in (("main", src), ("all", src + ".all")):
        if os.path.exists(path):
            data[key] = pack(load(path), mn)
            data[key + "_bf"] = pack(load(path, bu_fn), mn, False)
            data[key + "_bk"] = pack(load(path, bu_kind), mn, False)
    html = TEMPLATE.replace("__EMBED__", " class=\"embed\"" if embed else "").replace("__TITLE__", title).replace("__VIEW__", view).replace("__DATA__", json.dumps(data, separators=(",", ":")))
    with open(out, "w") as f:
        f.write(html)
    print(out)


TEMPLATE = r"""<!doctype html>
<html lang="en"__EMBED__><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:var(--background,#fbfaf8);--fg:var(--foreground,#1d1b18);--mut:var(--muted-foreground,#6b665e);--bd:var(--border,#ddd8cf);--panel:var(--card,#f2efe9);--hl:#7c3aed;
 --c-act:#e8833a;--c-move:#d9a441;--c-cmp:#4f8fd6;--c-poll:#9aa3ad;--c-wait:#b9a7d9;--c-read:#62b3a6}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#17161a;--fg:#ece9e4;--mut:#a29d95;--bd:#34323a;--panel:#211f25;--hl:#c4a5ff}}
:root[data-theme="dark"]{--bg:#17161a;--fg:#ece9e4;--mut:#a29d95;--bd:#34323a;--panel:#211f25;--hl:#c4a5ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,-apple-system,Segoe UI,sans-serif}
header{padding:16px 16px 8px}
h1{font-size:18px;margin:0 0 4px}
.sub{color:var(--mut);font-size:13px;margin:0}
.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:8px 16px;border-bottom:1px solid var(--bd)}
.seg{display:inline-flex;border:1px solid var(--bd);border-radius:8px;overflow:hidden}
.seg button{border:0;background:transparent;color:var(--fg);padding:6px 10px;font:inherit;cursor:pointer}
.seg button.on{background:var(--panel);font-weight:600}
button.plain{border:1px solid var(--bd);border-radius:8px;background:transparent;color:var(--fg);padding:6px 10px;font:inherit;cursor:pointer}
input[type=search]{border:1px solid var(--bd);border-radius:8px;background:var(--bg);color:var(--fg);padding:6px 10px;font:inherit;min-width:0;flex:1 1 160px;max-width:280px}
.legend{display:flex;flex-wrap:wrap;gap:10px;font-size:12px;color:var(--mut)}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px;vertical-align:-1px}
#crumbs{padding:6px 16px;font-size:12px;color:var(--mut);min-height:26px;overflow-wrap:anywhere}
#crumbs a{color:var(--fg);cursor:pointer;text-decoration:underline}
#wrap{position:relative;padding:0 16px 16px}
canvas{display:block;width:100%;border:1px solid var(--bd);border-radius:6px;background:var(--bg);cursor:pointer}
#tip{position:fixed;pointer-events:none;background:var(--panel);border:1px solid var(--bd);border-radius:6px;padding:6px 8px;font-size:12px;max-width:min(460px,90vw);display:none;z-index:5;box-shadow:0 2px 8px rgba(0,0,0,.15)}
#tip b{display:block;overflow-wrap:anywhere}
#match{font-size:12px;color:var(--mut)}
.embed body{background:transparent}.embed header h1{display:none}.embed header,.embed .bar,.embed #crumbs,.embed #wrap{padding-left:0;padding-right:0}
</style></head><body>
<header><h1>__TITLE__</h1>
<p class="sub" id="sub"></p></header>
<div class="bar">
 <div class="seg" id="mode"><button data-m="main" class="on">Main drone (run time)</button><button data-m="all">All drones (drone-seconds)</button></div>
 <div class="seg" id="view"><button data-v="td" class="on">Top down</button><button data-v="bf">Bottom up: functions</button><button data-v="bk">Bottom up: kind of time</button></div>
 <div class="seg" id="grp"><button data-g="st" class="on">By stretch</button><button data-g="fn">Merged</button></div>
 <input type="search" id="q" placeholder="Search functions, lines..." aria-label="Search">
 <span id="match"></span>
 <button class="plain" id="reset">Reset zoom</button>
</div>
<div class="bar legend">
 <span><i style="background:var(--c-act)"></i>actions</span><span><i style="background:var(--c-move)"></i>move</span>
 <span><i style="background:var(--c-cmp)"></i>compute</span><span><i style="background:var(--c-read)"></i>reads</span>
 <span><i style="background:var(--c-poll)"></i>polling</span><span><i style="background:var(--c-wait)"></i>wait_for</span>
 <span>other frames: warm colors by function</span>
</div>
<div id="crumbs"></div>
<div id="wrap"><canvas id="cv"></canvas></div>
<div id="tip"></div>
<script>
const DATA=__DATA__;
const CATS={"move":"--c-move","harvest":"--c-act","plant":"--c-act","till":"--c-act","swap":"--c-act","use_item":"--c-act","spawn_drone":"--c-act","other actions":"--c-act","print/flip":"--c-act","reads":"--c-read","compute":"--c-cmp","polling":"--c-poll","wait_for":"--c-wait"};
const cv=document.getElementById('cv'),ctx=cv.getContext('2d'),tip=document.getElementById('tip');
const RH=18;let mode='main',grp='st',view='__VIEW__',root,zoom,frames=[],q='',W=0,depth=0;
const ST=/^\d\d /;
const SUB={td:'Simulated game time averaged over the profiled runs. By stretch: the bottom row is the stretch ending at each unlock, in run order; Merged adds the same call stacks up over the whole run. Above that: the call stack, then the source line, then what the time went on. Width is seconds. Click a frame to zoom; click the bottom bar to zoom out.',
 bf:'Bottom up (root on top): the first row is each function\'s self time (time spent with it innermost on the stack), largest first; below it, the functions that called it, outward to the top level, then (By stretch) the stretch it happened in. Width is seconds. Click a frame to zoom; click the top bar to zoom out.',
 bk:'Bottom up (root on top): the first row is what the time went on (move, harvest, polling, compute, ...), then the source line, then the function holding that line, then its callers outward, then (By stretch) the stretch. Width is seconds. Click a frame to zoom; click the top bar to zoom out.'};
// bottom-up "Merged": the stretch is always the last frame, so drop it (parent totals are unchanged)
function stripSt(a){const k=a[2];if(!k||k.some(c=>ST.test(c[0])))return [a[0],a[1]];return [a[0],a[1],k.map(stripSt)]}
// "Merged": the stretch level dropped, the same call stacks across the whole run added up
function mergeInto(dst,a){dst[1]+=a[1];if(!a[2])return;dst[2]=dst[2]||[];for(const c of a[2]){let t=dst[2].find(x=>x[0]===c[0]);if(!t){t=[c[0],0];dst[2].push(t)}mergeInto(t,c)}}
function sortT(a){if(a[2]){a[2].sort((x,y)=>y[1]-x[1]);a[2].forEach(sortT)}}
function merged(a){const r=['run',a[1],[]];for(const st of a[2]||[])for(const c of st[2]||[]){let t=r[2].find(x=>x[0]===c[0]);if(!t){t=[c[0],0];r[2].push(t)}mergeInto(t,c)}sortT(r);return r}
function build(a,parent,d){const n={name:a[0],v:a[1],p:parent,d:d,k:[]};if(a[2])for(const c of a[2])n.k.push(build(c,n,d+1));return n}
function maxd(n){let m=n.d;for(const c of n.k)m=Math.max(m,maxd(c));return m}
function css(v){return getComputedStyle(document.documentElement).getPropertyValue(v).trim()}
const pc=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
function isDark(){pc.clearRect(0,0,1,1);pc.fillStyle='#fff';pc.fillStyle=css('--bg')||'#fff';pc.fillRect(0,0,1,1);const d=pc.getImageData(0,0,1,1).data;return d[0]*.3+d[1]*.59+d[2]*.11<110}
function hash(s){let h=2166136261;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return h>>>0}
function color(n){if(CATS[n.name]&&(view==='bk'||!n.k.length))return css(CATS[n.name]);
 const dark=DARK;const h=hash(n.name);
 if(ST.test(n.name)){return `hsl(${(h%40)+190},${dark?30:35}%,${dark?32:80}%)`}
 if(n.name.startsWith('line '))return `hsl(${(h%30)+30},${dark?35:55}%,${dark?36:78}%)`;
 return `hsl(${h%45},${dark?55:70}%,${dark?40+(h>>8)%10:62+(h>>8)%12}%)`}
function fmt(s){return s>=60?(Math.floor(s/60)+':'+(s%60).toFixed(1).padStart(4,'0')):s>=1?s.toFixed(2)+' s':(s*1000).toFixed(1)+' ms'}
function setMode(m){mode=m;const a=DATA[view==='td'?m:m+'_'+view];
 root=build(grp==='st'?a:(view==='td'?merged(a):stripSt(a)),null,0);zoom=root;depth=maxd(root);
 document.getElementById('sub').textContent=SUB[view];
 document.querySelectorAll('#view button').forEach(b=>b.classList.toggle('on',b.dataset.v===view));
 document.querySelectorAll('#mode button').forEach(b=>b.classList.toggle('on',b.dataset.m===m));
 document.querySelectorAll('#grp button').forEach(b=>b.classList.toggle('on',b.dataset.g===grp));draw()}
function isAnc(a,n){for(let x=n;x;x=x.p)if(x===a)return true;return false}
let DARK=false;
function draw(){DARK=isDark();const dpr=window.devicePixelRatio||1;W=cv.clientWidth;const H=(depth+1)*RH+2;
 cv.width=W*dpr;cv.height=H*dpr;cv.style.height=H+'px';ctx.setTransform(dpr,0,0,dpr,0,0);
 ctx.clearRect(0,0,W,H);frames=[];ctx.font='11px system-ui,sans-serif';ctx.textBaseline='middle';
 const fg=css('--fg'),hl=css('--hl'),bg=css('--bg');let mt=0;
 const total=zoom.v;
 // ancestors of the zoomed frame span the full width
 const anc=[];for(let x=zoom;x;x=x.p)anc.unshift(x);
 anc.forEach(n=>rect(n,0,W,n));
 function rect(n,x,w,_){const y=view==='td'?H-(n.d+1)*RH-1:n.d*RH+1;const m=q&&n.name.toLowerCase().includes(q);
  if(m&&n===zoom||m&&!anc.includes(n))mt+=0;
  ctx.fillStyle=m?hl:color(n);ctx.fillRect(x,y,Math.max(w-1,0.5),RH-1);
  if(n!==zoom&&anc.includes(n)){ctx.globalAlpha=.55;ctx.fillStyle=bg;ctx.fillRect(x,y,w-1,RH-1);ctx.globalAlpha=1}
  if(w>28){ctx.fillStyle=m?'#fff':fg;const t=n.name+' ('+fmt(n.v)+')';let s=t;
   const max=w-8;if(ctx.measureText(s).width>max){s=n.name;while(s.length>1&&ctx.measureText(s+'…').width>max)s=s.slice(0,-1);s+='…'}
   if(s!=='…')ctx.fillText(s,x+4,y+RH/2)}
  frames.push({n,x,y,w})}
 let matched=0;
 (function walk(n,x){let cx=x;for(const c of n.k){const w=c.v/total*W;if(w>=0.3){rect(c,cx,w);if(q&&c.name.toLowerCase().includes(q))matched+=c.v;walk(c,cx)}cx+=w}})(zoom,0);
 document.getElementById('match').textContent=q?('match '+fmt(matched)+' ('+(100*matched/total).toFixed(1)+'%)'):'';
 crumbs()}
function crumbs(){const el=document.getElementById('crumbs');el.innerHTML='';const anc=[];for(let x=zoom;x;x=x.p)anc.unshift(x);
 anc.forEach((n,i)=>{if(i)el.append(' › ');const a=document.createElement(n===zoom?'span':'a');a.textContent=n.name+' '+fmt(n.v);if(n!==zoom)a.onclick=()=>{zoom=n;draw()};el.append(a)})}
function hit(e){const r=cv.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;
 for(let i=frames.length-1;i>=0;i--){const f=frames[i];if(x>=f.x&&x<f.x+f.w&&y>=f.y&&y<f.y+RH)return f.n}return null}
cv.addEventListener('mousemove',e=>{const n=hit(e);if(!n){tip.style.display='none';return}
 const tot=root.v;const path=[];for(let x=n;x&&x.p;x=x.p)path.unshift(x.name);
 tip.innerHTML='<b></b>'+fmt(n.v)+' · '+(100*n.v/tot).toFixed(2)+'% of run'+(n.p?' · '+(100*n.v/n.p.v).toFixed(1)+'% of parent':'');
 tip.firstChild.textContent=n.name;tip.style.display='block';
 const tx=Math.min(e.clientX+12,window.innerWidth-tip.offsetWidth-8);tip.style.left=tx+'px';tip.style.top=(e.clientY+14)+'px'});
cv.addEventListener('mouseleave',()=>tip.style.display='none');
cv.addEventListener('click',e=>{const n=hit(e);if(!n)return;zoom=(n===zoom&&n.p)?n.p:n;draw()});
document.querySelectorAll('#mode button').forEach(b=>{if(!DATA[b.dataset.m])b.disabled=true;b.onclick=()=>setMode(b.dataset.m)});
document.querySelectorAll('#grp button').forEach(b=>b.onclick=()=>{grp=b.dataset.g;setMode(mode)});
document.querySelectorAll('#view button').forEach(b=>b.onclick=()=>{view=b.dataset.v;setMode(mode)});
{const v=new URLSearchParams(location.search).get('view');if(SUB[v])view=v}
document.getElementById('reset').onclick=()=>{zoom=root;draw()};
document.getElementById('q').addEventListener('input',e=>{q=e.target.value.trim().toLowerCase();draw()});
window.addEventListener('resize',()=>draw());
matchMedia('(prefers-color-scheme: dark)').addEventListener('change',()=>draw());
setMode('main');
</script></body></html>
"""

if __name__ == "__main__":
    main()
