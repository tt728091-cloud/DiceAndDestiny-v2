"""The 25 angles. Each: medium (style), two new creatures (a, b), one existing creature redone (redo), a flat stage and a board."""
HERO = "a small lone human survivor in ragged linen wraps and a black hide cape, holding a short spear"
A = []
def angle(n, slug, name, family, style, a, b, redo, flat, board, hero=HERO):
    A.append(dict(n=n, slug=slug, name=name, family=family, style=style, a=a, b=b, redo=redo, flat=flat, board=board, hero=hero))

INK, HOLY, HAND, DARK, STORY = "Ink and pigment", "Holy objects gone wrong", "Made by hand", "A different kind of dark", "Borrowed frames"

angle(1, "hollow-dark", "The Hollow Dark", INK,
 "Fine ink crosshatching and dark watercolor on textured cold-press paper, chalk white and old bone against absolute empty black, one hard pale edge of light, a single thread of dried crimson",
 ("The Tall Apology", "an immensely tall stooped monster, its body bent double and then bent again, made of thin chalk-white limbs with far too many elbows and knees, its face completely hidden beneath long combed white hair that falls all the way to the ground and pools there, one long hand leaning on a tall walking stick made of a human spine, a tiny human survivor at its feet for scale"),
 ("The Procession", "a long procession of a dozen identical pale hooded kneeling figures fused together at the shoulders into one single crawling animal, all of them bowing in unison, one shared crimson thread stitched through every hood"),
 ("blade_warden", "Blade Warden", "a three metre tall, impossibly thin skeletal swordsman whose antlers have grown down over his shoulders and into the ground like roots, his ribcage open and empty, his huge jagged sword fused into his forearm, a tattered dried-crimson cloth"),
 "a thin shelf of pale cracked ground floating in endless black void",
 "worn pale bone-coloured flagstones floating in total black void, the four grey blocks become broken white pillars")

angle(2, "naturalists-error", "The Naturalist's Error", INK,
 "17th century copperplate engraving with fine parallel burin lines, delicately hand-tinted with thin watercolor washes, printed on foxed cream laid paper with a visible plate mark, like a page from an impossible natural history folio",
 ("The Gallowstork", "a giant stork whose long throat is an open cage of ribs with small live animals trapped inside, its neck knotted like a hangman's rope, standing on four stilted legs that each end in a long-fingered hand"),
 ("The Calving Tree", "a gnarled leafless tree whose hanging fruit are half-formed sleeping calves curled inside translucent veined skins, its roots ending in small cloven hooves"),
 ("ashwing_matriarch", "Ashwing Matriarch", "a giant pale moth pinned to a specimen board with long iron pins, its abdomen a swollen folded nursery of tiny legs, its wings torn black-and-bone funeral lace, one wing dissected open to show fine bird bones"),
 "an engraved barren salt marsh with a distant ruined windmill and a great deal of empty paper sky",
 "an engraved surveyor's plot drawn on aged parchment, square plots of marsh divided by ink lines, the four grey blocks become engraved tree stumps")

angle(3, "blackwood", "Blackwood", INK,
 "A hand-carved black and white woodcut print, bold gouged white lines cut out of solid black ink, visible wood grain, uneven hand-pressed ink on cream rag paper, one single spot colour of dried ox-blood red, medieval folk-horror broadside",
 ("The Door-Wolf", "a gaunt starving wolf standing in profile whose ribcage has been replaced by a small weathered wooden cottage door, standing ajar, with rows of teeth and pure blackness behind it"),
 ("The Long Sleeve", "a row of five straw scarecrows joined together by one enormously long shared coat sleeve, walking as one creature across a stubble field, crows bursting out of their necks where heads should be"),
 ("bellback_pilgrim", "Bellback Pilgrim", "a hunched beast crawling on four long bony limbs beneath an enormous cracked iron church bell, inside the dark mouth of the bell hang dozens of long arms used as clappers"),
 "a bare thorn forest at the edge of a stubble field",
 "a carved printing block with square fields cut into it, the four grey blocks become carved tree stumps")

angle(4, "drowned-ink", "Drowned Ink", INK,
 "Loose ink wash painting on damp rice paper, wet black ink bleeding and blooming into mist, dry-brush strokes, enormous misty emptiness, one tiny seal-red mark, restrained and ominous",
 ("The Rainheron", "an enormous heron made out of falling black rain, dozens of thread-thin legs, its body dissolving into drips and spatter, its head only one long brushstroke of beak, taller than the reeds around it"),
 ("The Mountain That Breathes In", "a misty mountain ridge that is really the spine of a colossal sleeping beast, pine trees growing as its bristles, one enormous wet eye half open in the cliff, a tiny ferry boat passing below"),
 ("sluice_horror", "Sluice Horror", "a colossal eel-bodied river beast rearing out of black water, its body one single wet brushstroke, trailing whiskers like bleeding ink, a needle-toothed jaw, broken sluice gates tangled around its neck"),
 "a misty marsh with a few reeds and black still water",
 "pale square stepping stones of paper-white separated by lines of black ink-water, mist at the edges, the four grey blocks become dark mossy rocks painted in wet ink")

angle(5, "ochre", "Ochre", INK,
 "Paleolithic cave painting in red ochre, charcoal black and blown manganese pigment on rough curved limestone, scratched outlines, hand stencils, low raking firelight across real rock texture",
 ("The Herd That Is One", "a gigantic beast made of a whole running herd smeared into one body, dozens of overlapping deer legs, many bison and horse heads along its flank, enormous branching antlers spreading across the whole width of the stone"),
 ("The First Hunter", "a towering charcoal stick-thin hunter figure with a deer skull head and thirty arms each raising a spear, surrounded by red hand stencils, its limbs stretched across the cracks in the rock as if pulling itself out of the wall"),
 ("flint_tusk", "Flint Tusk", "a monstrous boar painted in charcoal and red ochre, bristles made of real flint shards pushed out of the rock, eight running legs, long curved white tusks, spears stuck in its side"),
 "a curved limestone cave wall used as the stage, handprints near the edges, charcoal ground line",
 "a rough limestone cave floor with a square grid painted in red ochre lines, the four grey blocks become short stalagmites, creatures look like cave paintings peeling up off the stone")

angle(6, "wrong-saints", "Wrong Saints", HOLY,
 "Cracked medieval egg tempera painting on an old wooden panel with worn gold leaf, stiff elongated figures, ochre, deep madder red and dark lapis, flaking gesso, craquelure, candle-soot stains, the holy image of a religion that never existed",
 ("The Nested Saint", "a headless robed monster, impossibly tall and narrow: above its empty collar there is nothing but a large gold disc ringed with rows of real human teeth; its dark robes are pulled open like two curtains, and inside its hollow body stands a smaller headless robed figure with its own disc of teeth, and inside that one an even smaller one; six long black-fingered hands raised stiffly"),
 ("The Seraph of Hinges", "a floating monster made entirely of folding painted altarpiece panels joined by iron hinges, opening like many wings, a single staring painted eye on every panel, thin gilded bird legs dangling beneath"),
 ("spore_cantor", "Spore Cantor", "a tall fungal choir-saint with three root legs and a layered mushroom canopy as its gold-leafed halo, open organ-pipe throats down its chest singing pale spores, root hands folded in a stiff gesture"),
 "a flat gold leaf sky over stylised stepped barren rocks",
 "a gilded wooden panel tooled with punched square tiles, worn gold leaf and red bole showing through, the four grey blocks become small painted stone shrines",
 "a small stiff medieval survivor painted in simple dark robes, holding a short spear")

angle(7, "leadlight", "Leadlight", HOLY,
 "Medieval stained glass window, thick black lead lines, hand-blown uneven coloured glass in ruby, smoke, bottle green and bone white, glowing backlight against pitch darkness, grime and hairline cracks",
 ("The Rosemaw", "a monstrous walking rose window: a huge round spider-like body of radiating stained glass petals with a ring of glass teeth at the centre, standing on long jointed legs made of black lead, coloured light spilling from it"),
 ("The Lancet Twins", "two very tall narrow robed figures made of stained glass sharing a single leaded cloak, their heads are empty pointed arch windows with stars behind, broken panes drifting loose from their bodies"),
 ("prism_devourer", "Prism Devourer", "a towering praying mantis made of violet and smoke stained glass held together with black lead lines, long scythe forearms of broken glass, a warm amber pane glowing in its abdomen, cracks spreading through its body"),
 "a pitch dark ruined nave where the ground is a band of cracked dark glass",
 "a floor of square stained glass panes set in black lead lines and lit softly from below, the four grey blocks become clusters of upright broken glass",
 "a small lone human survivor made of simple dark brown and white stained glass, holding a short spear")

angle(8, "marginalia", "Marginalia", HOLY,
 "Medieval illuminated manuscript miniature on yellowed vellum, egg-tempera pigments, fine quill outlines, vermilion, malachite green and lapis with small touches of burnished gold, ivy borders, naive medieval proportions, deadpan and sinister",
 ("The Hare Abbot", "a giant upright hare in stained abbot's vestments and a tall pointed hat, calm human eyes, holding a butcher's hook, riding on a huge armoured snail whose shell is a small walled castle bristling with lances"),
 ("The Letter That Eats", "a large ornate decorated initial capital letter whose curling vines are the body of a many-mouthed beast, swallowing tiny monks one by one, its tail running down the whole margin of the page"),
 ("glass_centipede", "Glass Centipede", "a bottle-green dragon-headed centipede of enormous length that runs around the entire page border, dozens of little human hands for legs, biting its own tail around a small painted castle"),
 "flat green hills and a tiny tilted castle beneath a gold and red chequered pattern sky, with a decorated ivy border",
 "a vellum manuscript page ruled into neat square painted tiles of green and ochre, the four grey blocks become tiny tilted castle towers",
 "a small medieval manuscript-style survivor in a plain hood and tunic, holding a short spear")

angle(9, "reliquary", "Reliquary", HOLY,
 "Museum photograph of an extraordinary medieval goldsmith's reliquary, tarnished gilded silver, deep blue and green champleve enamel, rock crystal, carved ivory, garnets, old bone, low key lighting against pure black",
 ("The Ossuary Peacock", "a monstrous peacock built as a walking reliquary, its enormous open tail a fan of gilded jawbones each holding a blue enamel eye, its neck a chain of carved ivory vertebrae, clawed feet of tarnished silver"),
 ("The Censer Medusa", "a floating jellyfish-shaped monster made of one great domed gold incense burner, dozens of hanging chains as tentacles ending in small silver hooks and hands, pale smoke pouring out of its pierced dome"),
 ("reliquary_crab", "Reliquary Crab", "a monstrous crab whose shell is a goldsmith's shrine casket of gilded silver and blue enamel with rock crystal windows showing yellowed bones inside, claws of carved ivory bound in gold filigree, tiny spires along its back, wax seals"),
 "a black marble treasury crypt with a thin line of gold inlay on the floor",
 "polished black marble squares with thin inlaid gold lines, the four grey blocks become small gilded shrine caskets",
 "a small lone human survivor figure carved from dark ivory with a tarnished silver cape, holding a short spear")

angle(10, "threadbare", "Threadbare", HOLY,
 "Antique medieval tapestry and raised stumpwork embroidery, visible warp and weft, thick wool and tarnished metal thread, moth-eaten holes, frayed edges, faded madder red, walnut brown, bone and dull indigo on a very dark ground scattered with small flowers",
 ("The Ravel-Hart", "a great white stag that is half unravelled, its hindquarters trailing away into hundreds of loose threads, weaver's shuttles and bone needles lodged in its neck, empty woven sockets, antlers of twisted gold cord"),
 ("The Darning King", "a tall hunched king stitched together out of many people's old clothes, a crown of long rusted needles, his chest a darned hole with something stitched shut inside it, huge patched mittens dragging thread"),
 ("thorn_seamstress", "Thorn Seamstress", "a tall blank-masked four-armed embroiderer made of cloth and thorn branches, pulling long red threads straight out of the woven background with a giant needle, half of her body still flat tapestry and half of it standing out in raised stitches"),
 "a dark tapestry field of small flowers with stylised woven trees",
 "a quilt of square embroidered patches joined by thick visible stitches, the four grey blocks become raised padded stumpwork trees",
 "a small lone embroidered human survivor in a dark hood, holding a short spear")

angle(11, "grim-diorama", "Grim Diorama", HAND,
 "Macro photograph of an exquisitely hand-painted resin miniature diorama, grim dark fantasy, heavy drybrushing, matte washes, tiny sculpted details, static grass, real dust, shallow depth of field, moody single light from above, black background",
 ("The House on Hounds", "a leaning crooked wooden cottage with a sagging roof, carried on the backs of a dozen skinless-looking grey hounds that are fused together beneath the floorboards, long dog tongues lolling out of its windows and door"),
 ("The Churchyard Snail", "a giant pale wet snail carrying an entire overgrown graveyard hill on its back in place of a shell, tilted tombstones, dead trees and a tiny iron gate, eyestalks ending in small carved angels"),
 ("cinder_colossus", "Cinder Colossus", "a colossal walking furnace of black slag and rusted iron, its belly an open kiln full of dull embers, one arm an enormous coal shovel, small soot-black figures climbing over its shoulders stoking it"),
 "a sculpted muddy moor base with dead grass and a broken fence",
 "sculpted square stone and mud terrain tiles for a tabletop miniature game, the four grey blocks become ruined wall fragments",
 "a small hand-painted miniature of a ragged human survivor in a black hide cape, holding a short spear")

angle(12, "bog-clay", "Bog Clay", HAND,
 "Handmade stop-motion animation puppet on a miniature set, raw dark clay with visible thumbprints, wire, matted real hair, moss and twigs, glass bead eyes, uneasy handmade charm, low moody set lighting, shallow depth of field",
 ("Gobbet", "a squat lumpy pot-bellied clay monster with a mouth far too wide full of little river-pebble teeth, one large and one tiny glass eye, thin wire arms that reach the ground, wet peat dripping from its matted hair"),
 ("The Midwife of Eels", "a very tall thin clay woman in a black bonnet with no face, only a deep thumb-pressed hollow, her wide skirt made entirely of slowly writhing glossy clay eels, holding a wicker basket"),
 ("mire_crown", "Mire Crown", "an enormous fat clay leech with a crown of hollow reeds and twigs pushed into its back, a round mouth ringed with thorns, small wire limbs, glistening wet peat skin covered in fingerprints"),
 "a miniature peat bog set with twig trees, moss and a painted cloth sky",
 "slabs of dark wet clay in a square grid with thumbprints and moss in the seams, the four grey blocks become little stumps made of twigs",
 "a small handmade puppet survivor in burlap wraps and a black felt cape, holding a short twig spear")

angle(13, "knucklebone", "Knucklebone", HAND,
 "Macro photograph of antique carved bone and ivory scrimshaw, every surface incised with fine black-inked engraving, yellowed and cracked with age, polished by handling, dark walnut and worn black leather background, low warm raking light",
 ("Pipjaw", "a snarling hound monster assembled entirely from interlocking carved bone dice of many sizes, black pips for its many eyes, a long jaw of loose rattling dice, joints of knotted sinew cord"),
 ("The Croupier", "a tall elegant faceless figure carved from a single tusk, with six many-jointed arms like folding rulers, each hand raking in little bone dice and tiny carved people, engraved coat, a smooth blank oval head with one drilled pip"),
 ("cairnknuckle", "Cairnknuckle", "a hulking stooped reptilian brute carved from old bone, its knuckles enormous stacked cairn stones of dice, a horned skull head covered in inked scrimshaw engravings of the hunts it has won, holding a serrated jawbone blade"),
 "a worn black leather gaming table stretching away into darkness",
 "a carved antique bone game board with square inlaid tiles, incised black lines and small drilled pips, the four grey blocks become large carved bone dice",
 "a small carved bone game piece of a hooded human survivor holding a short spear")

angle(14, "paper-night", "Paper Night", HAND,
 "Layered cut-paper shadow theatre, intricate black paper silhouettes in several depth layers, backlit by dim amber and cold grey light through translucent tissue, soft shadows between the layers, delicate knife-cut lace detail, sinister fairy tale",
 ("The Crowd in a Coat", "an enormously tall figure in a long buttoned coat, and through the gaps between the buttons dozens of small people can be seen packed inside it, their many hands reaching out of the sleeves and collar, a hat floating above where the head should be"),
 ("The Thicket King", "a huge hunched beast whose antlers spread into an entire forest filling the top of the picture, small birds, nooses and tiny houses hanging in the branches, thin deer legs, a hollow cut-out heart with light behind it"),
 ("carrion_harp", "Carrion Harp", "a giant skeletal crow silhouette whose open wing is a harp strung with fine threads, small hanging figures strung like notes on the strings, a long hooked beak, sharp cut-paper feathers"),
 "layered black paper hills and thorn trees in front of glowing tissue paper",
 "an unfolded pop-up book whose page is ruled into square tiles, black cut-paper scenery standing up from it, the four grey blocks become folded paper tree stumps",
 "a small black cut-paper silhouette of a human survivor in a cape holding a short spear")

angle(15, "wax-cabinet", "The Wax Cabinet", HAND,
 "18th century anatomical wax museum figure photographed in a glass and rosewood cabinet, translucent tinted wax skin, real hair, silk, brass pins, faded velvet, soft window light, clinical and tender and deeply wrong",
 ("The Obliging Patient", "a polite seated gentleman of pale wax in a buttoned silk waistcoat, his torso opened outward like the two doors of a cupboard, and inside are neat shelves of dried flowers, small birds and ticking brass clockwork, his wax face calmly smiling with closed eyes"),
 ("The Hand Orchard", "a small twisted tree modelled in pale wax whose every branch ends in an elegant wax hand, some hands holding ripe wax pears, one hand beckoning, paper labels tied with thread to the fingers"),
 ("wax_revenant", "Wax Revenant", "a tall hooded figure of melting ivory wax whose robe has run and pooled into the floor, beneath the softened surface many smaller sleeping faces of earlier castings are faintly showing through, burnt-out candle wicks along its shoulders, long dripping fingers"),
 "a long dim museum gallery of rosewood cabinets with a worn velvet floor",
 "a museum floor of worn square parquet tiles, the four grey blocks become small glass and rosewood display cabinets",
 "a small wax figure of a ragged human survivor in a black cape, holding a short spear")

angle(16, "pale-noon", "Pale Noon", DARK,
 "Chalky matte gouache painting with fine dry ink hatching, horror in overexposed midday light, bleached salt white, faded skin pink, dusty cream sky, small hard-edged powder-blue shadows, nothing hidden in darkness, silent and sun-struck",
 ("The Noonwife", "a towering inhuman scarecrow-like thing three storeys tall and as narrow and shapeless as a post, bundled in layers of hanging sun-bleached linen sheets tied with twine, its head an oversized smooth round bundle of white cloth with no face, two impossibly long thin cloth arms dragging furrows in the salt, a tiny survivor standing near it for scale, its powder-blue shadow far too large and pointing the wrong way"),
 ("The Washing Line", "a line of huge white bedsheets and empty nightshirts pegged between tall poles, the poles are long stilt legs striding across a salt plain, the wet cloth pressed from behind by the shapes of many bodies that are not there"),
 ("dune_sieve", "Dune Sieve", "a huge sun-bleached beetle the colour of salt and old teeth, its shell built from overlapping thin fan-shaped plates, delicate pink flesh glowing where the noon light shines through it, two enormous combs for jaws sifting tiny bones out of the salt"),
 "a blinding flat white salt plain at noon under a dusty cream sky",
 "square evaporation pans of a bleached white salt works divided by low salt ridges, midday light, the four grey blocks become stacked blocks of cut salt")

angle(17, "drained-sea", "The Drained Sea", DARK,
 "Soft deep oil painting of an abyssal world, blue-black gloom, translucent flesh, drifting marine snow, faint pinpricks of cold bioluminescence, sickly pale rose and bone, the sea floor after the water left but everything still swims",
 ("The Veilmouth", "a colossal gulper eel floating through the air above the sea floor, its mouth a hanging cathedral of thin translucent skin many times larger than its body, and dangling from its tail a tiny glowing lure shaped exactly like a lost person holding out a hand"),
 ("The Whalefall Abbess", "a tall robed figure wearing the entire rotting skeleton of a whale as a trailing cloak, pale tube worms and soft corals growing from the ribs, a smooth featureless blind fish head, praying hands of translucent fin"),
 ("drowned_oracle", "Drowned Oracle", "a huge drifting jellyfish priestess, her bell a cracked bone helm, beneath it a curtain of ink-dark skirts and trailing arms, one pale clouded eye floating inside her transparent body with small fish skeletons turning around it"),
 "a dark dried sea floor of grey silt with the ribs of a shipwreck and drifting particles",
 "silted square deck planks and hatches of a sunken ship on the sea floor, the four grey blocks become barnacled crates")

angle(18, "kindly-garden", "The Kindly Garden", DARK,
 "Lush oil painting in the manner of a 17th century flower still life, velvety black background, overripe peonies and roses, dew, wilting petals and beetles, colours of wine, bruise, cream and moss, beautiful and rotten",
 ("The Bloomhound", "a huge hound made entirely of overgrown peonies, its muzzle a peeled-open blossom with wet petal tongues and rows of ivory thorns, moss for fur, roots trailing from its paws, bees crawling in its empty eye sockets"),
 ("The Kind Espalier", "an old fruit tree trained flat against a garden wall into the exact shape of a person with arms held wide for an embrace, heavy ripe pears split open to show small white teeth, the bark smiling where the head should be"),
 ("root_widow", "Root Widow", "an enormous long-legged spider made of black briar roots, its swollen body a huge half-opened rose the colour of wine packed with pale seeds, thorned legs arched over a carpet of fallen petals, a few small amber eyes among the petals"),
 "a walled garden at dusk, overgrown with enormous wine-dark flowers",
 "a formal garden parterre of square flower beds and gravel squares seen from above, the four grey blocks become clipped box hedges")

angle(19, "carcass-country", "Carcass Country", DARK,
 "Surrealist oil painting on hardboard, painstaking detail, warm ochre and rust haze, soft atmospheric depth, tendon, bone and cartilage used as landscape and architecture, stillness and dread, no gore, no blood",
 ("The Marrow Shepherd", "a tall thin eyeless creature wrapped in a cloak of folded translucent skin, holding a long crooked bone staff, a vertical seam for a face, driving a flock of small round white blind mites"),
 ("The Pilgrim Lung", "a huge sighing sack-shaped creature, a single swollen lung, veined and leathery, walking slowly on five thin wading-bird legs, long hollow bone pipes rising from its back and breathing out pale dust"),
 ("ribcrown", "Ribcrown", "a towering beetle-like creature whose head is a tall crown made of an open ribcage, pale curved horn-like ribs framing an empty glowing hollow, a heavy bronze belly, thin arms holding a bundle of dry grass, tall arched wing cases standing open behind it"),
 "the inside of a dead giant's carcass, ribs rising like cathedral arches over plains of pale fat like snow",
 "square plates of polished cartilage and bone fitted together, warm haze around the edges, the four grey blocks become upright vertebrae")

angle(20, "monolith", "Monolith", DARK,
 "Monumental minimalist surrealism, smooth matte porcelain and wet black stone, dense pale fog, soft overcast light, enormous scale, almost no detail, muted greys with a trace of rust, quiet and inhuman",
 ("The Ninth Angle", "a gigantic kneeling monster made of a few smooth folded planes of matte white porcelain, its body bending at angles that should not fit together, a single narrow doorway-shaped slit of pure black where a face would be"),
 ("The Patient Stair", "a long stone staircase in the fog leading up to nothing, which is really the spine of an enormous smooth creature that has begun to lift itself on hidden legs, its last step a curled porcelain hand"),
 ("rime_burrower", "Rime Burrower", "a colossal worm of smooth pale segmented porcelain rising out of black mirror water in a tall bent arch, no eyes, its face a perfectly round black hole ringed with thin white blades, hairline cracks filled with frost"),
 "a vast shallow plain of black mirror water in dense pale fog",
 "large polished wet black stone squares with thin pale seams in dense fog, the four grey blocks become smooth white porcelain cubes")

angle(21, "arcana", "The Unlucky Arcana", STORY,
 "Ornate tarot-like card illustration, fine metallic gold linework over flat matte black, bone and bruise purple, symmetrical decorative composition with an intricate border, engraved sunbursts and hands, occult and elegant",
 ("The Unpaid", "a towering crowned monster whose shoulders are a pair of great scales, empty hands for eyes, coins sewn into its long skin robe, holding out one enormous open palm, tiny people standing in the pans of the scales"),
 ("The Second Moon", "a heavy cratered pale moon sitting on a throne wearing a small crown, with long thin black wading-bird legs and a slit belly full of drowned birds, a smaller frightened moon hiding behind it"),
 ("curse", "Curse", "a tall bandaged masked figure standing inside a circle of her own unwinding wrappings, the linen strips written with gold lines and tightening around a dozen floating severed shadows, a gold bird-of-prey mask, purple smoke forming a second pair of hands"),
 "a flat black night with engraved gold stars and a thin gold horizon line",
 "a spread of square face-down fortune-telling cards laid edge to edge, each black with a small gold line pattern, the four grey blocks become short stacks of cards",
 "a small lone human survivor drawn in fine gold and bone linework, holding a short spear")

angle(22, "plague-theatre", "The Plague Theatre", STORY,
 "Painted scene of a decaying baroque theatre stage, creatures as actors in costumes that are not costumes, painted canvas scenery flats, footlights glowing from below, heavy black and wine-red curtains, cracked papier-mache masks, dramatic gouache and ink",
 ("The Understudy", "a tall limp actor in an enormous white ruff and faded striped costume with nothing inside it, a rack of a dozen different papier-mache masks swaying on long stalks from its collar, strings pulling its limbs downward from beneath the stage floor"),
 ("The Orchestra Pit", "a vast dark creature filling the pit in front of a stage, its back a rising hill of bent backs in tailcoats, its many arms made of violin necks and bows, a conductor's white gloves at the end of two long tongues"),
 ("venom", "Venom", "a tragic plague apothecary as a stage actor, ragged feathered black cloak spread like wings, a cracked long-beaked half mask pushed up on his dark hair, holding a glowing green glass bottle up at arm's length, painted poison flowers on wooden sticks behind him"),
 "a wooden stage seen straight on from the audience, painted canvas forest scenery behind, footlights along the front edge",
 "a wooden theatre stage floor divided into square trapdoors, seen from a high box seat, curtains at the sides, the four grey blocks become wooden prop crates",
 "a small ragged actor playing a human survivor in a black cape, holding a short prop spear")

angle(23, "ghost-plate", "Ghost Plate", STORY,
 "1860s wet-plate collodion tintype photograph, silver-black tones, chemical swirls and peeling emulsion at the edges, scratches, very shallow focus, long exposure blur on anything that moved, documentary evidence of something impossible",
 ("The Sitter", "a formally dressed person-shaped thing seated on a studio chair for a portrait, its head a blurred smear of many overlapping heads that would not hold still, six perfectly sharp hands folded neatly in its lap"),
 ("The Surveyors", "two very tall figures in long black coats and flat hats standing on a moor, their three wooden legs are the legs of a camera tripod, dark cloths over their heads, a single glass lens looking out from under each cloth"),
 ("hollowseed_whelp", "Hollowseed Whelp", "a heavy hippo-like hairless beast standing in a muddy farmyard, a split seed husk growing out of its back with three long stems, a too-wide mouth of blunt human-like teeth, blurred farmers holding it on ropes"),
 "a bleak open moor with a blurred horizon",
 "a photographed model table of square turf plots pegged out with surveyor's string, the four grey blocks become small standing stones",
 "a small ragged human survivor in a black cape, photographed standing very still, holding a short spear")

angle(24, "night-parade", "Night Parade", STORY,
 "Old Japanese woodblock print style, bold carved contour lines, flat muted indigo, charcoal and grey-green with soft gradients, visible wood grain, a single persimmon accent, patterned textiles, a haunted night procession",
 ("The Kettle Bride", "a giant black iron tea kettle walking on two long crane legs, thick wet black hair pouring out from under its lid and trailing far behind it, white steam curling into the shape of grasping hands, a red wedding cord tied around its handle"),
 ("The Borrowed River", "an enormous old carp demon whose long body is a flowing river, small bridges, reeds and fishing boats still crossing its back, long rope whiskers, swimming through the night sky above dark village roofs"),
 ("reef_breaker", "Reef Breaker", "a colossal crab-turtle sea beast rising beneath a huge curling wave, its shell a jagged island with pine trees and barnacles, long red seaweed hair, a wide ring of teeth beneath the shell, tiny boats sliding away"),
 "a dark riverbank with a patterned night sky and a thin moonless horizon",
 "square flooded rice paddies divided by narrow earth paths at night, the four grey blocks become small mossy stone markers",
 "a small wandering human survivor in a straw cape and dark wraps, holding a short spear")

angle(25, "house-of-ruff", "The Court of Ruin", STORY,
 "Formal 17th century baroque oil portrait, deep brown-black background, strong chiaroscuro light from the left, cracked varnish, sumptuous lace, velvet and pearls, painted with complete dignity, monstrous nobility",
 ("The Dowager Leech", "an enormous pale grey leech seated upright in a carved chair as a noble dowager, vast starched white lace ruff, black velvet gown and heavy ropes of pearls, her head only a smooth wet tapering leech with a round ring of tiny teeth, a small embroidered handkerchief in a gloved hand"),
 ("The Lord Chamberlain", "a very tall courtier in a black doublet with a white ruff, a long bare heron-like neck folding twice before it reaches a tiny powdered head with no eyes, his open ribs used as a rack for dozens of iron keys"),
 ("silk_regent", "Silk Regent", "a pale mantis-like insect queen seated for her royal portrait, a gown and train of spun web and wine-red silk, a tall lace collar made of spider thread, long thin folded arms holding a jewelled egg, her courtiers wrapped in cocoons behind her"),
 "a dark palace gallery with tall draped windows and a polished floor",
 "a black and bone chequered marble palace floor, the four grey blocks become short broken marble columns",
 "a small ragged human survivor in a black cape, holding a short spear")

assert len(A) == 25 and len({x['slug'] for x in A}) == 25
