// colour under the ink. col 0 = the drawing exactly as it was; the ink lines stay the drawing's own at every strength.
uniform float col = 0.0; uniform float gore = 1.0; uniform float gain = 1.75; uniform float cut = -1.0; uniform float wash = .030;
// cut: on the left of this line (0..1 of the screen) colour, on the right the drawing; below 0 no line
vec3 paint(vec3 dr, vec3 pg, float blood, float sx) {
	if (col < .002 || (cut >= 0.0 && sx > cut)) return dr;
	float li = dot(dr, vec3(.2126, .7152, .0722)); float l = pow(li, .4545); float b = blood * gore;
	vec3 low = pow(pg, vec3(1.35)) * vec3(.76, .86, 1.10); vec3 p = mix(low, pg, smoothstep(.12, .62, l));
	vec3 bl = mix(vec3(.10, .003, .006), vec3(.175, .0062, .0074), smoothstep(.10, .60, l)); p = mix(p, bl, clamp(b * 1.02, 0.0, 1.0));
	vec3 c = p * (li * mix(gain, 1.3, clamp(b, 0.0, 1.0)) + wash * smoothstep(.02, .30, l + .10));
	return mix(dr, c, col);
}
