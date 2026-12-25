shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, blend_premul_alpha;
// Black smoke drawn in white ink. INSTANCE_CUSTOM: which drawing, how far it is eaten away, how hot its inside is (thousands of kelvin), how dense. COLOR: how much light falls on it, and from where (seen from the drawing: right, up, towards the viewer).
uniform sampler2D sheet : filter_linear_mipmap, repeat_disable; uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
#include "heat.gdshaderinc"
varying flat vec4 how; varying flat vec4 lit; varying vec3 wp; uniform float below = 0.0; uniform vec3 heart = vec3(0.0); uniform float spread = 1000.0;   // the fire on the floor under it; where it burst and how far that has spread
void vertex() { how = INSTANCE_CUSTOM; lit = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float cell = floor(how.x + .5); vec2 size = cell < 8.0 ? vec2(.25) : vec2(.5); vec2 from = cell < 8.0 ? vec2(mod(cell, 4.0), floor(cell * .25)) * .25 : vec2((cell - 8.0) * .5, .5);
	vec3 s = textureGrad(sheet, from + clamp(UV, .01, .99) * size, dFdx(UV) * size, dFdy(UV) * size).rgb;
	float eat = how.y; float a = smoothstep(eat, eat + .11, s.g) * how.w;
	float z = texture(depth, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); a *= smoothstep(0.0, .30, VERTEX.z - v.z / v.w);   // no hard cut where it touches stone or a body
	if (a < .004) discard;
	vec2 q = UV * 2.0 - 1.0; float round_ = sqrt(max(0.0, 1.0 - min(dot(q, q) * 1.5, 1.0))); float side = dot(normalize(vec3(q.x, -q.y, round_ + .15)), lit.gba); float light = .035 + lit.r * pow(clamp(side * .75 + .25, 0.0, 1.0), 1.8);
	// The fire inside: hottest in the middle of the burst and deep in the cracks, cooler on the outer billows, black where it has gone out. At first it is all one glare.
	float deep = clamp(s.b * .80 + s.g * .42 - s.r * .20, 0.0, 1.15); float out_ = distance(wp, heart) / spread; float heat = how.z * mix(.24 + .82 * smoothstep(.22, .92, deep), 1.0, smoothstep(5.5, 10.5, how.z) * .9) * mix(1.08, .20, smoothstep(.08, 1.08, out_)) * (1.0 - .38 * s.r); float inside = smoothstep(.82, 1.35, heat);
	float edge = smoothstep(eat + .13, eat + .03, s.g) * step(.05, eat) * smoothstep(1.0, 1.7, how.z);   // where it burns away its rim glows
	vec3 pen = mix(vec3(.86, .85, .80), vec3(.86, .70, .54), col * clamp(lit.r * 1.5, .15, 1.0)) * s.r * light;
	float under = below * exp(-max(wp.y, 0.0) * 1.7) * smoothstep(2.4, 1.2, distance(wp.xz, heart.xz)) * (.35 + .65 * clamp(-dot(q, vec2(lit.g, -lit.b)) * 1.2 + .5, 0.0, 1.0)); pen += mix(vec3(.62, .61, .58), vec3(.46, .085, .028), col) * (s.r * .75 + s.b * .06) * under;
	ALBEDO = (vec3(.0022, .0020, .0019) + pen * (1.0 - inside) + burn(max(heat, edge * min(how.z * .75, 1.45)))) * a; ALPHA = a;
}
