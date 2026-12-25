shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, blend_premul_alpha;
// What is left on the floor: soot thrown outward, and cracks that still glow for a while. squares: which of the 3 x 3 squares (and their neighbours) have a floor that can burn
uniform sampler2D ground : filter_linear_mipmap_anisotropic, repeat_disable; uniform float soot = 0.0; uniform float glow = 0.0; uniform float grow = 1.0; uniform float now = 0.0; uniform float wide = 4.4; uniform float squares[25]; uniform vec2 turn = vec2(1.0, 0.0);   // turn: cosine and sine, so that no two look alike
#include "heat.gdshaderinc"
float burns(vec2 at) { ivec2 c = ivec2(floor(at + 2.5)); if (c.x < 0 || c.y < 0 || c.x > 4 || c.y > 4) return 0.0; return squares[c.y * 5 + c.x]; }
void fragment() {
	vec2 at = (UV - .5) * wide; vec3 s = texture(ground, mat2(vec2(turn.x, turn.y), vec2(-turn.y, turn.x)) * (UV - .5) / grow + .5).rgb; vec2 e = min(UV, 1.0 - UV);
	float here = burns(at); float k = min(burns(at + vec2(.06, 0)), min(burns(at - vec2(.06, 0)), min(burns(at + vec2(0, .06)), burns(at - vec2(0, .06))))); here = min(here, .35 + .65 * k);
	float r = length(at) / 1.9; float dirt = clamp(1.35 - r * .75 + (s.b - .5) * 1.1, 0.0, 1.0) * .80 * smoothstep(1.62, 1.44, max(abs(at.x), abs(at.y))); float a = clamp(max(s.r * 1.15, dirt * grow) - (1.0 - soot) * (.35 + s.b), 0.0, 1.0) * .94 * here * step(.01, soot);
	float beat = floor(now * 12.0); float line = smoothstep(.10, .62, s.g); float heat = glow * (1.12 - r * .42) * (.42 + .62 * line) * (.95 + .05 * sin(beat * 1.7 + s.b * 40.0)) + (s.b - .5) * .35; float c = line * here;   // glow: thousands of kelvin
	float bed = smoothstep(.70, .80, s.b + (glow - .8) * .05) * a; heat = mix(min(heat, glow * .66), heat, step(.05, line)); c = max(c, bed);   // coals between them
	ALBEDO = vec3(.0035) * a + burn(heat) * c; ALPHA = max(a, c * smoothstep(.8, 1.2, heat)); if (ALPHA < .004) discard;
}
