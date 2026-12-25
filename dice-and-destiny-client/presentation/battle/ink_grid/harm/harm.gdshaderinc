// What a blow leaves on a body: any body, for every skin includes this (../ink_harm.gd sets it). A blade's cuts are in
// gash.gdshaderinc, what the creatures of the sea leave in brine.gdshaderinc. A fire chars the surface into black plates, the cracks between them glow with their heat, and the
// burning creeps round from the side the fire came from. All of it is worked out from where a spot lies on the body at
// rest, so that it stays on the skin in every pose, and it needs nothing drawn for the single creature.
uniform float harm = 0.0;   // 0: not burnt, and nothing below is worked out
uniform vec4 harm_middle = vec4(0.0, 1.0, 0.0, 1.0);   // the middle of the body and how far it reaches, at rest
uniform vec3 harm_from = vec3(0.0, 0.0, 1.0);   // towards the fire, as seen from the body at rest
uniform float harm_spread = 0.0;   // how far round the burning has come, 0 .. 1
uniform float harm_heat = 0.0;   // its hottest cracks, thousands of kelvin
uniform float harm_char = 0.0;   // how black the burnt part is
const int HARM_MARKS = 12;
uniform vec4 harm_marks[HARM_MARKS];   // what stays: where on the body at rest, and how far it reaches
uniform float harm_set[HARM_MARKS];   // how much of each is there yet, 0: none
uniform float harm_beat = 0.0;
uniform sampler2D harm_sheet : filter_linear_mipmap_anisotropic, repeat_enable;   // R cracks, G the plates in pen, B uneven grain
#define HAS_COL
#include "../fireball/heat.gdshaderinc"
// What a spot is made of: x flesh, y metal, z cloth, the rest is bone, horn and shell; w how pale it is painted. A model can bring its
// own map of that (stuff.res in its folder); one without is judged by its paint: yellow and strong is brass, light and warm is bone.
uniform sampler2D stuff : filter_linear_mipmap; uniform float sorted = 0.0;
vec4 made_of(vec3 painted, vec2 uv) {
	float light = dot(painted, vec3(.2126, .7152, .0722)); float strong = max(painted.r, max(painted.g, painted.b)); float warm = (painted.r - painted.b) / max(strong, .001); float fair = smoothstep(.09, .26, light);
	if (sorted > .5) return vec4(texture(stuff, uv).rgb, fair);
	float brass = smoothstep(.62, .78, warm) * smoothstep(.06, .14, light) * step(painted.r * .50, painted.g); return vec4((1.0 - smoothstep(.10, .24, light) * smoothstep(.10, .24, warm)) * (1.0 - brass), brass, 0.0, fair);
}
float burnt_side(float side, float spread) { return smoothstep(0.0, .22, side - mix(1.15, -.95, spread)); }
vec3 burned(vec3 c, vec3 at, vec3 n) {
	vec3 w = pow(abs(n) + .001, vec3(4.0)); w /= w.x + w.y + w.z; vec3 q = at * .66;
	vec3 s = texture(harm_sheet, q.zy).rgb * w.x + texture(harm_sheet, q.xz + .37).rgb * w.y + texture(harm_sheet, q.xy + .71).rgb * w.z;
	float grain = texture(harm_sheet, q.xy * .45 + q.zz * .29).b; float fine = texture(harm_sheet, q.xy * 1.9 + q.zz * 1.3).b; float light = dot(c, vec3(.2126, .7152, .0722));
	// What stays of it: marks with ragged edges, each drawn out upwards, as soot goes. `near`: 0 in the middle of the nearest one, 1 at its edge.
	float near = 9.0; float uneven = (grain - .5) * .55 + (s.b - .5) * .55 + (fine - .5) * .5;
	for (int i = 0; i < HARM_MARKS; i++) { if (harm_set[i] < .001) continue; vec3 d = at - harm_marks[i].xyz; d.y *= d.y > 0.0 ? .66 : 1.25; near = min(near, length(d) / harm_marks[i].w + uneven + (1.0 - harm_set[i]) * 1.4); }
	// While it burns, more than that is black; it falls off again towards the marks.
	vec3 r = (at - harm_middle.xyz) / harm_middle.w; float ragged = (grain - .5) * .9 + (s.b - .5) * .40; float towards = dot(r, harm_from) * .70 + dot(n, harm_from) * .32;
	float now = burnt_side(towards + ragged, harm_spread) * step(.001, harm_spread) * smoothstep(0.0, .30, harm_char * 1.5 - clamp((near - .9) * .55, 0.0, 1.2));
	float burnt = smoothstep(1.05, .93, near); float sooty = smoothstep(1.38, .95, near); float singed = smoothstep(1.60, 1.15, near); float cold = 1.0 - now * smoothstep(.9, 1.7, harm_heat);
	// The drawing stays readable: singed brown, then grey under soot, and on the black only its own strokes are left.
	c = mix(c, light * mix(vec3(.62), vec3(.98, .58, .32), col), singed * .75); c = mix(c, light * vec3(.30, .27, .245), sooty * .9);
	float strokes = min(light * 1.6, 1.0); vec3 coal = vec3(.0040, .0036, .0034) + vec3(.92, .87, .80) * light * (.13 + .30 * s.g) * (1.0 - .8 * s.r); c = mix(c, coal, max(now, burnt)); c *= 1.0 - .45 * burnt * cold;
	// Burnt out, a trace of raw red is left deep in the cracks, and pale ash in the widest of them and in flakes round the edge.
	float raw = smoothstep(.75, .45, near + (fine - .5) * .5) * smoothstep(.55, .85, s.r) * smoothstep(.45, .65, s.b * .6 + grain * .4); c = mix(c, mix(vec3(.075), vec3(.085, .020, .011), col), raw * .8 * cold);
	float ashes = burnt * smoothstep(.74, .96, s.r) * smoothstep(.40, .60, s.b * .6 + grain * .4) + smoothstep(.09, .03, abs(near - 1.04)) * smoothstep(.55, .59, fine) * .9;
	c = mix(c, vec3(.42, .39, .35) * (.18 + 1.1 * strokes), clamp(ashes, 0.0, 1.0) * .85 * cold);
	// It glows in patches, where the wide cracks are; hottest on the side that was struck.
	float patch_ = smoothstep(.41, .70, s.b * .6 + grain * .4 + towards * .18); float crack = smoothstep(.34, .80, s.r) * patch_; float flick = .93 + .07 * sin(harm_beat * 1.7 + grain * 31.0);
	float heat = harm_heat * flick * mix(.58, 1.10, smoothstep(-.35, .55, towards)) * mix(.62, 1.08, patch_) * (.55 + .50 * s.r); float brim = now * (1.0 - now) * 4.0;
	vec3 embers = burn(heat) * crack * now + burn(heat * .46) * now * smoothstep(.10, .7, s.r) * patch_ + burn(harm_heat * .58 * flick) * brim * .7 * smoothstep(1.0, 1.8, harm_heat);
	return c + embers * harm;
}
#ifndef ONLY_GLOW
#include "gash.gdshaderinc"
#include "brine.gdshaderinc"
#endif
// made: what it is made of there (made_of). shine: how much of
// the creature's own light, which no blade cuts
vec3 harmed(vec3 c, vec3 at, vec3 n, vec4 made, float shine) {
	if (harm > .001) c = burned(c, at, n);
#ifndef ONLY_GLOW
	if (brines > 0) c = brined(c, at, made, shine);
	if (gashes > 0) c = gashed(c, at, made, shine);
#endif
	return c;
}
