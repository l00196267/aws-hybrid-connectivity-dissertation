from pathlib import Path
import json, html
import xml.etree.ElementTree as ET

# NOTE:
# This generator recreates the editable companion sources only.
# Approved PNG publication references remain canonical until a visual review
# confirms that regenerated Draw.io exports are equal or better.

REPO = Path(__file__).resolve().parents[3]
SPEC_ROOT = REPO / "03-architecture" / "visual-spec" / "v2"

PALETTE = {
    "navy":"#232F3E","aws_orange":"#FF9900","blue":"#147EBA","blue_light":"#EAF4FB",
    "purple":"#8D5CF6","purple_light":"#F1ECFE","green":"#1D8102","green_light":"#EAF7E7",
    "orange":"#E07911","orange_light":"#FFF3E5","red":"#D13212","red_light":"#FDEDEA",
    "teal":"#007A7A","teal_light":"#E5F6F6","gray":"#5F6B7A","gray_light":"#F5F7F8",
    "border":"#C7D1DB","white":"#FFFFFF",
}

def esc(v): return html.escape(str(v), quote=True)

def model():
    m=ET.Element("mxGraphModel",{"dx":"1600","dy":"900","grid":"1","gridSize":"10","guides":"1",
        "tooltips":"1","connect":"1","arrows":"1","fold":"1","page":"1","pageScale":"1",
        "pageWidth":"1600","pageHeight":"900","math":"0","shadow":"0"})
    r=ET.SubElement(m,"root")
    ET.SubElement(r,"mxCell",{"id":"0"})
    ET.SubElement(r,"mxCell",{"id":"1","parent":"0"})
    return m,r

def vertex(r,cid,value,x,y,w,h,style):
    c=ET.SubElement(r,"mxCell",{"id":cid,"value":value,"style":style,"vertex":"1","parent":"1"})
    ET.SubElement(c,"mxGeometry",{"x":str(x),"y":str(y),"width":str(w),"height":str(h),"as":"geometry"})
    return c

def edge(r,cid,s,t,style=None):
    style=style or "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;strokeWidth=2;strokeColor=#5F6B7A;endArrow=block;endFill=1;"
    c=ET.SubElement(r,"mxCell",{"id":cid,"style":style,"edge":"1","parent":"1","source":s,"target":t})
    ET.SubElement(c,"mxGeometry",{"relative":"1","as":"geometry"})

def cv(name):
    return PALETTE.get(name,PALETTE["blue"]),PALETTE.get(name+"_light",PALETTE["gray_light"])

def title(r,s):
    vertex(r,"title",f"<b>{esc(s['title'])}</b>",70,38,1460,48,
           "text;html=1;align=left;verticalAlign=middle;fontSize=28;fontColor=#232F3E;fontStyle=1;")
    vertex(r,"subtitle",esc(s["subtitle"]),70,86,1460,34,
           "text;html=1;align=left;verticalAlign=middle;fontSize=14;fontColor=#5F6B7A;")
    vertex(r,"rule","",70,126,1460,3,"shape=rectangle;fillColor=#FF9900;strokeColor=none;")

def phtml(p):
    bullets="".join(f"<li>{esc(b)}</li>" for b in p.get("bullets",[]))
    return f"<div style='font-size:17px'><b>{esc(p['title'])}</b></div><div style='font-size:12px;margin-top:8px'><ul>{bullets}</ul></div>"

def columns(r,s,key="panels"):
    items=s[key]; n=len(items); gap=18; total=1460; w=(total-gap*(n-1))/n; x0=70
    for i,p in enumerate(items):
        c,l=cv(p.get("color","blue")); x=x0+i*(w+gap)
        vertex(r,f"panel{i}",phtml(p),x,190,w,560,
               f"rounded=1;arcSize=8;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacing=18;fontSize=13;fillColor={l};strokeColor={c};strokeWidth=2;fontColor=#232F3E;")
        vertex(r,f"badge{i}",esc(p.get("badge",i+1)),x+18,208,48,48,
               f"ellipse;html=1;align=center;verticalAlign=middle;fontSize=14;fontStyle=1;fillColor={c};strokeColor={c};fontColor=#FFFFFF;")

def flow(r,s):
    items=s["steps"]; n=len(items); gap=28; total=1440; w=(total-gap*(n-1))/n; x0=80; ids=[]
    for i,p in enumerate(items):
        c,l=cv(p.get("color","blue")); x=x0+i*(w+gap); cid=f"step{i}"; ids.append(cid)
        vertex(r,cid,phtml(p),x,255,w,330,
               f"rounded=1;arcSize=8;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacing=16;fontSize=13;fillColor={l};strokeColor={c};strokeWidth=2;fontColor=#232F3E;")
    for i in range(n-1): edge(r,f"e{i}",ids[i],ids[i+1])

def network(r,s):
    nodes=s["nodes"]; n=len(nodes); x0=90; x1=1510; usable=x1-x0; nw=155 if n>=8 else 185; ids=[]
    xs=[x0+i*(usable-nw)/(max(1,n-1)) for i in range(n)]
    for i,node in enumerate(nodes):
        c,l=cv(node.get("color","blue")); y=320 if i%2==0 else 420
        value=f"<b>{esc(node['label'])}</b>"
        if node.get("sublabel"): value+=f"<br><span style='font-size:11px'>{esc(node['sublabel'])}</span>"
        cid=f"node{i}"; ids.append(cid)
        vertex(r,cid,value,xs[i],y,nw,105,
               f"rounded=1;html=1;align=center;verticalAlign=middle;fontSize=12;fillColor={l};strokeColor={c};strokeWidth=2;fontColor=#232F3E;")
    for j,(a,b) in enumerate(s.get("edges",[])): edge(r,f"ne{j}",ids[a],ids[b])

def metadata(s):
    m,r=model()
    vertex(r,"mt","<b>Approved PNG Reference & Source Policy</b>",100,80,1400,60,
           "text;html=1;align=center;fontSize=26;fontColor=#232F3E;fontStyle=1;")
    info=(f"<b>Asset ID:</b> {esc(s['id'])}<br><b>Canonical PNG:</b> {esc(s['reference_png'])}<br><br>"
          "<b>Policy</b><br>• Canonical PNG remains the publication reference.<br>"
          "• This file is an editable companion source.<br>"
          "• Replace the PNG only after side-by-side review passes.<br>"
          "• Scientific metrics remain traceable to validated datasets/scripts.<br>"
          "• No sensitive AWS identifiers or credentials are embedded.")
    vertex(r,"mi",info,230,210,1140,420,
           "rounded=1;html=1;whiteSpace=wrap;align=left;verticalAlign=top;spacing=24;fontSize=15;fillColor=#F5F7F8;strokeColor=#147EBA;strokeWidth=2;fontColor=#232F3E;")
    return m

def render(s):
    mf=ET.Element("mxfile",{"host":"app.diagrams.net","agent":"AWS Dissertation Visual System V2","type":"device"})
    m,r=model(); title(r,s)
    k=s.get("kind","columns")
    if k=="network": network(r,s)
    elif k=="flow": flow(r,s)
    else: columns(r,s)
    vertex(r,"footer",f"<b>Editable companion source</b> | Canonical PNG: {esc(s['reference_png'])} | Visual review required before replacement.",
           70,838,1460,32,"rounded=1;html=1;align=center;fontSize=11;fillColor=#F5F7F8;strokeColor=#C7D1DB;fontColor=#5F6B7A;")
    d=ET.SubElement(mf,"diagram",{"id":"editable","name":"Editable Reconstruction"}); d.append(m)
    d2=ET.SubElement(mf,"diagram",{"id":"reference","name":"Reference & Publication Policy"}); d2.append(metadata(s))
    return ET.tostring(mf,encoding="utf-8",xml_declaration=True)

def main():
    chapter=json.loads((SPEC_ROOT/"chapter-figures.json").read_text(encoding="utf-8"))
    sprint=json.loads((SPEC_ROOT/"sprint-figures.json").read_text(encoding="utf-8"))
    support=json.loads((SPEC_ROOT/"supporting-figures.json").read_text(encoding="utf-8"))

    for s in chapter:
        out=REPO/"03-architecture"/"diagrams"/"official-v2"/"chapters"/s["filename"]
        out.parent.mkdir(parents=True,exist_ok=True); out.write_bytes(render(s))
    for s in sprint:
        s={**s,"kind":"columns"}
        out=REPO/"03-architecture"/"diagrams"/"official-v2"/"sprints"/s["filename"]
        out.parent.mkdir(parents=True,exist_ok=True); out.write_bytes(render(s))
    for s in support:
        out=REPO/"08-dissertation"/"drawio"/"official-v2"/s["target_group"]/s["filename"]
        out.parent.mkdir(parents=True,exist_ok=True); out.write_bytes(render(s))
    print(f"Generated {len(chapter)+len(sprint)+len(support)} editable Draw.io companion sources.")

if __name__ == "__main__":
    main()
