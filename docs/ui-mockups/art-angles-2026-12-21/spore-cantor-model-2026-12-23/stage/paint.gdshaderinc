// colour under the ink. col 0 = the drawing exactly as it was; the ink lines stay the drawing's own at every strength.
uniform float col = 0.0; uniform float gain = 1.75; uniform float cut = -1.0; uniform float wash = .030; uniform float lift = 17.0;
// glow: 0 at rest, up to 1 lit, down to -1 gone out
uniform float glow = 0.0; uniform vec3 glow_a = vec3(.085, .50, .235); uniform vec3 glow_b = vec3(.36, .86, .56); uniform float rest = 1.0;
// cut: on the left of this line (0..1 of the screen) colour, on the right the drawing; below 0 no line
vec3 paint(vec3 dr, vec3 pg, float g, float sx) {
	float up = max(glow, 0.0), dn = max(-glow, 0.0); float li = dot(dr, vec3(.2126, .7152, .0722)); float l = pow(li, .4545);
	vec3 w = dr * (1.0 + up * g * 1.5) + vec3(up * g * .26 * (.25 + l)); w *= 1.0 - dn * g * .80;
	if (col < .002 || (cut >= 0.0 && sx > cut)) return w;
	vec3 low = pow(pg, vec3(1.35)) * vec3(.80, .92, 1.06); vec3 p = mix(low, pg, smoothstep(.12, .62, l));
	float dk = 1.0 - smoothstep(.02, .30, dot(pg, vec3(.2126, .7152, .0722))); vec3 c = p * (li * gain * (1.0 + 1.6 * dk) + wash * (1.0 + lift * dk) * smoothstep(.02, .30, l + .10)); // dark cloth needs more light than bone
	float m = max(c.r, max(c.g, c.b)); c *= (m < .40 ? m : .40 + .26 * (1.0 - exp((.40 - m) / .26))) / max(m, 1e-4); // nothing burns out: bone stays bone
	c += glow_a * g * (li * .45 + .010) * (1.0 - dn) * rest; c += (glow_a * (.30 + li * 2.0) + glow_b * li * .8 * up) * g * up;
	c *= 1.0 - dn * g * .74;
	return mix(w, c, col);
}
