shader_type spatial;
render_mode unshaded, cull_front, fog_disabled, shadows_disabled, depth_draw_never;
uniform float now = 0.0; uniform float power = 1.0;
varying vec3 d;
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.0; for (int i = 0; i < 5; i++){ s += a * n2(p); p = p * 2.07 + 3.7; a *= .5; } return s; }
void vertex(){ d = VERTEX; }
void fragment(){
	vec3 q = normalize(d); float el = q.y; float az = atan(q.x, -q.z);
	float m = fb(vec2(az * 2.2 + now * .010, el * 7.0 - now * .006)); float m2 = fb(vec2(az * 6.0 - now * .02, el * 20.0));
	float mist = exp(-max(el - .02, 0.0) * 5.5) * (.35 + .95 * m) ; float glow = exp(-(pow((az - .05) * 1.15, 2.0) + pow((el - .17) * 3.8, 2.0)));
	vec3 c = vec3(.0060, .0160, .0165) * mist * (.75 + .5 * m2) + vec3(.024, .041, .036) * glow * (.45 + .9 * m);
	c *= power; c += (h2(FRAGCOORD.xy + fract(now) * 17.0) - .5) / 420.0; ALBEDO = max(c, vec3(0.0));
}
