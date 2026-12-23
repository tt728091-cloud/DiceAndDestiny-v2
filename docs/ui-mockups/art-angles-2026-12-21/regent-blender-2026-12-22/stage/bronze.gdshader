shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
// drowned bronze: bare metal on the edges, verdigris and grime running down
uniform sampler2D grit : repeat_enable, filter_linear_mipmap_anisotropic; uniform sampler2D grit_n : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.0; for (int i = 0; i < 6; i++){ s += a * n2(p); p = p * 2.07 + 3.7; a *= .5; } return s; }
void fragment(){
	vec2 q = UV; float g = texture(grit, q * 2.3).r; vec3 n = texture(grit_n, q * 2.3).xyz * 2.0 - 1.0; float a = fb(q * vec2(5.0, 4.0)); float run = fb(vec2(q.x * 19.0, q.y * 2.2 + 3.0)); float pit = fb(q * 26.0); float v = smoothstep(.44, .60, a * .6 + run * .45 + (g - .5) * .25 - .03); float dirt = smoothstep(.45, .7, fb(q * vec2(9.0, 3.0) + 7.0));
	vec3 metal = mix(vec3(.20, .115, .040), vec3(.42, .27, .11), g); vec3 rust = mix(vec3(.035, .105, .085), vec3(.16, .30, .24), pit * g * 1.6); vec3 c = mix(metal, rust, v) * mix(1.0, .28, dirt * .8);
	n.xy = n.xy * 1.2 + (vec2(fb(q * 26.0 + vec2(.02, 0.0)), fb(q * 26.0 + vec2(0.0, .02))) - pit) * 9.0 * v * .4; ALBEDO = c; METALLIC = mix(.9, .05, v); ROUGHNESS = clamp(mix(.34, .82, v) + dirt * .15 + (g - .5) * .2, .22, 1.0); NORMAL_MAP = normalize(vec3(n.xy, max(n.z, .4))) * .5 + .5; NORMAL_MAP_DEPTH = 1.0; SPECULAR = .5;
}
