shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform sampler2D col : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D orm : filter_linear_mipmap_anisotropic; uniform sampler2D nrm : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D weave_n : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic; uniform sampler2D weave_c : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float weave = 0.0; uniform float weave_rep = 6.0; uniform float gain = 1.0; uniform float rough_mul = 1.0; uniform float nstr = 1.0; uniform float wet = 0.0; uniform float back = 0.0; uniform float sss = 0.0; uniform float ao_diffuse = 0.7;
uniform float kelp = 0.0; uniform float rmin = .045; uniform float waterline = -9.0; uniform float time_since = 0.0; uniform float dry = 0.0; // world height that is still pouring
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec3 c = texture(col, UV).rgb; vec3 m = texture(orm, UV).rgb; vec3 n = texture(nrm, UV).xyz * 2.0 - 1.0; n.z = sqrt(max(0.0, 1.0 - dot(n.xy, n.xy)));
	float r = m.g;
	if (weave > 0.0) { vec2 w = UV2 * weave_rep; vec3 d = texture(weave_n, w).xyz * 2.0 - 1.0; n.xy += d.xy * weave; float k = texture(weave_c, w).r; c *= mix(1.0, .55 + k * 1.1, .7); r = clamp(r + (k - .5) * .12, 0.05, 1.0); }
	if (kelp > 0.0 && UV.y > .25 && UV.y < .5) { c *= vec3(.21, .24, .18); r = max(r * 1.5, .58); n.xy *= .35; }
	n.xy *= nstr; n = normalize(vec3(n.xy, max(n.z, .15)));
	float w2 = clamp(wet + dry, 0.0, 1.0); r = mix(r, r * .45, w2); c *= mix(1.0, .68, w2);
	ALBEDO = c * gain * (FRONT_FACING ? 1.0 : .55); METALLIC = m.b; ROUGHNESS = clamp(r * rough_mul, rmin, 1.0); NORMAL_MAP = n * .5 + .5; NORMAL_MAP_DEPTH = 1.0; AO = m.r; AO_LIGHT_AFFECT = ao_diffuse; SPECULAR = .5;
	if (back > 0.0) { BACKLIGHT = c * back; }
	if (sss > 0.0) { SSS_STRENGTH = sss; }
}
