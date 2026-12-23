shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, alpha_to_coverage_and_one;
// a drawn pillar. Like the creatures' skin, but it can thin out (see below 1) so that whoever stands behind it is seen
uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D tint : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D hatch : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float see = 1.0; uniform float far = 1.0; uniform float bold = .7; uniform float open = .98; uniform float dim = .50;
#include "paint.gdshaderinc"
#include "weather.gdshaderinc"
varying float hy; varying vec3 wp; uniform float dyed = .85;   // dyed: how strongly moss, rust and sand show in colour
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; hy = wp.y; }
void fragment() {
	if (wp.y < -.04) discard;   // wall blocks may be sunk into the floor
	vec4 c = texture(ink, UV); ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = .42; ALPHA_ANTIALIASING_EDGE = .3; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(ink, 0));
	vec3 w = texture(ink, UV, 2.6).rgb; c.rgb = mix(c.rgb, pow(clamp(c.rgb + (c.rgb - w) * bold, 0.0, 1.0), vec3(open)), far);
	vec4 t = texture(tint, UV); vec3 q = paint(c.rgb, t.rgb, t.a, SCREEN_UV.x); q = mix(q, weather(q, wp, 1.0 - smoothstep(.05, .75, hy), smoothstep(.15, .9, hy)), dyed * col * (1.0 - smoothstep(.40, .62, (max(t.r, max(t.g, t.b)) - min(t.r, min(t.g, t.b))) / max(max(t.r, max(t.g, t.b)), .02))));   // what was painted in a strong colour of its own (the rusty chain) keeps it
	 ALBEDO = q * dim * (1.0 + .12 * col) * (.55 + .45 * smoothstep(0.0, .35, hy));   // the pillars stay darker than the creatures, and the same stone as the floor
	if (see < .999) { float h = texture(hatch, SCREEN_UV * vec2(3.0, 2.0)).r; if (h > see) discard; }
}
