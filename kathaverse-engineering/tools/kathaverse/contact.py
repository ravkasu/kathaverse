import json,sys
sys.path.insert(0,'.')
from pathlib import Path
from PIL import Image
from pipeline.animate import render, timeline
root=Path('channels/kathaverse')
m=json.load(open(root/'manifest.json'))
m['font']={"path":"/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","heavy":0,"bold":0,"emoji":"/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"}
for f in sys.argv[1:]:
    ep=json.load(open(f))
    items=timeline.build(ep['scenes'],{(s['id'],i):3.0 for s in ep['scenes'] for i,_ in enumerate(timeline.scene_lines(s))})
    W,H=640,360; ims=[]
    for it in items:
        r=render.SceneRenderer(it,m,root,W,H,12,{})
        [ln.setdefault("scene_id",it["scene"]["id"]) for ln in it["lines"]]; ims.append(r.frame(it["duration"]*0.45))
    cols=4; rows=(len(ims)+cols-1)//cols
    s=Image.new('RGB',(W*cols,H*rows))
    for k,i in enumerate(ims): s.paste(i,((k%cols)*W,(k//cols)*H))
    s.save(f"/tmp/claude-0/sheet/{ep['id']}.jpg",quality=80)
    print('ok',ep['id'])
