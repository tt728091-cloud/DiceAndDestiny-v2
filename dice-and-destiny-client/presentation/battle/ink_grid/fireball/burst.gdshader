shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, blend_premul_alpha;
// The first moment: nothing but white, its rim torn like paper. A glare, not a star.
uniform sampler2D sheet : filter_linear_mipmap, repeat_disable; uniform float age = 0.0;
#include "heat.gdshaderinc"
void fragment() {
	vec2 q = UV * 2.0 - 1.0; float r = length(q);
	float torn = texture(sheet, vec2(.0, .5) + UV * .5).g;   // the drawing of the burst only gives the rim its shape
	float hot = smoothstep(age * .9, age * .9 + .12, torn * (1.25 - r * .55)); float glare = pow(max(0.0, 1.0 - r), 2.2) * (1.0 - age);
	float h = clamp(max(hot * (1.0 - .35 * age), 0.0), 0.0, 1.0); ALBEDO = burn(h) * step(.02, h) + mix(vec3(1.0), vec3(1.0, .84, .66), col) * glare * 1.3; ALPHA = hot;
}
