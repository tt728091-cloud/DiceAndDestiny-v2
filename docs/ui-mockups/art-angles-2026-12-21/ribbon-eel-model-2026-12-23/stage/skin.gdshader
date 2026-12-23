shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// the drawing itself. No light is worked out: light and shade are already in the pen strokes.
uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D tint : source_color, filter_linear_mipmap_anisotropic;
#include "paint.gdshaderinc"
// nothing sinks into the ground: what would, is pressed flat on it, lowest stays lowest
void vertex() { if (VERTEX.y < .015) VERTEX.y = .015 * exp((VERTEX.y - .015) / .05); }
void fragment() {
	vec4 c = texture(ink, UV); if (c.a < .5) discard;
	vec4 t = texture(tint, UV); ALBEDO = paint(c.rgb, t.rgb, t.a, SCREEN_UV.x);
}
