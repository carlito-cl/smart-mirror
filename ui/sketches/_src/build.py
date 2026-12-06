import pathlib,re
R=pathlib.Path(__file__).parent
css=(R/'shared.css').read_text(encoding='utf-8')
js=(R/'shared.js').read_text(encoding='utf-8')
names={'v1':'001-refined-grid','v2':'002-edges-and-reflection','v3':'003-radial-summon','v4':'005-wardrobe-module','v6':'006-training-module'}
for k,n in names.items():
    t=(R/f'{k}.txt').read_text(encoding='utf-8')
    c=re.search(r'===CSS===\n(.*?)===HTML===\n(.*?)===JS===\n(.*)',t,re.S)
    pcss,html,pjs=c.groups()
    out=f'<!doctype html><html><head><meta charset="utf-8"><title>{n}</title><style>{css}\n{pcss}</style></head><body>{html}<script>{js}\n(function(){{{pjs}}})();</script></body></html>'
    (R.parent/f'{n}.html').write_text(out,encoding='utf-8')
    print('built',n,len(out))
