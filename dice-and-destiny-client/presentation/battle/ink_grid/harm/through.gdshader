shader_type spatial;
render_mode blend_add, unshaded, cull_back, shadows_disabled, fog_disabled, depth_draw_never;
// The glow of a burning body where thick smoke lies over it: drawn once more after the smoke, nothing but what glows. Any skin can carry it (ink_harm.gd hangs it on while there is smoke).
uniform sampler2D ink : source_color, filter_linear_mipmap; uniform float through = 0.0; uniform float fade = 0.0; uniform float col = 0.0;
#define ONLY_GLOW
#include "harm.gdshaderinc"
varying vec3 skin_at; varying vec3 skin_out;
void vertex() { skin_at = CUSTOM0.xyz; skin_out = CUSTOM1.xyz; if (VERTEX.y < .015) VERTEX.y = .015 * exp((VERTEX.y - .015) / .05); VERTEX += NORMAL * .004; }
void fragment() { if (texture(ink, UV).a < .42) discard; ALBEDO = max(harmed(vec3(0.0), skin_at, skin_out, vec4(0.0), 0.0) - .004, 0.0) * through * (1.0 - fade); }
