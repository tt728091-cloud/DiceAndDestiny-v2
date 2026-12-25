shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, blend_premul_alpha;
// splinters, embers and ash: one stroke each. INSTANCE_CUSTOM: how hot (thousands of kelvin), how dense, ash 1 / ember 0
#include "heat.gdshaderinc"
varying flat vec4 how;
void vertex() { how = INSTANCE_CUSTOM; }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float w = mix(1.0 - .85 * (1.0 - UV.x), 1.0, how.z); float a = smoothstep(w, w * .45, abs(p.y)) * smoothstep(1.0, .82, abs(p.x)) * how.y;
	vec3 ash = vec3(.20, .195, .185); ALBEDO = mix(burn(how.x), ash, how.z) * a; ALPHA = a * mix(smoothstep(.7, 1.3, how.x), 1.0, how.z);
}
