// What years outdoors do to stone, as thin washes of colour under the ink. Every colour has its cause: sand-coloured rock, moss where the floor keeps it damp, rust-brown streaks where rain ran down from the broken top.
float wh(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float wnoise(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(wh(i), wh(i + vec3(1, 0, 0)), f.x), mix(wh(i + vec3(0, 1, 0)), wh(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(wh(i + vec3(0, 0, 1)), wh(i + vec3(1, 0, 1)), f.x), mix(wh(i + vec3(0, 1, 1)), wh(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
// c: the stone as drawn, p: place in the world, damp 0..1: how wet it stands, rain 0..1: how much runs down it
vec3 weather(vec3 c, vec3 p, float damp, float rain) {
	float l = dot(c, vec3(.30, .59, .11)); float n = wnoise(p * 1.9) * .65 + wnoise(p * 5.3) * .35; float f = wnoise(p * 3.7 + 9.0) * .55 + wnoise(p * 11.0) * .45;
	vec3 r = l * mix(vec3(1.16, .99, .68), vec3(1.00, .99, .86), smoothstep(.35, .65, n));
	float m = smoothstep(.60, .84, damp * .38 + f * .80); r = mix(r, l * mix(vec3(.60, .70, .34), vec3(.44, .60, .38), n) * .86, m * .92);
	float s = wnoise(vec3(p.x * 8.0, p.y * .7, p.z * 8.0)) * .7 + wnoise(vec3(p.x * 19.0, p.y * 1.5, p.z * 19.0)) * .3; r = mix(r, l * vec3(1.28, .80, .46) * .84, smoothstep(.52, .72, s) * rain * (1.0 - m * .8) * .85);
	return r;
}
