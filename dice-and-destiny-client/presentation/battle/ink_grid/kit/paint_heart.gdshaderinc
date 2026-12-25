// colour under the ink. col 0 = the drawing exactly as it was; the ink lines stay the drawing's own at every strength.
uniform float col = 0.0; uniform float gain = 1.75; uniform float cut = -1.0; uniform float wash = .030;
// heart: 0 at rest, up to 1 lit, down to -1 gone out. pale: the green washes out of it. eye: the light behind the mask.
uniform float heart = 0.0; uniform float pale = 0.0; uniform float eye = 0.0;
// cut: on the left of this line (0..1 of the screen) colour, on the right the drawing; below 0 no line
const vec3 GREEN = vec3(.085, .50, .235); const vec3 GEM = vec3(.36, .86, .56);
vec3 paint(vec3 dr, vec3 pg, float g, float lit, float sx) {
	float up = max(heart, 0.0), dn = max(-heart, 0.0); float li = dot(dr, vec3(.2126, .7152, .0722)); float l = pow(li, .4545); float e = eye * lit;
	vec3 w = dr * (1.0 + up * g * 1.5 + e * 2.2) + vec3(up * g * .26 * (.25 + l) + e * (.05 + .30 * l)); w *= 1.0 - dn * g * .80;
	if (col < .002 || (cut >= 0.0 && sx > cut)) return w;
	vec3 low = pow(pg, vec3(1.35)) * vec3(.80, .92, 1.06); vec3 p = mix(low, pg, smoothstep(.12, .62, l));
	float dk = 1.0 - smoothstep(.02, .30, dot(pg, vec3(.2126, .7152, .0722))); vec3 c = p * (li * gain * (1.0 + 1.6 * dk) + wash * (1.0 + 5.0 * dk) * smoothstep(.02, .30, l + .10)); // dark cloth needs more light than bone
	float m = max(c.r, max(c.g, c.b)); c *= (m < .40 ? m : .40 + .26 * (1.0 - exp((.40 - m) / .26))) / max(m, 1e-4); // nothing burns out: bone stays bone
	c += GREEN * g * (li * .45 + .010) * (1.0 - dn); vec3 hot = mix(GREEN * (.30 + li * 2.0) + GEM * li * .8 * up, vec3(.62, .74, .66) * (.18 + li * 1.1), pale); c += hot * g * up;
	c = mix(c, vec3(dot(c, vec3(.3, .6, .1))) * vec3(.80, .86, .82), g * clamp(dn + pale * .5, 0.0, 1.0) * .85); c *= 1.0 - dn * g * .74; c += (GREEN * 1.1 * (.10 + li * 2.6) + GEM * li * 1.2) * e;
	return mix(w, c, col);
}
