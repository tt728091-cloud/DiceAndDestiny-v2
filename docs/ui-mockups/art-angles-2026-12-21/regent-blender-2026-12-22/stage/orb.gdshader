shader_type spatial;
render_mode cull_back, specular_schlick_ggx;
uniform float power = 1.0; uniform float slit = 1.0; uniform vec3 hot : source_color = vec3(.55, 1.0, .35); uniform vec3 deep : source_color = vec3(.01, .20, .05);
varying vec3 op; varying vec3 on;
uniform vec3 centre = vec3(0.0); uniform float radius = .08;
float h(vec3 p){ return fract(sin(dot(p, vec3(12.99, 78.23, 37.7))) * 43758.5); }
float ns(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fb(vec3 p){ float a = .5, s = 0.0; for (int i = 0; i < 5; i++){ s += a * ns(p); p = p * 2.03 + 7.1; a *= .5; } return s; }
void vertex(){ op = normalize(vec3(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0, UV2.x * 2.0 - 1.0)); on = NORMAL; }
void fragment(){
	vec3 d = op; vec3 q = d * 2.4; float t = TIME * .22; float s = fb(q + vec3(0, -t, t * .5) + 1.6 * fb(q * 1.3 + t)); float smoke = smoothstep(.32, .78, s);
	float a = acos(clamp(d.z, -1.0, 1.0)); vec2 e = d.xy; float rays = .5 + .5 * ns(vec3(atan(e.y, e.x) * 9.0, 1.0, 3.0)); float iris = smoothstep(.62, .50, a); float ring = smoothstep(.05, .0, abs(a - .56)); 
	float pw = .085 * (1.0 - smoothstep(.10, .44, abs(e.y))) + .004; float pupil = smoothstep(pw + .02, pw, abs(e.x)) * smoothstep(.46, .40, abs(e.y)) * slit;
	float vein = smoothstep(.055, .0, abs(fb(q * 2.2 + 5.0) - .47)) * smoothstep(.5, 1.0, a); float fibre = ns(vec3(atan(e.y, e.x) * 22.0, a * 5.0, 1.0)) * .6 + ns(vec3(atan(e.y, e.x) * 60.0, a * 9.0, 4.0)) * .4;
	vec3 c = mix(deep * .35, hot * .42, smoke * smoothstep(1.9, .5, a)); c = mix(c, vec3(.10, .03, .0), vein * .75);
	vec3 ic = mix(hot * vec3(.55, .62, .25), hot * vec3(1.25, 1.1, .7), smoothstep(.50, .08, a)) * (.28 + 1.05 * fibre); c = mix(c, ic, iris * slit); c *= 1.0 - smoothstep(.11, .0, abs(a - .575)) * .92 * slit; c *= 1.0 - pupil * .995;
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5);
	ALBEDO = c * .15; EMISSION = c * (1.55 * power) + hot * fres * .10 * power; ROUGHNESS = .07; SPECULAR = .6;
}
