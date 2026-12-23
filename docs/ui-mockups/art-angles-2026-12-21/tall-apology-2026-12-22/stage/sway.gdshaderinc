// the hanging hair moves a little in the air: the hair body and every hair use the same movement
uniform float now = 0.0; uniform float wind = 1.0;
vec3 sway(vec3 p) {
	float m = smoothstep(.02, .55, p.y) * (1.0 - smoothstep(1.0, 1.42, p.y)) * (1.0 - smoothstep(-.12, .05, p.x));
	float a = now * 1.25 - p.y * 2.6 + p.x * 3.0; float b = now * .83 - p.y * 4.1 + p.z * 4.0;
	return vec3(sin(a) * .010 + sin(b * 1.7) * .004, 0.0, sin(b) * .009 + sin(a * 1.6) * .003) * m * wind;
}
