// 블록 건물을 실제 모양·텍스처·그림자로 그리는 작은 광선 추적기. render.py 가 컴파일해서 쓴다.
// 사용: trace scene.bin out.raw W H spp px py pz tx ty tz fov [sunx suny sunz]
#include <math.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float b[6]; int32_t tex[6]; int32_t rot; } Box;          // tex: -x +x -y +y -z +z
typedef struct { int32_t first, count, kind, glow; } Pal;                 // kind 0 빈칸 1 꽉 찬 블록 2 상자들 3 엇갈린 풀
static int SX, SY, SZ, NP, NB, NT, W, H, SPP; static uint16_t *g; static uint8_t *co; static int CX, CY, CZ;
static Pal *pal; static Box *box; static float *tx; static float *img; static float cam[3], fw[3], rt[3], up[3], fv, sun[3];
#define G(x,y,z) g[((size_t)(y)*SZ+(z))*SX+(x)]
typedef struct { float t, n[3], c[4]; int glow; } Hit;
static inline void texel(int id, float u, float v, float *c) {
  int a = (int)(u * 16), b = (int)(v * 16); a = a < 0 ? 0 : a > 15 ? 15 : a; b = b < 0 ? 0 : b > 15 ? 15 : b;
  memcpy(c, tx + ((size_t)id * 256 + b * 16 + a) * 4, 16);
}
static int hitvox(int x, int y, int z, const float *o, const float *d, const float *inv, float tmin, float tmax, Hit *h) {
  Pal *p = &pal[G(x, y, z)]; int ok = 0; float best = tmax, lo[3] = {o[0] - x, o[1] - y, o[2] - z};
  if (p->kind == 3) {
    for (int k = 0; k < 2; k++) {
      float nx = 0.7071f, nz = k ? 0.7071f : -0.7071f, den = d[0] * nx + d[2] * nz; if (fabsf(den) < 1e-5f) continue;
      float t = ((0.5f - lo[0]) * nx + (0.5f - lo[2]) * nz) / den; if (t < tmin || t >= best) continue;
      float a = lo[0] + d[0] * t, b = lo[1] + d[1] * t, c = lo[2] + d[2] * t; if (a < 0 || a > 1 || b < 0 || b > 1 || c < 0 || c > 1) continue;
      float col[4]; texel(box[p->first].tex[0], a, 1 - b, col); if (col[3] < 0.3f) continue;
      best = t; h->t = t; memcpy(h->c, col, 16); h->c[3] = 1; h->n[0] = 0; h->n[1] = 1; h->n[2] = 0; ok = 1;
    }
    h->glow = p->glow; return ok;
  }
  for (int i = p->first; i < p->first + p->count; i++) {
    Box *q = &box[i]; float t0 = -1e9f, t1 = 1e9f; int ax = 0, sd = 0, bx = 0, bs = 0;
    for (int k = 0; k < 3; k++) {
      float a = (q->b[k] - lo[k]) * inv[k], b = (q->b[k + 3] - lo[k]) * inv[k]; int s = 0;
      if (a > b) { float t = a; a = b; b = t; s = 1; }
      if (a > t0) { t0 = a; ax = k; sd = s; } if (b < t1) { t1 = b; bx = k; bs = !s; }
    }
    if (t0 > t1) continue;
    for (int pass = 0; pass < 2; pass++) {
      float t = pass ? t1 : t0; int A = pass ? bx : ax, S = pass ? bs : sd; if (t < tmin || t >= best) continue;
      float P[3] = {lo[0] + d[0] * t, lo[1] + d[1] * t, lo[2] + d[2] * t}, u, v;
      if (A == 0) { u = P[2]; v = 1 - P[1]; } else if (A == 1) { u = P[0]; v = P[2]; } else { u = P[0]; v = 1 - P[1]; }
      if (q->rot >> A & 1) { float w = u; u = v; v = w; }
      float col[4]; texel(q->tex[A * 2 + S], u, v, col); if (col[3] < 0.05f) continue;
      if (pass && col[3] < 0.99f) continue;
      best = t; h->t = t; memcpy(h->c, col, 16); h->n[0] = h->n[1] = h->n[2] = 0; h->n[A] = (S ? 1 : -1) * (pass ? -1.f : 1.f); ok = 1; break;
    }
  }
  h->glow = p->glow; return ok;
}
static int trace(const float *o, const float *d, float tmax, Hit *h, float tmin) {
  float inv[3]; int st[3]; for (int k = 0; k < 3; k++) { inv[k] = 1.f / (fabsf(d[k]) < 1e-7f ? 1e-7f : d[k]); st[k] = d[k] >= 0 ? 1 : -1; }
  float dim[3] = {SX, SY, SZ}, t = tmin, te = tmax;
  for (int k = 0; k < 3; k++) { float a = -o[k] * inv[k], b = (dim[k] - o[k]) * inv[k]; if (a > b) { float q = a; a = b; b = q; } if (a > t) t = a; if (b < te) te = b; }
  if (t >= te) return 0;
  int c[3]; float nx[3], dl[3]; int re = 1; t += 1e-4f;
  for (int guard = 0; guard < 3000; guard++) {               // 드물게 제자리걸음하는 광선을 끊는다
    if (re) { for (int k = 0; k < 3; k++) { c[k] = (int)floorf(o[k] + d[k] * t); if (c[k] < 0) c[k] = 0; if (c[k] >= dim[k]) c[k] = dim[k] - 1; nx[k] = (c[k] + (st[k] > 0) - o[k]) * inv[k]; dl[k] = fabsf(inv[k]); } re = 0; }
    int a = c[0] >> 3, b = c[1] >> 3, e = c[2] >> 3;
    if (!co[(b * CZ + e) * CX + a]) {
      float q = 1e9f; int C3[3] = {a, b, e}; for (int k = 0; k < 3; k++) { float r = ((C3[k] + (st[k] > 0)) * 8 - o[k]) * inv[k]; if (r < q) q = r; }
      t = (q > t ? q : t) + 2e-4f; if (t >= te) return 0; re = 1; continue;
    }
    if (pal[G(c[0], c[1], c[2])].kind && hitvox(c[0], c[1], c[2], o, d, inv, tmin, tmax, h)) return 1;
    int k = nx[0] < nx[1] ? (nx[0] < nx[2] ? 0 : 2) : (nx[1] < nx[2] ? 1 : 2);
    t = nx[k]; if (t >= te) return 0; c[k] += st[k]; nx[k] += dl[k]; if (c[k] < 0 || c[k] >= dim[k]) return 0;
  }
  return 0;
}
static float vis(const float *o, const float *d, float tmax) {
  float T = 1, tm = 1e-3f; Hit h; for (int i = 0; i < 12; i++) { if (!trace(o, d, tmax, &h, tm)) return T; T *= 1 - h.c[3]; if (T < 0.05f) return 0; tm = h.t + 2e-3f; } return T;
}
static inline float rnd(uint32_t *s) { *s ^= *s << 13; *s ^= *s >> 17; *s ^= *s << 5; return (*s & 0xffffff) / 16777216.f; }
static void sky(const float *d, float *c) { float u = d[1] < 0 ? 0 : d[1]; u = powf(u, 0.6f); c[0] = 0.62f - 0.42f * u; c[1] = 0.76f - 0.36f * u; c[2] = 0.93f - 0.16f * u; }
static void shade(float *o, float *d, float *out, uint32_t *s) {
  float T = 1, tm = 1e-3f; out[0] = out[1] = out[2] = 0; Hit h;
  for (int i = 0; i < 10; i++) {
    float c[3]; if (!trace(o, d, 1e9f, &h, tm)) { sky(d, c); for (int k = 0; k < 3; k++) out[k] += T * c[k]; return; }
    float P[3]; for (int k = 0; k < 3; k++) P[k] = o[k] + d[k] * h.t + h.n[k] * 2e-3f;
    float nl = h.n[0] * sun[0] + h.n[1] * sun[1] + h.n[2] * sun[2], L = 0; float sd[3];
    for (int k = 0; k < 3; k++) sd[k] = sun[k] + (rnd(s) - .5f) * 0.03f;
    if (nl > 0) L = nl * vis(P, sd, 400);
    float r1 = rnd(s) * 6.2831853f, r2 = rnd(s), q = sqrtf(r2), a[3] = {q * cosf(r1), q * sinf(r1), sqrtf(1 - r2)}, v[3];
    if (h.n[0] != 0) { v[0] = h.n[0] * a[2]; v[1] = a[0]; v[2] = a[1]; } else if (h.n[1] != 0) { v[1] = h.n[1] * a[2]; v[0] = a[0]; v[2] = a[1]; } else { v[2] = h.n[2] * a[2]; v[0] = a[0]; v[1] = a[1]; }
    float A = vis(P, v, 14), up_ = 0.75f + 0.25f * h.n[1];
    float sc[3] = {2.35f, 2.1f, 1.75f}, ac[3] = {0.62f, 0.74f, 0.95f}, bc[3] = {0.2f, 0.18f, 0.15f};
    float fog = 1 - expf(-h.t * 0.00015f), f0[3]; sky(d, f0);
    for (int k = 0; k < 3; k++) { float e = h.glow ? 2.2f : sc[k] * L + ac[k] * up_ * A + bc[k]; c[k] = h.c[k] * e * (1 - fog) + f0[k] * fog; out[k] += T * h.c[3] * c[k]; }
    T *= 1 - h.c[3]; if (T < 0.03f) return; tm = h.t + 2e-3f;
  }
}
static int row; static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static void *work(void *_) {
  for (;;) {
    pthread_mutex_lock(&mu); int y = row++; pthread_mutex_unlock(&mu); if (y >= H) return 0; uint32_t s = 2463534242u ^ (y * 7919u + 1);
    for (int x = 0; x < W; x++) {
      float a[3] = {0, 0, 0};
      for (int i = 0; i < SPP; i++) {
        float u = (2 * (x + rnd(&s)) / W - 1) * fv * W / H, v = (1 - 2 * (y + rnd(&s)) / H) * fv, d[3], c[3], o[3]; float n = 0;
        for (int k = 0; k < 3; k++) { d[k] = fw[k] + rt[k] * u + up[k] * v; n += d[k] * d[k]; } n = 1 / sqrtf(n); for (int k = 0; k < 3; k++) { d[k] *= n; o[k] = cam[k]; }
        shade(o, d, c, &s); for (int k = 0; k < 3; k++) a[k] += c[k] > 1.6f ? 1.6f : c[k];
      }
      for (int k = 0; k < 3; k++) img[(y * W + x) * 3 + k] = a[k] / SPP;
    }
  }
}
static void nrm(float *v) { float n = 1 / sqrtf(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]); for (int k = 0; k < 3; k++) v[k] *= n; }
int main(int c, char **v) {
  FILE *f = fopen(v[1], "rb"); int hd[6]; if (!f || fread(hd, 4, 6, f) != 6) return 1; SX = hd[0]; SY = hd[1]; SZ = hd[2]; NP = hd[3]; NB = hd[4]; NT = hd[5];
  size_t n = (size_t)SX * SY * SZ, r = 0; g = malloc(n * 2); pal = malloc(NP * sizeof(Pal)); box = malloc(NB * sizeof(Box)); tx = malloc((size_t)NT * 4096);
  r += fread(g, 2, n, f); r += fread(pal, sizeof(Pal), NP, f); r += fread(box, sizeof(Box), NB, f); r += fread(tx, 4096, NT, f); fclose(f); if (r != n + NP + NB + NT) return 2;
  CX = (SX + 7) / 8; CY = (SY + 7) / 8; CZ = (SZ + 7) / 8; co = calloc(CX * CY * CZ, 1);
  for (int y = 0; y < SY; y++) for (int z = 0; z < SZ; z++) for (int x = 0; x < SX; x++) if (pal[G(x, y, z)].kind) co[((y >> 3) * CZ + (z >> 3)) * CX + (x >> 3)] = 1;
  W = atoi(v[3]); H = atoi(v[4]); SPP = atoi(v[5]); for (int k = 0; k < 3; k++) { cam[k] = atof(v[6 + k]); fw[k] = atof(v[9 + k]) - cam[k]; } nrm(fw); fv = tanf(atof(v[12]) * 0.00872665f);
  float s0[3] = {0.55f, 0.75f, 0.5f}; for (int k = 0; k < 3; k++) sun[k] = c > 15 ? atof(v[13 + k]) : s0[k]; nrm(sun);
  rt[0] = -fw[2]; rt[1] = 0; rt[2] = fw[0]; nrm(rt); up[0] = rt[1] * fw[2] - rt[2] * fw[1]; up[1] = rt[2] * fw[0] - rt[0] * fw[2]; up[2] = rt[0] * fw[1] - rt[1] * fw[0];
  img = malloc((size_t)W * H * 12); pthread_t th[4]; for (int i = 0; i < 4; i++) pthread_create(&th[i], 0, work, 0); for (int i = 0; i < 4; i++) pthread_join(th[i], 0);
  f = fopen(v[2], "wb"); fwrite(img, 12, (size_t)W * H, f); fclose(f); return 0;
}
