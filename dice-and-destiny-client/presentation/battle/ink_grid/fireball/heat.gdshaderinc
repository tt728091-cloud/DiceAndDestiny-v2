// how hot -> what colour: 0 black, then a sullen dark red, bone white only at the very heart. col 0: the same drawing without colour
uniform float col = 0.0;
vec3 burn(float h) {
	h = clamp(h, 0.0, 1.0); vec3 c = vec3(.070, .006, .003) * smoothstep(.02, .36, h); c = mix(c, vec3(.27, .052, .014), smoothstep(.34, .60, h)); c = mix(c, vec3(.56, .30, .145), smoothstep(.58, .78, h)); c = mix(c, vec3(1.0, .93, .80), smoothstep(.72, .90, h));
	return mix(vec3(.94, .92, .87) * pow(h, 2.1), c, col);
}
