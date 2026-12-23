shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bone : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nz : filter_linear_mipmap, repeat_enable;
uniform vec2 off = vec2(0.0);
uniform vec2 org = vec2(0.0);
uniform float rad = -1.0;
uniform float wet = 0.0;
uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 org2 = vec2(0.0);
uniform float rad2 = -9.0;
uniform float amp = 0.16;
uniform vec3 glow : source_color = vec3(0.0);
varying vec3 wp;
varying float rim;
varying float top;
float lum(vec3 c) { return dot(c, vec3(0.35, 0.45, 0.2)); }
float wave(vec2 p) { float n = texture(nz, p * 0.21 + 0.31).r * 0.75 + texture(nz, p * 0.9).r * 0.25; return rad - distance(p, org) - (n - 0.5) * 1.5; }
float wave2(vec2 p) { float n = texture(nz, p * 0.17 + 0.77).r * 0.7 + texture(nz, p * 0.8 + 0.4).r * 0.3; return rad2 - distance(p, org2) - (n - 0.5) * 1.7; }
float hgt(vec2 p, float lod) { float k = smoothstep(-0.05, 0.25, wave(p)); vec2 u = p * 0.29 + off; return mix(sqrt(lum(textureLod(bone, u, lod).rgb)) * 0.45, sqrt(lum(textureLod(paint, u, lod).rgb)), k) + (smoothstep(-0.05, 0.1, wave2(p)) - 0.6 * smoothstep(0.1, 0.8, wave2(p))) * 0.16; }
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; rim = COLOR.r; top = COLOR.g;
	VERTEX.y += (hgt(wp.xz, 3.0) - 0.3) * amp * rim * top;
}
void fragment() {
	vec2 u = wp.xz * 0.29 + off; float w = wave(wp.xz); float a = 0.02 + fwidth(w); float k = smoothstep(-a, a, w);
	vec2 us = top > 0.5 ? u : vec2((wp.x + wp.z) * 0.29, wp.y * 0.29);
	vec3 b = texture(bone, us).rgb; b = (b * b * 0.36 + b * 0.04) * vec3(0.88, 0.96, 1.06);
	vec3 p = texture(paint, us).rgb; p *= 1.25;
	float lip = smoothstep(-0.02, 0.1, w) * (1.0 - smoothstep(0.1, 0.7, w)) * step(0.0, rad);
	vec3 c = mix(b, p * (1.0 - 0.35 * lip), k) * mix(0.35, 1.0, clamp(rim * 1.4 + 0.15, 0.0, 1.0)) * (top > 0.5 ? 1.0 : 0.45);
	float w2 = wave2(wp.xz); float a2 = 0.02 + fwidth(w2); float k2 = smoothstep(-a2, a2, w2); float hot = smoothstep(0.02, 0.06, w2) * (1.0 - smoothstep(0.12, 0.2, w2));
	float str = texture(nz, vec2(wp.x * 0.05 + wp.z * 0.42, wp.z * 0.06 - wp.x * 0.33) * 0.8).r; float ys = smoothstep(0.955, 0.965, str) * smoothstep(0.3, 0.5, w2);
	vec3 il = texture(ink, us * 1.3).rgb; vec3 bk = mix(vec3(0.004) + il * 0.22 + p * 0.03, vec3(0.42, 0.22, 0.008), max(ys * 0.9, hot * 0.75 * step(0.82, texture(nz, wp.xz * 0.35).r)));
	c = mix(c, bk * (top > 0.5 ? 1.0 : 0.6), k2);
	ALBEDO = c; ROUGHNESS = mix(mix(0.85, 0.75 - wet * 0.55, k), 0.12, lip * 0.8); ROUGHNESS = mix(ROUGHNESS, 0.14, k2); SPECULAR = 0.5; EMISSION = glow * (0.15 + c);
	if (top > 0.5) {
		float e = 0.018; float s = amp * 1.5 * rim; float dx = hgt(wp.xz + vec2(e, 0.0), 1.2) - hgt(wp.xz - vec2(e, 0.0), 1.2); float dz = hgt(wp.xz + vec2(0.0, e), 1.2) - hgt(wp.xz - vec2(0.0, e), 1.2);
		vec3 n = normalize(vec3(-dx * s / (2.0 * e), 1.0, -dz * s / (2.0 * e))); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	}
}
