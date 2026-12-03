import resvg_py,io,sys
from PIL import Image
d,out,ids=sys.argv[1],sys.argv[2],sys.argv[3:]
ims=[]
for i in ids:
    t=open(f'{d}/{i}.svg').read()
    b=bytes(resvg_py.svg_to_bytes(svg_string=t,height=400))
    ims.append(Image.open(io.BytesIO(b)).convert('RGBA'))
W=sum(i.width for i in ims); s=Image.new('RGB',(W,400),'#cde')
x=0
for i in ims: s.paste(i,(x,0),i); x+=i.width
s.save(out)
