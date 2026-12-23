shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform float stir = 1.0; uniform vec3 glow : source_color = vec3(.1, .9, .25); uniform float power = 1.0;
varying vec2 u;
void vertex(){ u = UV * 2.0 - 1.0; }
float wv(vec2 p, float t){ float r = length(p); return sin(r * 26.0 - t * 4.0) * exp(-r * 2.6) * .30 + sin(dot(p, vec2(7.0, 4.0)) + t * 1.3) * .22 + sin(dot(p, vec2(-5.0, 8.0)) - t * 1.1) * .22 + sin(dot(p, vec2(13.0, -11.0)) + t * 2.3) * .07; }
void fragment(){
	float t = TIME; float e = .01; float a = wv(u, t), b = wv(u + vec2(e, 0), t), c = wv(u + vec2(0, e), t); vec2 g = vec2(b - a, c - a) / e * .010 * stir; NORMAL_MAP = normalize(vec3(-g, 1.0)) * .5 + .5; NORMAL_MAP_DEPTH = 1.0;
	float r = length(u); ALBEDO = vec3(.004, .010, .008); ROUGHNESS = .03; SPECULAR = .7; EMISSION = glow * power * (.020 * smoothstep(1.0, .1, r) + .05 * smoothstep(.75, 1.0, a) * smoothstep(1.0, .6, r)); }
