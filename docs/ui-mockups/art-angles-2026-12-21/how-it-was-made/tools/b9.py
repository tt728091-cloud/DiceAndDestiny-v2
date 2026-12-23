import sys; sys.path.insert(0,'tools')
from q import add
from scene import scene
C='cand/carved/'; W=C+'p1-wanderer.png'
def s(i,seed,g,m,*a,**k): return scene(i,seed,g,[C+x+'.png' for x in m],*a,**k)
add(10,'klein','b-carved-grid-2','cand/scenes',[
 s('g11-gravewright-coffin-yard',1501,'tactical',['c21-gravewright'],"packed black earth divided into squares by thin planks of coffin wood","open empty coffins and stacked lids","an undertaker's yard at night with leaning tombstones"),
 s('g12-understairs-house',1502,'tactical',['c22-understairs'],"worn dark parquet floorboards laid in squares","broken chairs and an overturned wardrobe","the inside of a huge abandoned house, tall dark doorways, torn oxblood wallpaper"),
 s('g13-thimble-sewing-room',1503,'tactical',['c23-mother-thimble'],"squares of patched dark cloth stitched together with crimson thread","giant wooden thread spools and a pincushion","a giant's abandoned sewing table with scissors and draped fabric"),
 s('g14-bishop-chessboard',1504,'tactical',['c26-hollow-bishop'],"an old chessboard of alternating black lacquer and stained umber squares with bronze edges","fallen broken black chess pieces","a dark hall with giant toppled chess pieces"),
 s('g15-bailiff-archive',1505,'tactical',['c28-bailiff'],"dark stone tiles littered with torn old papers and crimson ribbon","tall crooked stacks of ledgers and filing drawers","a vast dark archive with endless shelves of drawers"),
 s('g16-bell-tree-hill',1506,'tactical',['c29-tongue-tree'],"frozen black grass and roots forming square plots","half-buried bronze bells and gnarled stumps","a bare hilltop under a low umber sky"),
 s('g17-hourglass-dune',1507,'tactical',['c32-hourglass-widow'],"dark red sand over sunken black stone tiles, each square edged in bronze","broken bronze hourglass frames","dunes of dark red sand with half-buried ruins"),
 s('g18-choir-organ',1508,'tactical',['c33-the-choirmaster'],"cracked chapel floor tiles with worn bronze inlay","toppled verdigris organ pipes and broken pews","a ruined choir loft with a wall of huge broken organ pipes"),
 s('g19-well-village',1509,'tactical',['c31-well-dweller'],"wet black cobbles laid in squares with puddles","broken buckets, barrels and a cart wheel","an abandoned village square with crooked dark houses"),
 s('g20-duo-moth-bishop',1510,'duo',['c30-the-tailor-moth','c26-hollow-bishop'],"dark slate squares with thin bronze inlay","mannequin stands wrapped in torn cloth","a ruined theatre wardrobe with hanging coats",hero=C+'p1-wanderer.png',egg="Replace the larger dark egg shape with the winged moth monster from image 2 and the smaller dark egg shape with the chess-piece monster from image 3, each standing where its egg is, both turned toward the hero."),
 s('g21-gravewright-low',1511,'low',['c21-gravewright'],"packed black earth divided into squares by thin planks","open empty coffins","an undertaker's yard in fog"),
 s('g22-bailiff-ui',1512,'low_ui',['c28-bailiff'],"dark stone tiles with thin bronze joints","tall crooked stacks of ledgers","a vast dark archive with endless shelves",ui=True)])
