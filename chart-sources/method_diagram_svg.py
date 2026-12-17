import math, re, base64, io
from fontTools import subset
from fontTools.ttLib import TTFont

W,H=1200,756; CX,CY,R,NR=595,384,284,90
nodes=[("PROBLEM","PROBLEMA",-90,"#e8743b","#fff7ed","search"),
       ("HYPOTHESIS","IPOTESI",-18,"#f6e3d3","#143d30","bulb"),
       ("TEST","TEST",54,"#fbc9a6","#143d30","chart"),
       ("MODEL &|REFINE","MODELLO E|REVISIONE",126,"#a7bcab","#143d30","network"),
       ("SOLUTION","SOLUZIONE",198,"#b85a3c","#fff7ed","target")]
notes={"en":[((1000,285),"start",["Refine hypotheses","if needed"]),((905,590),"start",["Revisit model","and assumptions","if results are not robust"]),
             ((285,590),"end",["Iterate with","additional data","or alternative methods"]),((195,285),"end",["New questions","and opportunities"])],
       "it":[((1000,285),"start",["Rivedere le ipotesi","se necessario"]),((905,590),"start",["Rivedere modello","e assunzioni se i risultati","non sono robusti"]),
             ((285,590),"end",["Iterare con","dati aggiuntivi","o metodi alternativi"]),((195,285),"end",["Nuove domande","e opportunità"])]}
center={"en":["ITERATIVE &amp;","ADAPTIVE","THINKING"],"it":["PENSIERO","ITERATIVO","E ADATTIVO"]}

def pos(a): r=math.radians(a); return CX+R*math.cos(r), CY+R*math.sin(r)
def icon(kind,x,y,c):
    s=f'fill="none" stroke="{c}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"'
    if kind=="search": return f'<g {s}><circle cx="{x-4}" cy="{y-4}" r="11"/><path d="M{x+4} {y+4}l10 10"/></g>'
    if kind=="bulb": return f'<g {s}><path d="M{x-7} {y+8}c0-6-9-9-9-19a16 16 0 0 1 32 0c0 10-9 13-9 19z"/><path d="M{x-6} {y+14}h12M{x-4} {y+19}h8"/></g>'
    if kind=="chart": return f'<g {s}><path d="M{x-18} {y+16}h36M{x-13} {y+14}v-9M{x-4} {y+14}v-15M{x+5} {y+14}v-11M{x+14} {y+14}v-21"/><path d="M{x-16} {y-6}l9-7 8 4 13-12M{x+9} {y-21}h6v6"/></g>'
    if kind=="network": return f'<g {s}><circle cx="{x+12}" cy="{y-12}" r="6"/><circle cx="{x-12}" cy="{y}" r="6"/><circle cx="{x+12}" cy="{y+12}" r="6"/><path d="M{x-7} {y-3}l14-6M{x-7} {y+3}l14 6"/></g>'
    if kind=="target": return f'<g {s}><circle cx="{x-3}" cy="{y+3}" r="15"/><circle cx="{x-3}" cy="{y+3}" r="7"/><path d="M{x-3} {y+3}l17-17M{x+8} {y-14}h6v6"/></g>'

def font_style(text):
    out=''
    for w,path in [(400,'Regular'),(700,'SemiBold')]:
        f=TTFont(f'/home/claude/charts/fonts/DMSansStatic-{path}.ttf')
        o=subset.Options(); sb=subset.Subsetter(o); sb.populate(text=text); sb.subset(f)
        b=io.BytesIO(); f.save(b)
        out+=f'@font-face{{font-family:"DMSE";font-weight:{w};src:url(data:font/ttf;base64,{base64.b64encode(b.getvalue()).decode()}) format("truetype")}}'
    return out

def build(lang):
    parts=[]
    # ring arrows
    gap=math.degrees(math.asin((NR+10)/R))
    for i in range(5):
        a=nodes[i][2]+gap; b=nodes[(i+1)%5][2]-gap
        if b<a: b+=360
        x1,y1=pos(a); x2,y2=pos(b)
        parts.append(f'<path d="M{x1:.1f} {y1:.1f} A{R} {R} 0 0 1 {x2:.1f} {y2:.1f}" fill="none" stroke="#ff6d4a" stroke-width="5" stroke-linecap="round" marker-end="url(#ah)"/>')
    # centre
    parts.append(f'<circle cx="{CX}" cy="{CY}" r="104" fill="rgba(3,37,29,.55)" stroke="#f6efe5" stroke-opacity=".8" stroke-width="2.5" stroke-dasharray="9 8"/>')
    for k,t in enumerate(center[lang]):
        parts.append(f'<text x="{CX}" y="{CY-22+k*25}" text-anchor="middle" font-size="19" font-weight="700" fill="#f6efe5" letter-spacing=".5">{t}</text>')
    # nodes
    for i,(en,it,a,fill,tc,ic) in enumerate(nodes):
        x,y=pos(a); label=(en if lang=="en" else it).replace('&','&amp;').split('|')
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{NR}" fill="{fill}" stroke="rgba(255,255,255,.35)" stroke-width="2"/>')
        parts.append(f'<text x="{x:.1f}" y="{y-50:.1f}" text-anchor="middle" font-size="17" fill="{tc}" opacity=".85">0{i+1}</text>')
        parts.append(icon(ic,x,y-16,tc))
        ly=y+30 if len(label)==1 else y+24
        for k,t in enumerate(label):
            parts.append(f'<text x="{x:.1f}" y="{ly+k*21:.1f}" text-anchor="middle" font-size="{18 if len(label)>1 or len(t)>9 else 19}" font-weight="700" fill="{tc}" letter-spacing=".4">{t}</text>')
    # notes
    for (x,y),anc,lines in notes[lang]:
        for k,t in enumerate(lines):
            parts.append(f'<text x="{x}" y="{y+k*27}" text-anchor="{anc}" font-size="22" fill="#eef3ee">{t}</text>')
    body='\n'.join(parts)
    alltext=''.join(re.findall(r'>([^<]+)</text>',body)).replace('&amp;','&')
    title="Iterative analytical process" if lang=="en" else "Processo analitico iterativo"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">
<title>{title}</title>
<style>{font_style(alltext+"0123456789")} text{{font-family:"DMSE","DM Sans",Arial,sans-serif}}</style>
<defs><marker id="ah" viewBox="0 0 12 12" refX="7" refY="6" markerWidth="5.2" markerHeight="5.2" orient="auto-start-reverse"><path d="M0 0L12 6L0 12z" fill="#ff6d4a"/></marker></defs>
{body}
</svg>'''
for lang in ("en","it"):
    open(f'/home/claude/src/data_analyst_portfolio/flowchart-{lang}.svg','w').write(build(lang))
print('ok')
