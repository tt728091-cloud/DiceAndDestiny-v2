// What a blade leaves on a body: a gash where the plane of its swing meets the surface, so that it runs over folds and round limbs
// of any body. Blunt where the blade went in, thin where it left; dark inside, with parted pale lips, short pen strokes beside it,
// and on flesh it bleeds and runs down; bone, brass and cloth are only scored.  Included by harm.gdshaderinc; ../ink_harm.gd sets it.
const int GASHES = 10;
uniform int gashes = 0;
uniform vec4 gash_at[GASHES];   // its middle on the body at rest, half its length
uniform vec4 gash_way[GASHES];   // along the blade's way, half its width where it is widest
uniform vec4 gash_out[GASHES];   // out of the body, towards the blade; how deep it went
uniform float gash_left[GASHES];   // how much of its wound is still open 0..1: it knits from the ends, a pale seam behind it
uniform vec4 gash_is[GASHES];   // how far it is open 0..1, how wet 0..1, how far it has run down 0..1, its luck
float gash_luck(float n) { return fract(sin(n * 78.233) * 43758.5453); }
vec3 gashed(vec3 c, vec3 at, float flesh, float shine) {
	vec3 right = dFdx(at), down = dFdy(at); float dot_ = max(length(right), length(down));   // one dot of the picture, on the body
	vec3 n = cross(right, down); n /= max(length(n), 1e-12);   // which way the surface lies here; the models' own normals cannot be relied on
	vec3 fresh_blood = mix(vec3(.016), vec3(.090, .0075, .0045), col), dry_blood = mix(vec3(.007), vec3(.042, .0080, .0050), col);
	for (int i = 0; i < gashes; i++) {
		vec3 d = at - gash_at[i].xyz; float half_ = gash_at[i].w; float deep = dot(d, gash_out[i].xyz);
		if (dot(d, d) > half_ * half_ * 3.2 || deep < -gash_out[i].w) continue;
		vec3 way = gash_way[i].xyz, out_ = gash_out[i].xyz, over = cross(out_, way); over *= over.y < 0.0 ? -1.0 : 1.0; float open_ = gash_is[i].x, wet = gash_is[i].y, luck = gash_is[i].w;
		float a = dot(d, way) / half_; float s = a * .5 + .5; float grain = textureLod(harm_sheet, vec2(s * .33 + luck, luck * 3.7), 1.0).b - .5; float fine = textureLod(harm_sheet, vec2(s * 1.1 + luck, luck * 5.1), 0.0).b - .5;
		float slant = length(over - n * dot(over, n)); float skims = smoothstep(.20, .50, slant) * smoothstep(.45, .12, shine); slant = max(slant, .35); float e = (dot(d, over) + half_ * .10 * (a * a - .3) + grain * gash_way[i].w * 1.5) / slant; float there = skims * step(0.0, s) * step(s, 1.0) * smoothstep(open_ * 1.1, open_ * 1.1 - .10, s);
		float w = gash_way[i].w * 1.75 * pow(clamp(s, 0.0, 1.0), .38) * pow(clamp(1.0 - s, 0.0, 1.0), .72) * (1.0 + fine * .7) * there; float left = gash_left[i]; float knit = left > .999 ? 0.0 : smoothstep(left - .07, left + .05, abs(a + .10 * fine)); w *= (1.0 - knit) * mix(.55, 1.0, left); float least = dot_ * 1.7; float x = e / max(w, least); float thin = clamp(w / (least * .38), 0.0, 1.0);   // seen small it is drawn bolder, never thinner than a pen line
		float soft = clamp(dot_ * .8 / max(w, least), .05, .5);
		// Beside it the skin is dragged and bruised: pen strokes across the cut, longer on the upper side.
		float beside = abs(e) / (gash_way[i].w * (3.6 + 2.0 * fine)); float stroke = smoothstep(.62, .42, abs(fract(a * half_ * 46.0 + e * 9.0 + grain * 2.0) - .5) * 2.0) * smoothstep(1.0, .25, beside + .55 * gash_luck(floor(a * half_ * 46.0 + e * 9.0 + grain * 2.0) + luck * 91.0));
		float light = dot(c, vec3(.2126, .7152, .0722)); float near_ = there * smoothstep(0.0, .10, s) * smoothstep(1.0, .86, s) * (1.0 - knit);
		c = mix(c, light * mix(vec3(.60), vec3(.66, .34, .28), col), smoothstep(.50, .10, beside) * .40 * near_ * flesh * clamp(1.5 - dot_ * 55.0, 0.0, 1.0)); c *= 1.0 - .70 * stroke * near_ * clamp(1.5 - dot_ * 55.0, 0.0, 1.0);
		// What ran down from it: narrow, from the lower lip, each to its own length, with a drop at the end.
		vec3 level = normalize(cross(vec3(0.0, 1.0, 0.0), out_)), up = cross(out_, level); float h = dot(d, level), v = dot(d, up), lean = dot(way, level); float cell = gash_way[i].w * 2.6;
		for (int k = -1; k <= 1; k++) {
			float id = floor(h / cell) + float(k); float mid = (id + .5 + .6 * (gash_luck(id * 3.1 + luck * 17.0) - .5)) * cell; float from = mid / (lean * half_); if (abs(from) > min(.86, left) || gash_luck(id * 1.7 + luck * 29.0) > .55 || from * .5 + .5 > open_ * 1.1) continue;
			float long_ = half_ * (.10 + .85 * pow(gash_luck(id * 5.3 + luck * 41.0), 2.2)) * gash_is[i].z * left; float below = from * half_ * dot(way, up) - v; float u = below / max(long_, 1e-4); if (u < -.3 || u > 1.05) continue;
			float wide_ = max(gash_way[i].w * (.20 + .16 * gash_luck(id * 7.9 + luck)) * mix(1.0, .55, clamp(u, 0.0, 1.0)) + gash_way[i].w * .20 * smoothstep(.80, .95, u) * smoothstep(1.05, .95, u), dot_ * .55); float bend = (textureLod(harm_sheet, vec2(v * .9 + id * .37, luck), 1.0).b - .5) * cell * .35 * clamp(u * 2.0, 0.0, 1.0);
			float run = smoothstep(wide_ + dot_ * .6, wide_ - dot_ * .4, abs(h - mid - bend)) * smoothstep(-.25, 0.0, u) * smoothstep(1.05, .98, u) * clamp(gash_way[i].w * .30 / dot_, 0.0, 1.0); vec3 tone = mix(dry_blood, fresh_blood, wet * .8); tone += vec3(.20, .17, .15) * wet * smoothstep(.55, .25, abs((h - mid - bend) / wide_ + .35)) * .6;
			c = mix(c, tone, run * mix(.0, .94, flesh));
		}
		// Where it has closed: a thin pale seam, puckered across, that goes with the last of the wound.
		float seam = knit * there * smoothstep(0.0, .30, left) * smoothstep(0.0, .06, s) * smoothstep(1.0, .94, s); float thread = max(gash_way[i].w * .30, dot_ * .75); float pucker = smoothstep(.55, .30, abs(fract(a * half_ * 34.0 + luck) - .5) * 2.0) * smoothstep(thread * 3.4, thread * 1.2, abs(e));
		c *= 1.0 - .50 * seam * max(pucker, smoothstep(thread * 2.2, thread * 1.1, abs(e)) * .6); c = mix(c, mix(vec3(.50), mix(vec3(.46, .43, .37), vec3(.40, .27, .225), flesh), col), seam * smoothstep(thread, thread * .45, abs(e)) * .85);
		// Its lips, parted and pale, broken here and there; the lower one catches the light.
		float lip = smoothstep(1.0 - soft, 1.0 + soft, abs(x)) * smoothstep(1.34 + soft * 1.6 + fine * .8, 1.06 + soft, abs(x)) * smoothstep(.02, .12, s) * smoothstep(1.0, .90, s) * thin; float lit = (x < 0.0 ? 1.0 : .38) * (.45 + .9 * smoothstep(-.12, .10, fine));
		c = mix(c, mix(vec3(.66, .64, .59), mix(vec3(.56, .52, .45), vec3(.33, .235, .195), flesh), col) * lit, clamp(lip * .92 * there * lit * 1.3, 0.0, 1.0));
		// Inside: black under the upper edge; in flesh the lower side is raw, its fibres run across, and it glistens while it is fresh.
		float inside = smoothstep(1.0 + soft, 1.0 - soft, abs(x)) * thin * there; float slope = smoothstep(.15, -.80, x); float fibre = .35 + 1.0 * smoothstep(.35, .75, textureLod(harm_sheet, vec2(a * half_ * 3.1 + luck, x * .06), 0.0).b);
		vec3 raw = mix(dry_blood * 1.2, fresh_blood * 1.5, wet) * fibre * slope * flesh + vec3(.0022, .0019, .0018); raw += vec3(.55, .47, .42) * wet * flesh * smoothstep(.16, .05, abs(x + .52 + fine * .35)) * smoothstep(.50, .62, fine + .5 + grain * .5);
		c = mix(c, raw, inside);
	}
	return c;
}
