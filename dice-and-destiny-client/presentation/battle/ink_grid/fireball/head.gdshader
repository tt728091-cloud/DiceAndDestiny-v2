shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, blend_premul_alpha;
// The thing itself: a black coal, split by white heat, dragging torn fire. x runs from the tail to the head. Redrawn twelve times a second.
uniform sampler2D sheet : filter_linear_mipmap, repeat_disable; uniform float beat = 0.0; uniform float tail = 1.0; uniform float power = 1.0; uniform float cracks = 1.0;
#include "heat.gdshaderinc"
float h(float n) { return fract(sin(n * 78.233) * 43758.5453); }
void fragment() {
	vec2 p = UV; float t = 1.0 - p.x; if (h(beat * 1.31) > .5) p.y = 1.0 - p.y;
	p.y += (sin(t * 17.0 - beat * 1.9) * .045 + sin(t * 41.0 + beat * 2.7) * .022) * smoothstep(.18, .75, t);
	float row = h(floor(beat * .5) * 3.7) > .5 ? 0.0 : 1.0; vec2 q = vec2(.5 + clamp(p.x, .002, .998) * .5, .5 + (clamp(p.y, .03, .97) + row) * .25);
	vec3 s = textureGrad(sheet, q, dFdx(UV) * vec2(.5, .25), dFdy(UV) * vec2(.5, .25)).rgb;
	float gone = smoothstep(tail, tail * .55, t - .26); float coal = smoothstep(.30, .24, t); s *= max(gone, coal);
	float heat = s.b * mix(1.0, cracks, coal); float a = max(s.g * coal, s.g * .55 * (1.0 - t)) * power; float bright = clamp(max(s.r * s.r * 1.1, pow(s.b, 2.2)) * mix(.95 - .55 * t, .25 + 1.1 * cracks, coal), 0.0, 1.0);
	ALBEDO = (vec3(.004) * a + burn(clamp(bright * (.55 + .75 * heat), 0.0, 1.0)) * step(.03, bright)) * power; ALPHA = a;
}
