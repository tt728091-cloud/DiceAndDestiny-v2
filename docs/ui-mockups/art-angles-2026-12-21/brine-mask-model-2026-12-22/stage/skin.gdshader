shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// the drawing itself. No light is worked out: light and shade are already in the pen strokes. Cloth is one thin sheet, seen from both sides.
uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic;
#include "paint.gdshaderinc"
uniform sampler2D tint : source_color, filter_linear_mipmap_anisotropic;
varying float lit;
void vertex() { lit = UV2.x; }
void fragment() {
	vec4 c = texture(ink, UV); if (c.a < .5) discard;
	vec4 t = texture(tint, UV); ALBEDO = paint(c.rgb, t.rgb, t.a, lit, SCREEN_UV.x);
}
