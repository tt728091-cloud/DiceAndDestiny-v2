shader_type spatial;
varying vec3 lp;
varying flat vec3 fdir;
uniform vec4 body : source_color = vec4(0.42, 0.05, 0.07, 1.0);
uniform float bare = 0.0;
uniform bool use_sym = false;
uniform sampler2D sym : filter_linear_mipmap, repeat_disable;
void vertex() { lp = VERTEX; }
float pip(vec2 p, vec2 c) { return smoothstep(0.205, 0.175, length(p - c)); }
void fragment() {
	vec3 q = lp / 0.17; vec3 a = abs(q); vec2 p; int f;
	if (a.x > a.y && a.x > a.z) { p = q.yz; f = q.x > 0.0 ? 3 : 4; }
	else if (a.y > a.z) { p = q.xz; f = q.y > 0.0 ? 6 : 1; }
	else { p = q.xy; f = q.z > 0.0 ? 5 : 2; }
	float g = 0.0; float o = 0.48;
	if (f == 1 || f == 3 || f == 5) g = max(g, pip(p, vec2(0.0)));
	if (f > 1) g = max(g, max(pip(p, vec2(-o, o)), pip(p, vec2(o, -o))));
	if (f > 3) g = max(g, max(pip(p, vec2(o, o)), pip(p, vec2(-o, -o))));
	if (f == 6) g = max(g, max(pip(p, vec2(-o, 0.0)), pip(p, vec2(o, 0.0))));
	if (use_sym) { float i = f <= 3 ? 0.0 : (f <= 5 ? 1.0 : 2.0); vec2 u = vec2(p.x, -p.y) * 0.62 + 0.5; g = (u.x > 0.02 && u.x < 0.98 && u.y > 0.02 && u.y < 0.98) ? textureLod(sym, vec2((i + u.x) / 3.0, u.y), 1.0).r : 0.0; }
	vec3 col = mix(body.rgb, vec3(0.78, 0.74, 0.66), bare);
	ALBEDO = mix(col, mix(vec3(0.86, 0.8, 0.68), vec3(0.04), bare), g);
	ROUGHNESS = 0.28; SPECULAR = 0.6;
}
