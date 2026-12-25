shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, blend_premul_alpha;
// The first moment: a ball of glare with a rim torn like paper. Its heart is blue, then white; towards the rim it has already cooled to yellow, orange and red.
uniform sampler2D sheet : filter_linear_mipmap, repeat_disable; uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable; uniform float age = 0.0; uniform float hot = 14.0;
#include "heat.gdshaderinc"
void fragment() {
	vec2 q = UV * 2.0 - 1.0; float r = length(q); float torn = texture(sheet, vec2(.0, .5) + UV * .5).g;   // the drawing of the burst only gives the rim its shape
	float deep = torn * (1.25 - r * .55) - age * .9; float heat = hot * pow(clamp(deep * 1.55, 0.0, 1.0), 1.15) * mix(1.1, .55, smoothstep(.0, .85, r));
	float z = texture(depth, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); float a = smoothstep(.95, 1.25, heat) * smoothstep(0.0, .75, VERTEX.z - v.z / v.w);   // no hard cut along the floor
	float glare = pow(max(0.0, 1.0 - r), 2.2) * (1.0 - age); ALBEDO = burn(heat) * a + burn(max(hot * .55, 2.6)) * glare * .55 * smoothstep(0.0, .75, VERTEX.z - v.z / v.w); ALPHA = a;
}
