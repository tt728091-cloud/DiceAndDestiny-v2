shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;
// the dark pen line where one limb passes in front of another
#include "sway.gdshaderinc"
uniform float width = 1.6; uniform bool hair = false; uniform bool part = false;
void vertex() {
	vec3 p = VERTEX; if (hair) p += sway(p); vec4 c = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(p, 1.0); vec3 n = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec2 d = normalize(n.xy + vec2(1e-5)) * width * (part ? UV2.x : 1.0) / 1080.0 * 2.0; d.x *= VIEWPORT_SIZE.y / VIEWPORT_SIZE.x; c.xy += d * c.w; POSITION = c;
}
void fragment() { ALBEDO = vec3(.0008, .0012, .001); }
