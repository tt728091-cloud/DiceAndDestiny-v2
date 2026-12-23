shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// the spine cane: the drawn vertebrae, turned to face the viewer round their own axis
uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic;
#include "paint.gdshaderinc"
uniform sampler2D tint : source_color, filter_linear_mipmap_anisotropic;
void vertex() {
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0); vec3 a = normalize((MODELVIEW_MATRIX * vec4(.03, 1.0, 0.0, 0.0)).xyz); vec3 s = normalize(cross(a, -normalize(v.xyz)));
	v.xyz += s * UV2.x - normalize(v.xyz) * .016; POSITION = PROJECTION_MATRIX * v;
}
void fragment() { vec4 c = texture(ink, UV); if (c.a < .5) discard; vec4 t = texture(tint, UV); ALBEDO = paint(c.rgb, t.rgb, t.a, SCREEN_UV.x); }
