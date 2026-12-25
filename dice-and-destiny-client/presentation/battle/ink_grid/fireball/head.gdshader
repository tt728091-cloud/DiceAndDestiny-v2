shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, blend_premul_alpha;
// The thing itself: a black coal, split by its own heat, dragging torn fire. x runs from the tail to the head. Redrawn twelve times a second.
// It is hottest where it runs into fresh air, at its nose: there the gas burns clean and blue. Behind it the fire starves and cools: white, yellow, orange, red, soot.
// sheet: R fine light, G the coal, B heat of the flames, A the sheath of clean flame round its nose
uniform sampler2D sheet : filter_linear_mipmap, repeat_disable; uniform float beat = 0.0; uniform float tail = 1.0; uniform float power = 1.0; uniform float hot = 13.0; uniform float sheath = 1.0; uniform float fall = 15.0;   // fall: how fast the flames cool behind it: slowly in the wind of its flight, at once in the hand
#include "heat.gdshaderinc"
const float NOSE = .90;   // where the coal ends in the drawing
float h(float n) { return fract(sin(n * 78.233) * 43758.5453); }
void fragment() {
	vec2 p = UV; float t = (NOSE - p.x) / NOSE; if (h(beat * 1.31) > .5) p.y = 1.0 - p.y;
	p.y += (sin(t * 17.0 - beat * 1.9) * .040 + sin(t * 41.0 + beat * 2.7) * .018) * smoothstep(.20, .75, t);
	float row = h(floor(beat * .5) * 3.7) > .5 ? 0.0 : 1.0; vec2 q = vec2(clamp(p.x, .002, .998), (clamp(p.y, .02, .98) + row) * .5); float lick = .90 + .10 * h(beat * 2.13);
	vec4 s = textureGrad(sheet, q, dFdx(UV) * vec2(1.0, .5), dFdy(UV) * vec2(1.0, .5)); float round_ = textureLod(sheet, q, 3.2).r; float coal = s.g;
	float gone = smoothstep(tail, tail * .55, t - .26 + (1.0 - s.r) * .16); float f = s.b * (1.0 - coal) * mix(gone, 1.0, smoothstep(.22, .10, t));
	float flame = hot / pow(1.0 + max(t - .14, 0.0) * fall, 1.35) * pow(f, 1.6) * (1.0 + .75 * (s.r - round_)) * lick;   // middle hotter than its edges, nose hotter than its tail
	float nose = smoothstep(.30, .0, t); float crack = hot * mix(.20, 1.0, nose) * smoothstep(.20, .92, s.r); float crust = (.50 + (round_ * 2.3 + nose * nose * nose * 1.6) * min(hot * .16, 1.0)) * (.70 + .75 * s.r);
	float heat = mix(flame, max(crack, crust), coal); float a = max(coal, smoothstep(.03, .30, f) * mix(.55, 1.0, smoothstep(.9, 2.4, flame))) * power;
	ALBEDO = (vec3(.004) * a + burn(heat) * max(coal, smoothstep(.0, .10, f)) + burn(15.0) * s.a * sheath * lick * .95) * power; ALPHA = a;
}
