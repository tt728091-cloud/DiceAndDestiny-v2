shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, blend_premul_alpha;
// Black smoke drawn in white ink. INSTANCE_CUSTOM: which drawing, how far it is eaten away, how hot it is inside, how dense. COLOR: how much light falls on it, and from where (seen from the drawing: right, up, towards the viewer).
uniform sampler2D sheet : filter_linear_mipmap, repeat_disable; uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
#include "heat.gdshaderinc"
varying flat vec4 how; varying flat vec4 lit; varying vec3 wp; uniform float below = 0.0; uniform vec3 heart = vec3(0.0);   // the fire on the floor under it
void vertex() { how = INSTANCE_CUSTOM; lit = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float cell = floor(how.x + .5); vec2 size = cell < 8.0 ? vec2(.25) : vec2(.5); vec2 from = cell < 8.0 ? vec2(mod(cell, 4.0), floor(cell * .25)) * .25 : vec2((cell - 8.0) * .5, .5);
	vec3 s = textureGrad(sheet, from + clamp(UV, .01, .99) * size, dFdx(UV) * size, dFdy(UV) * size).rgb;
	float eat = how.y; float a = smoothstep(eat, eat + .11, s.g) * how.w;
	float z = texture(depth, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); a *= smoothstep(0.0, .30, VERTEX.z - v.z / v.w);   // no hard cut where it touches stone or a body
	if (a < .004) discard;
	vec2 q = UV * 2.0 - 1.0; float round_ = sqrt(max(0.0, 1.0 - min(dot(q, q) * 1.5, 1.0))); float side = dot(normalize(vec3(q.x, -q.y, round_ + .15)), lit.gba); float light = .035 + lit.r * pow(clamp(side * .75 + .25, 0.0, 1.0), 1.8);
	// Hot smoke is white and black comes over it in torn patches, until only the cracks are left: never an even glow.
	float heat = how.z; float cold = mix(1.08, -.55, pow(heat, 2.3)); float burnt = s.b * .80 + s.g * .42 - s.r * .16; float open = smoothstep(cold, cold + .13, burnt) * smoothstep(.02, .14, heat); float inside = open * clamp(.30 + .85 * heat, 0.0, 1.0);
	float edge = smoothstep(eat + .13, eat + .03, s.g) * step(.05, eat) * smoothstep(.08, .5, heat) * .55;   // where it burns away its rim glows
	vec3 pen = mix(vec3(.86, .85, .80), vec3(.86, .70, .54), col * clamp(lit.r * 1.5, .15, 1.0)) * s.r * light;
	float under = below * exp(-max(wp.y, 0.0) * 1.7) * smoothstep(2.4, 1.2, distance(wp.xz, heart.xz)) * (.35 + .65 * clamp(-dot(q, vec2(lit.g, -lit.b)) * 1.2 + .5, 0.0, 1.0)); pen += mix(vec3(.62, .61, .58), vec3(.46, .085, .028), col) * (s.r * .75 + s.b * .06) * under;
	ALBEDO = (vec3(.0022, .0020, .0019) + pen * (1.0 - inside) + burn(max(inside, edge) * (1.0 - (.25 + .60 * heat) * s.r))) * a; ALPHA = a;
}
