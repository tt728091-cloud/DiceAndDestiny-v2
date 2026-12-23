import os,sys; D=sys.argv[1]
p='tools/rules.py'; s=open(p).read()
s=s.replace("""<h2>Six rules</h2>""","""<h2>Three states, readable from across the room</h2><p>Alive is colour. Lost is white. Wet black belongs to the necromancer. He does not raise the dead; he repaints the pieces the Hand took, and sends them back. The map uses the same three, so a bare tile, a painted tile and a stained tile need no explaining.</p>{im(O+'final/three-states.jpg','Alive, lost, his')}
<h2>Seven rules</h2>""")
s=s.replace("""{rule('Below the board there is no colour'""","""{rule('Yellow is his alone','A dirty mustard yellow on wet black means the necromancer has touched it. No hero, place or ordinary monster uses that yellow, so one drip of it on the map is a warning. Old brass and gold leaf are metal, and stay brown.')}
{rule('Below the board there is no colour'""")
open(p,'w').write(s)
p='tools/gallery.py'; s=open(p).read()
s=s.replace("""('Every creature on its board'""","""('Face to face','w',imgs('overnight/scenes/*.jpg','overnight/face/*.jpg'),'The camera put down on the board, at the height of the pieces.'),
('The Repainter and his people','p',imgs('overnight/necro/*.jpg'),'The necromancer paints the lost pieces black and sends them back.'),
('Every creature on its board'""")
open(p,'w').write(s)
print(' '.join(sorted(os.listdir('out/fields'))))
