shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// what flies off a body that is struck (../ink_harm.gd), KIND: 0 blood, 1 water, 2 a spark from metal, 3 a chip of bone. Each thin behind,
// blood and water with a pale pen edge so that they stand out from dark stone
uniform float col = 0.0;
varying flat vec3 luck;   // its luck, its kind, its age in seconds
void vertex() { luck = INSTANCE_CUSTOM.xyz; }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float w = mix(.18, 1.0, smoothstep(-1.0, .55, p.x)) * sqrt(max(1.0 - pow(max(p.x, 0.0), 4.0), 0.0)); if (luck.y > 2.5) w = (1.0 - abs(p.x)) * mix(.55, 1.0, luck.x) * 1.4; float e = abs(p.y) / max(w, .01);
	vec3 blood = mix(vec3(.012), mix(vec3(.10, .007, .004), vec3(.19, .014, .008), luck.x), col); float edge = smoothstep(.45, .85, e) * step(p.y, 0.0); float sea = step(.5, luck.y);
	blood = mix(blood, mix(vec3(.20), vec3(.10, .17, .15), col) * (.5 + luck.x), sea);
	ALBEDO = blood + mix(mix(vec3(.30), vec3(.26, .10, .075), col), mix(vec3(.75), vec3(.60, .74, .67), col), sea) * edge; ALPHA = smoothstep(1.0, .8, e);
	if (luck.y > 2.5) ALBEDO = mix(vec3(.62), vec3(.58, .51, .40), col) * (p.y < 0.0 ? 1.0 : .30) * (.6 + .5 * luck.x);
	else if (luck.y > 1.5) ALBEDO = mix(vec3(1.0), mix(vec3(1.0, .82, .50), vec3(.95, .26, .05), smoothstep(.05, .5, luck.z)), col) * (1.6 - luck.z * 2.0) * (1.0 - e * .5);
}
