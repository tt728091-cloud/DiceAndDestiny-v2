shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// old ship timber: scanned grain, black rot and slime near the water, bleached and dry above
uniform sampler2D col : source_color, repeat_enable, filter_linear_mipmap_anisotropic; uniform sampler2D nrm : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic; uniform float gain = .5; uniform float water = -.55; uniform float slime = 1.0; uniform float nstr = 1.6; uniform float dark = 1.0;
varying vec3 wp;
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.0; for (int i = 0; i < 5; i++){ s += a * n2(p); p = p * 2.07 + 3.7; a *= .5; } return s; }
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec3 c = texture(col, UV).rgb; vec3 n = texture(nrm, UV).xyz * 2.0 - 1.0; float l = dot(c, vec3(.3, .6, .1)); vec2 q = vec2(wp.x * .8 + wp.z * .6, wp.y); float stain = fb(q * vec2(2.2, .7) + 3.0); float m = fb(q * 3.1 + 20.0);
	c = mix(c, vec3(l) * vec3(.92, 1.0, .96), .62) * mix(.35, 1.2, stain); c *= smoothstep(.02, .22, l) ; float wet = slime * smoothstep(2.6, -.2, wp.y - water + (m - .5) * 2.4);
	c = mix(c, vec3(.016, .026, .017) * (.4 + 2.2 * l), wet * .85); n.xy *= nstr; ALBEDO = c * gain * dark; ROUGHNESS = mix(.88, .34, wet * smoothstep(.35, .6, m)); SPECULAR = mix(.2, .5, wet); NORMAL_MAP = normalize(vec3(n.xy, max(n.z, .3))) * .5 + .5; NORMAL_MAP_DEPTH = 1.0;
}
