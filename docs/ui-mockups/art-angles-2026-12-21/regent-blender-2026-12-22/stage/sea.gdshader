shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, fog_disabled;
// black water that dissolves into the same mist as the sky
uniform float now = 0.0; uniform vec4 pool = vec4(0.0); uniform vec4 rings[8];
varying vec3 wp;
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.0; for (int i = 0; i < 5; i++){ s += a * n2(p); p = p * 2.07 + 3.7; a *= .5; } return s; }
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float hgt(vec2 p){ return fb(p * .55 + vec2(now * .10, now * .06)) * .55 + fb(p * 1.7 - vec2(now * .14, -now * .09)) * .22 + fb(p * 4.6 + vec2(now * .3, now * .2)) * .07; }
void fragment(){
	vec2 p = wp.xz; float dist = length(wp - CAMERA_POSITION_WORLD); float e = .03 + dist * .003; float a = hgt(p); vec2 g = vec2(hgt(p + vec2(e, 0.0)) - a, hgt(p + vec2(0.0, e)) - a) / e * .30; vec3 n = normalize(vec3(-g.x, 1.0, -g.y));
	float f = smoothstep(7.0, 42.0, length(p - vec2(0.0, 0.0))); vec3 q = normalize(wp - vec3(0.0, wp.y, 0.0)); float az = atan(q.x, -q.z); float m = fb(vec2(az * 2.2 + now * .010, -now * .006)); float m2 = fb(vec2(az * 6.0 - now * .02, 0.0)); float glow = exp(-(pow((az - .05) * 1.15, 2.0) + .417)); vec3 sky = vec3(.0060, .0160, .0165) * (.35 + .95 * m) * (.75 + .5 * m2) + vec3(.024, .041, .036) * glow * (.45 + .9 * m);
	float foam = smoothstep(.60, .74, fb(p * 1.3 + vec2(now * .05, 0.0))) * smoothstep(.45, .65, fb(p * 9.0)); ALBEDO = mix(vec3(.0010, .0024, .0023), vec3(.05, .065, .058), foam * .16) * (1.0 - f); EMISSION = sky * f; ROUGHNESS = .16 + foam * .4; AO = .35; AO_LIGHT_AFFECT = 0.0; SPECULAR = .24 * (1.0 - f) * (1.0 - .75 * smoothstep(6.0, 24.0, dist)); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
