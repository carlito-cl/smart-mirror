import subprocess, pathlib, urllib.parse, sys
from PIL import Image
R=pathlib.Path(__file__).parent
OUT=R/'shots'; OUT.mkdir(exist_ok=True)
EDGE=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
SK=R.parent
def shot(name,page,do=None,w=960,h=900,scale=2,extra=''):
    frag='notrans'+('&do='+urllib.parse.quote('|'.join(do),safe='|') if do else '')+('&'+extra if extra else '')
    url=(SK/page).as_uri()+'#'+frag
    out=OUT/(name+'.png')
    subprocess.run([EDGE,'--headless=new','--disable-gpu','--hide-scrollbars',f'--window-size={w},{h}',f'--force-device-scale-factor={scale}','--virtual-time-budget=2500',f'--screenshot={out}',url],capture_output=True,timeout=60)
    return out
def mirror(name):  # crop stagebox
    im=Image.open(OUT/(name+'.png')); s=im.width/960
    return im.crop((int(4*s),int(4*s),int(480*s),int(836*s)))
def sheet(names,out):
    ims=[mirror(n) for n in names]
    c=Image.new('RGB',(sum(i.width for i in ims)+10*(len(ims)-1),ims[0].height),(60,60,60));o=0
    for i in ims:c.paste(i,(o,0));o+=i.width+10
    c.save(OUT/out);print(out,c.size)
if __name__=='__main__':
    which=sys.argv[1:] or ['A','B','C']
    if 'A' in which:
        shot('a_over','001-refined-grid.html')
        for i in range(6): shot(f'a_d{i}','001-refined-grid.html',[f'#grid .tile:nth-child({i+1})'])
        sheet(['a_over','a_d0','a_d1'],'A1.png');sheet(['a_d2','a_d3','a_d4','a_d5'],'A2.png')
    if 'B' in which:
        for i in range(6): shot(f'b_d{i}','002-edges-and-reflection.html',[f'#dock .dk:nth-child({i+1})'])
        shot('b_eve','002-edges-and-reflection.html',['[data-m=evening]','#dock .dk:nth-child(4)'])
        sheet(['b_d0','b_d1','b_d2'],'B1.png');sheet(['b_d3','b_d4','b_d5','b_eve'],'B2.png')
    if 'D' in which:
        P='005-wardrobe-module.html'
        shot('d_base',P)
        shot('d_why',P,['[data-act=why]'])
        shot('d_ward',P,['#w3'])
        shot('d_snap2',P,['[data-act=wear]','#w4','[data-act=snapskip]'])
        shot('d_done',P,['[data-act=wear]','#w4','[data-act=snapskip]','[data-act=pick][data-id=boot]','[data-act=log]'])
        sheet(['d_base','d_why','d_ward'],'D1.png');sheet(['d_snap2','d_done'],'D2.png')
    if 'E' in which:
        P='006-training-module.html'
        shot('e_base',P)
        shot('e_ci',P,['#w2'])
        shot('e_amber',P,extra='r=323')
        shot('e_red',P,['#w2'],extra='r=211')
        shot('e_warm',P,['[data-act=start]'])
        shot('e_work',P,['[data-act=start]'],extra='seg=3')
        shot('e_rest',P,['[data-act=start]'],extra='seg=4')
        shot('e_log',P,['[data-act=start]'],extra='seg=99&rpe=7')
        shot('e_saved',P,['[data-act=start]'],extra='seg=99&rpe=7&save=1')
        sheet(['e_base','e_ci','e_amber','e_red'],'E1.png');sheet(['e_warm','e_work','e_rest'],'E2.png');sheet(['e_log','e_saved'],'E3.png')
    if 'C' in which:
        shot('c_idle','003-radial-summon.html')
        shot('c_rad','003-radial-summon.html',['#summon'])
        shot('c_card','003-radial-summon.html',['#summon','#rad .nd:nth-child(7)'])
        shot('c_card2','003-radial-summon.html',['#summon','#rad .nd:nth-child(4)'])
        sheet(['c_idle','c_rad','c_card','c_card2'],'C.png')
