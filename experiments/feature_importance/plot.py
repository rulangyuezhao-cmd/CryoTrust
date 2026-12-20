from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
def font(n):
    for f in ['arial.ttf','DejaVuSans.ttf']:
        try:return ImageFont.truetype(f,n)
        except OSError:pass
    return ImageFont.load_default(size=n)
def label(x,y,s,n=21,c='#18314b',a='lm'):
    r.text((x,y),s,font=font(n),fill=c,anchor=a)
short={'97':'Right boundary, wide contrast','39':'Isolated unique pixels','50':'Mean column of unique pixels','42':'Largest unique region','41':'Unique regions of 10–64 px','104':'Upward boundary count (log)','113':'Left boundary count (log)','126':'Class 4 vertical changes (log)','107':'Class 1 upward edges (log)','91':'Class 1 downward wide contrast'}
for total in [10,126]:
    im=Image.new('RGB',(1660,248+total*48),'white')
    r=ImageDraw.Draw(im)
    label(35,47,'CryoTrust   /   Which features help identify the human mask?',38)
    label(35,101,'Rows rank features by the increase in held-out pairwise log loss after removal.  Picks lost = 156 minus correct first picks after removal.',23)
    for p,k in enumerate([10,20]):
        rows=sorted(csv.DictReader((root/f'rank{k}.csv').open()),key=lambda a:int(a['log_rank']))
        assert len(rows)==126 and all(int(a['lost'])-int(a['gained'])==int(a['net_loss']) for a in rows)
        x=35+p*830
        col=['#007971','#99441d'][p]
        label(x,164,f'{k}-fold grouped CV',27,col)
        label(x,208,'Rank     ID        Feature',20)
        label(x+537,208,'Change in log loss',20,a='mm')
        label(x+742,208,'Picks lost',20,a='mm')
        for i,a in enumerate(rows[:total]):
            y=254+i*48
            if i%2==0:r.rectangle((x-6,y-23,x+789,y+23),'#f2f6f8')
            label(x,y,a['log_rank'],19)
            label(x+54,y,'F'+a['id'],18,col)
            s=short.get(a['id'],a['feature'])
            label(x+115,y,s,min(19,int(530/len(s))))
            v=float(a['delta_log_loss'])
            pos=x+495
            end=pos+int(10400*v)
            r.rectangle((min(pos,end),y-8,max(pos,end),y+8),col if v>=0 else '#8995a5')
            r.line((pos,y-16,pos,y+16),'#32485c')
            label(x+686,y,f'{v:+.5f}',18,a='rm')
            label(x+742,y,str(int(a['net_loss'])),21,a='mm')
    im.save(root/f'top{total}.png')
    if total==10:im.resize((830,364)).save('pair-preview.png')
