"""HUD over the boss packs -> out/final/screen-boss-<k>-<v>.jpg"""
import sys,os; sys.path.insert(0,'tools')
import screens as s
from packlist import Z2
ks=sys.argv[1:] or ['salt','wax','root','thorn']
CS={'wax':'k03 k02 k04 k01 k05','root':'k02 k05 k03 k04 k01','thorn':'k05 k04 k02 k03 k01'}
SC={}; HN={'wanderer':'The Wanderer','reader':'The Reader','ashwidow':'The Ash Widow','smith':'The Smith','venom':'Venom','curse':'Curse'}
AT={'wax':('Dripping Hand',9),'root':('Burrowing Bite',7),'thorn':('Needle Rain',8),'cinder':('Shovel Swing',10),'harp':('Broken Chord',7),'salt':('Tide Crown',6)}
for k in ks:
    n=Z2[k][0].replace('The ',''); a,d=AT.get(k,('Heavy Blow',8))
    for v in ('eye','top'): SC[f'{k}-{v}']=(f'bl/pk_{k}_{v}.png',n,(41,60,6),HN.get(Z2[k][6][0],'The Wanderer'),(33,40,15),CS.get(k,CS['wax']),'Round 3 &middot; Offense','sword sword star sword shield',(1120 if v=='eye' else 1080,150 if v=='eye' else 170,d,a),9,0,v=='top')
need=sorted({c for v in SC.values() for c in v[5].split()}); cp=dict(zip(need,s.cardpng(need)))
for k,(bg,foe,fh,he,hh,cs,ph,di,it,gl,li,co) in SC.items(): s.shot(s.page(bg,foe,fh,he,hh,[cp[c] for c in cs.split()],ph,di,it,gl,li,co,None),f'out/final/screen-boss-{k}.jpg'); print(k)

from plate import plate
ks=[k for k in ('salt','wax','root','thorn') if os.path.exists(f'out/final/screen-boss-{k}-eye.jpg')]
plate('out/final/your-bosses-on-screen.jpg','Your bosses in this look (mock-up screens)',[(f'out/final/screen-boss-{k}-{v}.jpg',Z2[k][0]+(', side-on' if v=='eye' else ', on the grid')) for k in ks for v in ('eye','top')],2,16/9,2400,cap=36)
