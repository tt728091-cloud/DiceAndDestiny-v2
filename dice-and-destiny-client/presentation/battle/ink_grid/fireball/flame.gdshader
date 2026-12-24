shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, blend_premul_alpha;
// Low, starved flames on the burnt ground: a piece of a drawn row of fire, licking on its own beat and eaten from the top as it dies. INSTANCE_CUSTOM: which row, where in it, how much life, seed
// Like any flame: a thin blue foot where it draws in air, yellow above it, orange, and red tips that go over into soot.
uniform sampler2D sheet : filter_linear_mipmap, repeat_disable; uniform float now = 0.0;
#include "heat.gdshaderinc"
varying flat vec4 how;
float h(float n) { return fract(sin(n * 78.233) * 43758.5453); }
void vertex() { how = INSTANCE_CUSTOM; }
void fragment() {
	float beat = floor(now * 12.0 + how.w * 5.0); float up = 1.0 - UV.y; vec2 p = UV; float slow = floor(beat / 3.0);
	float reach = (.62 + .38 * h(slow + how.w * 9.0)) * how.z; if (up > reach) discard; p.y = 1.0 - up / reach * .98;
	p.x += (sin(up * 9.0 - beat * 1.1 + how.w * 20.0) * .035 + (h(slow * 1.7 + how.w) - .5) * .12) * up; float across = p.x; if (h(slow * 2.3 + how.w * 3.0) > .5) p.x = 1.0 - p.x;
	float row = mod(how.x + (h(slow + how.w * 31.0) > .6 ? 1.0 : 0.0), 3.0); vec2 from = row < .5 ? vec2(0.0) : (row < 1.5 ? vec2(0.0, .5) : vec2(.5, 0.0)); vec2 size = vec2(.5 * .42, .484);
	vec3 s = textureGrad(sheet, from + vec2(how.y * .29, .008) + clamp(p, vec2(.0), vec2(1.0)) * size, dFdx(UV) * size, dFdy(UV) * size).rgb;
	float side = smoothstep(0.0, .22, across) * smoothstep(1.0, .78, across); s *= side; float high = up / reach;
	float heat = mix(2.9, .95, pow(high, .5)) * (.52 + .55 * s.b) * (.66 + .34 * how.z); float a = s.g * .72 * side; float foot = smoothstep(.13, .0, high) * smoothstep(.05, .5, s.g) * how.z * smoothstep(-.3, .8, sin(across * 23.0 + how.w * 40.0) + sin(across * 9.0 - beat * .7));
	ALBEDO = burn(heat) * smoothstep(.04, .42, s.b) * (1.0 - foot) + burn(16.0) * foot * .13 + vec3(.003) * a; a = max(a, foot * .8); ALPHA = a; if (a + s.b < .01) discard;
}
