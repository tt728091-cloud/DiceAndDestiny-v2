shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled, fog_disabled;
// black swamp water: the drawing is redrawn a few times a second, rings spread, squares stay readable
uniform sampler2D swamp : filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D hatch : filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D marks : filter_nearest, repeat_disable; uniform vec2 cells = vec2(12.0, 9.0);
uniform float col = 0.0; uniform float now = 0.0; uniform vec3 deep : source_color = vec3(.035, .036, .036); uniform vec3 deep_c : source_color = vec3(.026, .040, .036); uniform vec3 chalk : source_color = vec3(.72, .71, .66); uniform vec3 chalk_c : source_color = vec3(.42, .47, .36);
varying vec3 wp; float h1(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float edge_line(float d, float w) { float a = fwidth(d) * .9; return smoothstep(w + a, w - a, abs(d)); }
void fragment() {
	float s = floor(now * 6.0) / 6.0; vec2 q = wp.xz * .24; vec2 k = vec2(sin(s * .55 + wp.z * 1.7), cos(s * .43 + wp.x * 1.3)) * .012; float a = texture(swamp, q + k).r; float b = texture(swamp, q * 1.31 + .37 - k.yx * 1.2).r; float l = max(a, b * .75); l = mix(l * l * .55, l, smoothstep(.55, .85, l));
	float r = 0.0; for (int i = 0; i < 3; i++) { float ph = s * .22 + float(i) * .37; vec2 o = floor(cells * vec2(h1(vec2(floor(ph), float(i))), h1(vec2(float(i) + 7.0, floor(ph))))); vec2 c = o - cells * .5 + .5; float d = length(wp.xz - c); float u = fract(ph); r = max(r, edge_line(d - u * 1.3, .012) * (1.0 - u) * .7); }
	vec3 c = mix(mix(deep, deep_c, col), mix(chalk, chalk_c, col), clamp(l * .55 + r * .5, 0.0, 1.0)); ivec2 o = ivec2(clamp(floor(UV2), vec2(0.0), cells - 1.0)); vec2 f = UV2 - vec2(o); vec2 e = min(f, 1.0 - f); float wob = (a - .4) * .05;
	float tick = edge_line(min(e.x, e.y) - .012 + wob * .5, .010) * step(.52, h1(floor(UV2 * 9.0) + 3.0) + .45 * smoothstep(.30, .0, max(e.x, e.y))); c = mix(c, mix(chalk, chalk_c, col), tick * .42); vec4 m = texelFetch(marks, o, 0);
	if (m.a > 0.0) { c = mix(c, m.rgb * (.24 + .5 * l), m.a * .55); float g = 0.0; vec4 n; n = o.x > 0 ? texelFetch(marks, o + ivec2(-1, 0), 0) : vec4(0.0); if (distance(n, m) > .06) g = max(g, edge_line(f.x - .04 + wob, .020)); n = o.x < int(cells.x) - 1 ? texelFetch(marks, o + ivec2(1, 0), 0) : vec4(0.0); if (distance(n, m) > .06) g = max(g, edge_line(1.0 - f.x - .04 - wob, .020)); n = o.y > 0 ? texelFetch(marks, o + ivec2(0, -1), 0) : vec4(0.0); if (distance(n, m) > .06) g = max(g, edge_line(f.y - .04 + wob, .024)); n = o.y < int(cells.y) - 1 ? texelFetch(marks, o + ivec2(0, 1), 0) : vec4(0.0); if (distance(n, m) > .06) g = max(g, edge_line(1.0 - f.y - .04 - wob, .024)); c = mix(c, pow(m.rgb, vec3(.8)), g * min(1.0, m.a * 1.6)); }
	ALBEDO = c; ROUGHNESS = 1.0;
}
void light() { if (LIGHT_IS_DIRECTIONAL) { float d = 1.0 - ATTENUATION; float h = texture(hatch, wp.xz * .26 + .5).r; DIFFUSE_LIGHT += vec3(1.0 - .55 * d * smoothstep(h - .1, h + .1, .9)); } }
