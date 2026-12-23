shader_type particles;
uniform float spread = 0.55; uniform float power = 3.4; uniform vec3 push = vec3(0.0, 0.0, 1.0);
float h(uint s) { s = (s ^ 61u) ^ (s >> 16u); s *= 9u; s = s ^ (s >> 4u); s *= 0x27d4eb2du; s = s ^ (s >> 15u); return float(s) / 4294967295.0; }
mat3 rot(vec3 a, float t) { float c = cos(t), s = sin(t), k = 1.0 - c; return mat3(vec3(c + a.x*a.x*k, a.y*a.x*k + a.z*s, a.z*a.x*k - a.y*s), vec3(a.x*a.y*k - a.z*s, c + a.y*a.y*k, a.z*a.y*k + a.x*s), vec3(a.x*a.z*k + a.y*s, a.y*a.z*k - a.x*s, c + a.z*a.z*k)); }
void start() {
	uint n = NUMBER * 7u + RANDOM_SEED; vec3 r = vec3(h(n), h(n + 1u), h(n + 2u)) * 2.0 - 1.0; vec3 d = normalize(r + 0.001);
	TRANSFORM = EMISSION_TRANSFORM; TRANSFORM[3].xyz += d * spread * vec3(1.0, 1.35, 0.35) * pow(h(n + 3u), 0.5);
	VELOCITY = (d * vec3(1.0, 0.7, 0.5) + push * 0.8 + vec3(0.0, 0.55, 0.0)) * power * mix(0.25, 1.0, h(n + 4u));
	CUSTOM = vec4(normalize(vec3(h(n + 5u), h(n + 6u), h(n + 7u)) - 0.5), mix(4.0, 14.0, h(n + 8u))); float s = mix(0.35, 1.5, pow(h(n + 9u), 2.0)); USERDATA1 = vec4(s, 0.0, 0.0, 0.0);
}
void process() {
	if (TRANSFORM[3].y > 0.03 || VELOCITY.y > 0.0) {
		VELOCITY += vec3(0.0, -5.2, 0.0) * DELTA; VELOCITY *= 1.0 - 1.5 * DELTA; VELOCITY.x += sin(TIME * 9.0 + CUSTOM.w * 7.0) * 1.6 * DELTA; USERDATA1.y += CUSTOM.w * DELTA;
		mat3 m = rot(CUSTOM.xyz, USERDATA1.y) * USERDATA1.x; TRANSFORM[0].xyz = m[0]; TRANSFORM[1].xyz = m[1]; TRANSFORM[2].xyz = m[2];
	} else {
		VELOCITY = vec3(0.0); TRANSFORM[3].y = 0.022 + 0.004 * fract(CUSTOM.w); mat3 m = rot(vec3(0.0, 1.0, 0.0), CUSTOM.w) * mat3(vec3(1.0, 0.0, 0.0), vec3(0.0, 0.0, -1.0), vec3(0.0, 1.0, 0.0)) * USERDATA1.x; TRANSFORM[0].xyz = m[0]; TRANSFORM[1].xyz = m[1]; TRANSFORM[2].xyz = m[2];
	}
}
