"""every minion not yet asked for, best families first"""
import sys,os,glob; sys.path.insert(0,'tools')
import b36,b38
R='/Users/daddymere/games/Dice-and-Destiny-v2/dice-and-destiny-client/assets/battle/minions'
PAL={'thorn_seamstress':'rag grey and dried crimson thread','wax_revenant':'aged ivory wax, soot black and old brass','spore_cantor':'bruised plum, dusty pink and moss','silk_regent':'silver grey silk and deep crimson','root_widow':'rust orange and bark brown','bellback_pilgrim':'dried crimson rags and old brass','carrion_harp':'soot black, aged ivory and old brass','cinder_colossus':'black iron and burnt orange clay','reliquary_crab':'grey stone, verdigris and old brass','reef_breaker':'slate blue, verdigris and dried crimson','drowned_oracle':'tarnished verdigris green and pewter','ashwing_matriarch':'soot black, ivory and dried crimson','sluice_horror':'wet verdigris green and rust','glass_centipede':'bottle green lacquer and old brass','rime_burrower':'cold slate blue and pewter','flint_tusk':'black flint and dried crimson','mire_crown':'moss green and bark brown','prism_devourer':'violet plum crystal and slate','ember_gullet':'charcoal black and ember orange','dune_sieve':'sand brown, ivory and dried crimson'}
done={(b,f) for t in (b38.T,b38.T2,b38.T3) for _,b,f,_,_ in t}|{('drowned_oracle',x) for x in ('brine_mask','ribbon_eel','bell_diver','drowned_regent')}|{('silk_regent','shroud_grub'),('silk_regent','webshoe_toad')}
skip={'lantern_gnat','fen_lantern_snail','cinder_censer_imp','lot_caster','brine_lantern','silt_lantern','pallid_lanternfly'}
fly=('bat','moth','wasp','wing','kite','ray','fly','gnat','midge','caddis','skate','sail')
L=[]
for b in PAL:
    for p in sorted(glob.glob(f'{R}/{b}/*.png')):
        f=os.path.basename(p)[:-4]
        if (b,f) in done or f in skip: continue
        x='It is flying, it hangs from a thin black metal rod. ' if any(f.endswith(q) or q in f.split('_') for q in fly) else ''
        L.append((f.replace('_','-'),b,f,PAL[b],x))
# round-robin so that every family gets some
by={}; [by.setdefault(q[1],[]).append(q) for q in L]; O=[]
while any(by.values()):
    for b in PAL:
        if by.get(b): O.append(by[b].pop(0))
_s=set(); O=[((q[0] if q[0] not in _s else q[0]+'-'+q[1].split('_')[0]),*q[1:]) if not _s.add(None) and (q[0] not in _s or True) and not (q[0] in _s) and not _s.add(q[0]) else (q[0]+'-'+q[1].split('_')[0],*q[1:]) for q in O]
names=[q[0] for q in O]; assert len(set(names))==len(names),[n for n in names if names.count(n)>1]
print(len(O),'to go')
if 'go' in sys.argv:
    for i in range(0,len(O),15): b36.go(8,f'qa-n2-rest-{i//15+1:02d}',O[i:i+15],1800+i)
