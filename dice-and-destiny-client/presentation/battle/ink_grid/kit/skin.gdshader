shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, alpha_to_coverage_and_one;
// the drawing itself. No light is worked out: light and shade are already in the pen strokes.
uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D tint : source_color, filter_linear_mipmap_anisotropic;
// far: seen small on the board. The drawing gets bolder: shapes a few dots wide stand out more, greys open up, and the rim catches chalk.
uniform float far = 0.0; uniform float bold = .9; uniform float open = .72; uniform float rim = .55; uniform float fade = 0.0; uniform vec4 flash : source_color = vec4(1., 1., 1., 0.);
uniform float wide = 2.6;   // how wide the shapes are that stand out: 2.6 a few dots, 3.6 a limb or a fold
vec3 farther(vec3 c, vec2 uv, sampler2D s) { vec3 w = texture(s, uv, wide).rgb; c = clamp(c + (c - w) * bold, 0.0, 1.0); return pow(c, vec3(open)) ; }
#include "paint.gdshaderinc"
#include "../harm/harm.gdshaderinc"
#include "lamp.gdshaderinc"
varying vec3 skin_at; varying vec3 skin_out;   // where this spot is on the body at rest (ink_actor.gd adds it)
// nothing sinks into the ground: what would, is pressed flat on it, lowest stays lowest
void vertex() { skin_at = CUSTOM0.xyz; skin_out = CUSTOM1.xyz; if (VERTEX.y < .015) VERTEX.y = .015 * exp((VERTEX.y - .015) / .05); }
void fragment() {
	vec4 c = texture(ink, UV); ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = .42; ALPHA_ANTIALIASING_EDGE = .3; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(ink, 0));
	if (far > 0.0) c.rgb = mix(c.rgb, farther(c.rgb, UV, ink), far);
	vec4 t = texture(tint, UV); ALBEDO = paint(c.rgb, t.rgb, t.a, SCREEN_UV.x);
	if (far > 0.0) { float e = 1.0 - abs(dot(normalize(NORMAL), VIEW)); ALBEDO += vec3(.80, .78, .72) * smoothstep(.62, .95, e) * rim * far * .35; }
	vec4 made = made_of(textureLod(tint, UV, 4.5).rgb, UV);
	if (lamp.w > .001) ALBEDO = lamplit(ALBEDO, dot(c.rgb, vec3(.2126, .7152, .0722)), (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz), CAMERA_POSITION_WORLD, made.z, t.a, glow_a, glow_b, col);
	ALBEDO = harmed(ALBEDO, skin_at, skin_out, made, t.a);
	ALBEDO = mix(ALBEDO, flash.rgb, flash.a) * (1.0 - fade);
}
