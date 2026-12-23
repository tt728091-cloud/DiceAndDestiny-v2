shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// drowned sackcloth: painted folds and stains from the bake, real threads from a scan, worn through in places
uniform sampler2D col : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D orm : filter_linear_mipmap_anisotropic; uniform sampler2D nrm : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D bur : repeat_enable, filter_linear_mipmap_anisotropic; uniform sampler2D bur_n : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float rep = 3.1; uniform float thread = 1.0; uniform float gain = .62; uniform float dry = 0.0; uniform float back = .07; uniform float holes = 1.0; uniform float drab = .5; uniform float nstr = 1.0;
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.0; for (int i = 0; i < 5; i++){ s += a * n2(p); p = p * 2.07 + 3.7; a *= .5; } return s; }
void fragment(){
	vec2 q = UV2; vec2 warp = vec2(fb(q * 5.0), fb(q * 5.0 + 9.0)) - .5; vec2 w = (q + warp * .020) * rep;
	vec3 b = texture(bur, w).rgb; vec3 bn = texture(bur_n, w).xyz * 2.0 - 1.0; vec3 c = texture(col, UV).rgb; vec3 m = texture(orm, UV).rgb; vec3 n = texture(nrm, UV).xyz * 2.0 - 1.0; n.z = sqrt(max(0.0, 1.0 - dot(n.xy, n.xy)));
	float old_ = fb(q * 2.6 + 3.0); float wear = smoothstep(.50, .74, old_) ; float grime = fb(q * vec2(9.0, 5.0) + 11.0); float streak = fb(vec2(q.x * 34.0, q.y * 2.3)); float salt = smoothstep(.56, .70, fb(q * 7.0 + 31.0)) * smoothstep(.4, .7, streak);
	float lum = dot(c, vec3(.3, .6, .1)); c = mix(c, lum * vec3(1.10, .98, .74), drab); c *= mix(.42, 1.45, b.r) * mix(.45, 1.25, grime) * mix(.62, 1.15, streak); c = mix(c, vec3(.36, .37, .32) * (.4 + b.g), salt * .35);
	float wet = clamp(dry * .8 + smoothstep(.45, .7, fb(q * 3.3 + 17.0)) * .5, 0.0, 1.0); float r = mix(.93, .56, wet) - (b.g - .5) * .16 + (m.g - .7) * .3;
	n.xy += bn.xy * vec2(1.0, 1.0) * thread; n.xy *= nstr; n = normalize(vec3(n.xy, max(n.z, .25)));
	ALBEDO = c * gain * mix(1.0, .55, wet) * (FRONT_FACING ? 1.0 : .5); ROUGHNESS = clamp(r, .35, 1.0); METALLIC = 0.0; SPECULAR = mix(.25, .45, wet); NORMAL_MAP = n * .5 + .5; NORMAL_MAP_DEPTH = 1.0; AO = m.r * mix(.55, 1.0, b.g * 1.3); AO_LIGHT_AFFECT = .75; BACKLIGHT = c * back * (1.3 - b.g);
	ALPHA = smoothstep(-.05, .05, b.g - mix(-.2, .43, wear * holes)); ALPHA_SCISSOR_THRESHOLD = .5; ALPHA_ANTIALIASING_EDGE = .3; ALPHA_TEXTURE_COORDINATE = w * 2048.0;
}
