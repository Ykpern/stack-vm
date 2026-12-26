"""Control-flow graph and bounded stack effect analysis."""

EFFECT={"PUSH":1,"ADD":-1,"SUB":-1,"MUL":-1,"DIV":-1,"POP":-1,"DUP":1,"JMP":0,"HALT":0}
def inspect(source):
    instructions=[]; labels={}
    for line in source.splitlines():
        text=line.strip()
        if not text: continue
        if text.endswith(":"): labels[text[:-1]]=len(instructions)
        else: instructions.append(text.split())
    edges={}
    for i,row in enumerate(instructions):
        op=row[0]
        if op=="JMP": edges[i]=[labels[row[1]]] if len(row)>1 and row[1] in labels else []
        elif op=="HALT": edges[i]=[]
        else: edges[i]=[i+1] if i+1<len(instructions) else []
    seen=set(); current=0; height=peak=0; loop=False; underflow=False
    while current<len(instructions):
        if current in seen: loop=True; break
        seen.add(current)
        op=instructions[current][0]
        required=2 if op in {"ADD","SUB","MUL","DIV"} else 1 if op in {"POP","DUP"} else 0
        if height<required: underflow=True; break
        height+=EFFECT.get(op,0); peak=max(peak,height)
        if not edges[current]: break
        current=edges[current][0]
    return {"instructions":len(instructions),"reachable":len(seen),"loop":loop,"underflow":underflow,"peak_stack":peak}
def analyze(data):
    return {"programs":[{"id":p["id"],**inspect(p["source"])} for p in data["programs"]]}
