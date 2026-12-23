class_name Schemes extends RefCounted
## Every colour version is one 32x16 picture: a column for each part of the body, running from the part's root to its tip.
const N := ["skin", "meat", "eyes", "bone", "teeth", "claws", "crown", "bowl", "roots", "brass", "orb", "water", "cape", "gown", "hair", "kelp", "chain"]
static var cache := {}
static func c(h: String, a := 1.0) -> Color: var q := Color(h); q.a = a; return q
static func tex(d: Dictionary, names: Array = N) -> ImageTexture:
	var im := Image.create(32, 16, false, Image.FORMAT_RGBA8); im.fill(Color(1, 1, 1, 0))
	for k: String in d:
		var i := names.find(k); var a: Array = []
		for s: String in str(d[k]).split(" "): var p := s.split("*"); a.append(c(p[0], float(p[1]) if p.size() > 1 else 1.0))
		for y in 16: var f := y / 15.0 * (a.size() - 1); var j := clampi(int(f), 0, maxi(a.size() - 2, 0)); im.set_pixel(i, y, (a[j] as Color).lerp(a[mini(j + 1, a.size() - 1)], f - j))
	return ImageTexture.create_from_image(im)
const S := {
	"white": {colour = 0.0},
	"thread": {colour = 0.0, blood = .30},
	"drenched": {colour = 0.0, blood = .86},
	"gilded": {crown = "e8a72a d98a1c f2c040", bowl = "e0982a f0bc4a", brass = "e2a02c", chain = "d9a040", orb = "58d838 a8f060", eyes = "f0e8c0*.4", glow = .55, glow_col = "7dff4a"},
	"tide": {roots = "ffffff*0 8fd0cc 1f9aa0 0d5f7a", cape = "ffffff*0 b8dcd8*.6 3a9ea0", gown = "ffffff*0 6cb4b4", hair = "ffffff*0 ffffff*0 86c4c4", skin = "ffffff*.0 a8d4d0*.7", orb = "ff7a2a ffb060", crown = "ff8a3a ffa050", brass = "ff8a3a", bowl = "ff9a4a", shade_col = "a8c0cc", glow = .4, glow_col = "ff8a30"},
	"drowned": {skin = "c8d4b0 9ab890 6f8a86", meat = "b8283a", eyes = "e8f0e0*.5", bone = "e8d8b0", teeth = "f0e0b0", claws = "4a3a38", crown = "d9921e f0b838", bowl = "c47a24 e0a040", roots = "8a3444 c84a50 e08070 f0b0a0", brass = "d69a2a", orb = "4ed82a b0f850", water = "3aa090", cape = "2a7a72 1f5f66 184a58", gown = "a88a5a 7a6a4a", hair = "ffffff*0 d8e4dc*.8 a0c0b4", kelp = "4a8a3a 2f6a3a", chain = "a88050", shade_col = "a0b0c4", glow = .5, glow_col = "7dff4a"},
	"bruise": {skin = "e0c8e0 b890d0 7a4aa8", meat = "d02060", eyes = "f8f0a0*.7", bone = "f0e0c0", teeth = "f8e8a0", claws = "3a2050", crown = "f0c830 f8e070", bowl = "d8a030", roots = "5a2a90 9a3aa8 e05a98 f8b060", brass = "f0c040", orb = "f8e030 fff090", water = "9050c0", cape = "3a3a98 5a3a9a 9a4aa0", gown = "c060a0 7a4098", hair = "ffffff*0 e8d8f4 b0a0e0", kelp = "a0b840", chain = "b090a0", shade_col = "a898d0", ink_col = "140a20", glow = .45, glow_col = "fff040"},
	"carnival": {skin = "f8e8d0*.5 ffc890 ff7a6a", meat = "f02850", eyes = "30d0e0", bone = "fff0c0", teeth = "ffe060", claws = "2030a0", crown = "ff9010 ffd020", bowl = "f04080 ff80a0", roots = "e01870 ff4a80 ff9a30 ffe040", brass = "ffc020", orb = "20e0c0 90fff0", water = "20c0d8", cape = "00a8b0 1078c8 3040b8", gown = "f8b020 f06030", hair = "ffffff*0 a0e8f0 40b0e8", kelp = "80d030", chain = "f0a030", shade_col = "b8a0e0", ink_col = "120a24", glow = .5, glow_col = "40ffe0"},
	"ember": {skin = "f0e0c8*.4 f0b080 d85030", meat = "a01010", eyes = "ffd040", bone = "f0d0a0", teeth = "f8d8a0", claws = "300c08", crown = "f0a020 ffd060", bowl = "a03018 e06820", roots = "30100c 8a1c10 e04810 ffa820", brass = "e08020", orb = "ffb010 ffe880", water = "f06010", cape = "4a1a18 7a1c14 c83a10", gown = "6a3a28 9a4a20", hair = "ffffff*0 f0d0b0 e08040", kelp = "603018", chain = "a06030", shade_col = "c89890", ink_col = "1c0806", glow = .7, glow_col = "ffb030"},
	"reef": {skin = "d0f0e8*.7 80d8d0 2090b8", meat = "f04070", eyes = "ffe0f0*.4", bone = "f0e0d0", teeth = "f8f0d0", claws = "102060", crown = "f07060 f8a080", bowl = "e05878 f8a090", roots = "1840a0 2070d0 30c0c8 f070b0", brass = "f0a070", orb = "f060d0 ffb0f0", water = "2090e0", cape = "103880 1858a0 20a0a8", gown = "3060a0 40a0a0", hair = "ffffff*0 c0f0e0 50c8b0", kelp = "30b070", chain = "80a0b0", shade_col = "90a8e0", ink_col = "060c28", glow = .55, glow_col = "ff70e0"},
	"altar": {skin = "f0e4d0*.6 e8d0b0", meat = "c01818", eyes = "ffffff*0", bone = "f0e0c0", teeth = "f0e4c0", claws = "281818", crown = "e8a818 f8d048", bowl = "e8a818 f8d048", roots = "b81820 d83020 e86030", brass = "e8b020", orb = "2060e0 80b0ff", water = "c01020", cape = "1830a0 1838b0 2048c0", gown = "c01c24 a81820", hair = "ffffff*0 f0e8d8*.5", kelp = "207050", chain = "e0a820", shade_col = "a8a8c8", glow = .4, glow_col = "70a8ff"},
	"night": {colour = 0.0, paper = "14161c", shade_col = "8890a8", ink_col = "e6eaf0", line_col = "aeb8c8", glow = .9, glow_col = "7dff4a", orb = "58d838", inv = 1.0},
}
## the giant: skin runs from body to hands and feet, hair from the scalp to the floor
const SA := {
	"white": {colour = 0.0},
	"thread": {colour = 0.0, blood = .26},
	"drenched": {colour = 0.0, blood = .72},
	"gilded": {bone = "e09a20 ffd050", hair = "ffffff*0 ffffff*0 f4d890 e8a828 c87818", gown = "6a4a20"},
	"tide": {hair = "ffffff*0 e0f0ec*.6 78c8c8 1e8aa0 0c4a70", skin = "ffffff*0 d0e4e0*.6 70b0b8", gown = "28647a", bone = "f0e4c8*.6", shade_col = "a4bccc"},
	"drowned": {skin = "d0d8b8 a0b890 688a80", hair = "f0ecd8*.6 c8d8b0 80a878 3a7a58 1c4a44", gown = "7a2c30 5a2028", bone = "e8c878 f0d898", shade_col = "a0b0c0"},
	"bruise": {skin = "e8d4f0 b898d8 6a3a9a", hair = "fff4c0*.5 f8d8a0 f0a0a8 c05aa0 5a2a88", gown = "2a2a80", bone = "f0c030 f8e080", shade_col = "a898d0", ink_col = "140a20"},
	"carnival": {skin = "fff0e0*.4 ffc8a0 f0584a", hair = "ffe040 ffa030 ff5a70 d030a0 5038c8 20a8d8", gown = "00a098 0880b0", bone = "3050d0 60a0f0", shade_col = "b8a0e0", ink_col = "120a24"},
	"ember": {skin = "e8dcd0*.6 d8a890 a02c18", hair = "ffffff*0 f8e0b0 ffb030 e85010 8a1408 200806", gown = "401410 7a2010", bone = "f0a030 ffd870", shade_col = "c89890", ink_col = "1c0806"},
	"reef": {skin = "d8f4ee*.7 80d0d0 2878b0", hair = "ffe8f0*.6 f8a8c0 f06a90 9050c0 2848b0 1a90b0", gown = "183880", bone = "f8b090 ffe0c0", shade_col = "90a8e0", ink_col = "060c28"},
	"altar": {skin = "f4e8d8*.6 ecd4b0", hair = "fff0c8*.5 f8dc80 e8b020 c88810", gown = "1838b0 2050c8", bone = "c81820 e04030", shade_col = "a8a8c8"},
	"night": {colour = 0.0, paper = "14161c", shade_col = "8890a8", ink_col = "e6eaf0", line_col = "aeb8c8", inv = 1.0},
}
## the pilgrim: other parts, same 32x16 picture
const NP := ["skin", "tunic", "wraps", "wood", "breeches", "boots", "leather", "-", "-", "steel", "-", "-", "cloak", "skirt", "ribbon"]
const SP := {
	"white": {colour = 0.0},
	"thread": {colour = 0.0, blood = .34},
	"drenched": {colour = 0.0, blood = .74},
	"gilded": {steel = "f0b830 ffdc70", leather = "c88020", wood = "9a6a30"},
	"tide": {skin = "f0d8c0", tunic = "a8c8c8", wraps = "f0ece0*.6", wood = "7a6a58", breeches = "5a7a80", boots = "2c4a54", leather = "8a5a3a", steel = "c0dce0", cloak = "3aa0a8 1a7a90 0c4a68", skirt = "2a6a7a 1a4a60", ribbon = "f08030"},
	"drowned": {skin = "e8c8a0", tunic = "a89870", wraps = "f0e4c4", wood = "8a5a30", breeches = "6a6450", boots = "5a3a24", leather = "9a5a2a", steel = "c8d4d0", cloak = "3a6a4a 2a5a44 1c4438", skirt = "8a4028 6a2c20", ribbon = "d8a030"},
	"bruise": {skin = "f0d0c0", tunic = "c0a0d8", wraps = "f4ecd8", wood = "5a3a50", breeches = "5a4a80", boots = "2c1e48", leather = "a05070", steel = "e0d8f0", cloak = "9a4ab0 6a2c98 3c1a70", skirt = "c04888 8a2a78", ribbon = "f8d840", ink_col = "140a20", shade_col = "a898d0"},
	"carnival": {skin = "ffd0a8", tunic = "ffe080", wraps = "ffffff*0", wood = "3048c0", breeches = "20a0b0", boots = "302070", leather = "f07020", steel = "ffd840", cloak = "ffb020 ff6038 e02868", skirt = "00a8a0 0870b8", ribbon = "40e0d0", ink_col = "120a24", shade_col = "b8a0e0"},
	"ember": {skin = "f0c8a0", tunic = "6a3828", wraps = "e8d0a8", wood = "4a2418", breeches = "4a2c28", boots = "281210", leather = "b0501c", steel = "ffc050 fff0c0", cloak = "3a1816 8a2014 e85818", skirt = "c04014 f09028", ribbon = "ffd040", ink_col = "1c0806", shade_col = "c89890"},
	"reef": {skin = "f8d0c0", tunic = "80d8d0", wraps = "fff0e8*.6", wood = "a05868", breeches = "2868a8", boots = "142c68", leather = "f08878", steel = "b0f0f0", cloak = "2050a8 2888c0 40c8c0", skirt = "f06888 c04890", ribbon = "ffe070", ink_col = "060c28", shade_col = "90a8e0"},
	"altar": {skin = "f0d0b0", tunic = "f8f0e0*.5", wraps = "f0e4c8", wood = "8a4a20", breeches = "1c3070", boots = "501818", leather = "e0a020", steel = "f8e8b0", cloak = "c81c24 b01420 801020", skirt = "2048b8 183090", ribbon = "f0c030", shade_col = "a8a8c8"},
	"night": {colour = 0.0, paper = "14161c", shade_col = "8890a8", ink_col = "e6eaf0", line_col = "aeb8c8", inv = 1.0},
}
static func get_scheme(_n: String, s: String) -> Dictionary:
	if cache.has(_n + s): return cache[_n + s]
	var names: Array = NP if _n == "pilgrim" else N; var d: Dictionary = SA[s] if _n == "apology" else SP[s] if _n == "pilgrim" else S[s]; var p := {}; var r := {colour = d.get("colour", 1.0), blood = d.get("blood", 0.0), glow = d.get("glow", 0.0), inverse = d.get("inv", 0.0), ink_col = Color(d.get("ink_col", "050405")), paper = Color(d.get("paper", "edebe2")), shade_col = Color(d.get("shade_col", "c2c2c8")), glow_col = Color(d.get("glow_col", "7dff4a"))}
	if d.has("line_col"): r.line_col = Color(d.line_col)
	for k: String in d:
		if names.has(k): p[k] = d[k]
	r.tex = tex(p, names); cache[_n + s] = r; return r
