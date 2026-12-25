// A light a creature carries (info.json "light"): it falls on what faces it and shines dimly through thin cloth before it, so
// that it can be told from the side and from behind too. Without colour it is chalk. creature.gd says where it is and how strong.
uniform vec4 lamp = vec4(0.0);          // its place in the room, and its strength now; 0: nothing below is worked out
uniform float lamp_reach = .5;          // how far it is felt, in squares
uniform float lamp_through = .7;        // how much of it gets through cloth
// c: the skin so far, ink: how bright the drawing is there, p and n: place and direction in the room, eye: where the camera is, cloth: how much of it is cloth, g: its own glow
vec3 lamplit(vec3 c, float ink_, vec3 p, vec3 n, vec3 eye, float cloth, float g, vec3 far_tone, vec3 near_tone, float coloured) {
	vec3 d = lamp.xyz - p; float off = length(d); float u = clamp(1.0 - off / (lamp_reach * 2.2), 0.0, 1.0); if (u <= 0.0) return c;
	float near = u * u / (1.0 + 3.0 * off * off / (lamp_reach * lamp_reach)); float face = dot(n, d / max(off, .001));
	float falls = smoothstep(-.10, .75, face) * (.10 + 1.5 * ink_);                                        // on the pen strokes, as any light on this skin
	float comes = smoothstep(.20, -.55, face) * cloth * lamp_through * (.16 + 1.25 * ink_ * ink_ + .35 * ink_);   // through the weave; the drawn folds stay dark
	// Where one looks straight at it, its heart is seen through the weave, brighter the closer the cloth hangs before it.
	float heart = pow(max(dot(normalize(p - eye), d / max(off, .001)), 0.0), 7.0) * exp(-1.1 * off / lamp_reach) * smoothstep(.10, -.40, face) * cloth * lamp_through;
	vec3 tone = mix(vec3(.42, .41, .38), mix(far_tone * 1.6, near_tone, smoothstep(.05, .55, near)), coloured);
	vec3 more = (tone * (falls + comes) * near + mix(tone, near_tone * coloured + tone * (1.0 - coloured), .5) * heart * (.22 + 1.5 * ink_)) * lamp.w * (1.0 - g);
	return c + more * (1.0 - clamp(c * 1.1, 0.0, .95));   // the drawing never burns out
}
