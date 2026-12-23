shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
// the drawing itself. No light is worked out: light and shade are already in the pen strokes.
#include "sway.gdshaderinc"
uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic;
#include "paint.gdshaderinc"
uniform sampler2D tint : source_color, filter_linear_mipmap_anisotropic;
uniform bool hair = false; uniform float shade = 0.0;
varying float dk;
void vertex() { if (hair) VERTEX += sway(VERTEX); dk = mix(1.0, UV2.x, shade); }
void fragment() { vec4 c = texture(ink, UV); if (c.a < .5) discard; vec4 t = texture(tint, UV); ALBEDO = paint(c.rgb, t.rgb, t.a, SCREEN_UV.x) * dk; }
