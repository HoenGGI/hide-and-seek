// 후처리: 접촉 그림자(AO), 빛 번짐, 빛내림, 톤매핑, 색보정
import * as T from 'three';
import { U } from './util.js';
const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Post {
  constructor(r) {
    this.r = r; this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new T.Mesh(new T.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.ao = true; this.samples = 4;
    const m = (fs, u, o) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false, ...o });
    const t = () => ({ value: null }), v2 = () => ({ value: new T.Vector2() });
    this.mAO = m(/*glsl*/`varying vec2 v;uniform sampler2D tD;uniform vec2 px;uniform mat4 iP,P;
      vec3 pos(vec2 u){u=(floor(u/px)+.5)*px;vec4 p=iP*vec4(vec3(u,texture2D(tD,u).r)*2.-1.,1.);return p.xyz/p.w;}
      void main(){float d0=texture2D(tD,v).r;if(d0>=.99999){gl_FragColor=vec4(1.);return;}vec3 p=pos(v);
        vec3 a=pos(v+vec2(px.x,0.))-p,b=p-pos(v-vec2(px.x,0.)),c=pos(v+vec2(0.,px.y))-p,d=p-pos(v-vec2(0.,px.y));
        vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));
        float R=.55+min(-p.z*.03,1.3),pr=R*P[1][1]/-p.z*.5;pr=min(pr,.16);
        float an=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832,o=0.;float as=P[0][0]/P[1][1];
        for(int i=0;i<14;i++){float t=(float(i)+.6)/14.;float q=an+float(i)*2.39996;vec3 s=pos(v+vec2(cos(q)*as,sin(q))*pr*sqrt(t)*t)-p;float l=length(s);o+=max(dot(s,n)/max(l,.001)-.12,0.)*(1.-smoothstep(R*.4,R*1.4,l));}
        o=1.-o/14.*2.6;gl_FragColor=vec4(mix(clamp(o,0.,1.),1.,smoothstep(45.,120.,-p.z)),-p.z,0.,1.);}`, { tD: t(), px: v2(), iP: { value: null }, P: { value: null } });
    this.mBl = m(`varying vec2 v;uniform sampler2D t0;uniform vec2 px;void main(){vec2 c=texture2D(t0,v).rg;float s=0.,w=0.;for(int x=-2;x<2;x++)for(int y=-2;y<2;y++){vec2 q=texture2D(t0,v+(vec2(x,y)+.5)*px).rg;float k=1./(1.+abs(q.g-c.g)*6./(.2+c.g*.05));s+=q.r*k;w+=k;}gl_FragColor=vec4(s/w,c.g,0.,1.);}`, { t0: t(), px: v2() });
    this.mDn = m(`varying vec2 v;uniform sampler2D t0;uniform vec2 px;uniform float th;vec3 s(vec2 o){vec3 c=min(texture2D(t0,v+o*px).rgb,vec3(24.));return c;}void main(){vec3 c=s(vec2(0.))*.25+(s(vec2(1.,1.))+s(vec2(-1.,1.))+s(vec2(1.,-1.))+s(vec2(-1.,-1.)))*.125+(s(vec2(2.,0.))+s(vec2(-2.,0.))+s(vec2(0.,2.))+s(vec2(0.,-2.)))*.0625;if(th>0.){float l=max(c.r,max(c.g,c.b));c*=smoothstep(th,th*2.6,l);}gl_FragColor=vec4(c,1.);}`, { t0: t(), px: v2(), th: { value: 0 } });
    this.mUp = m(`varying vec2 v;uniform sampler2D t0;uniform vec2 px;void main(){vec3 c=vec3(0.);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)c+=texture2D(t0,v+vec2(x,y)*px).rgb*(2.-abs(float(x)))*(2.-abs(float(y)))/16.;gl_FragColor=vec4(c*.72,1.);}`, { t0: t(), px: v2() }, { blending: T.AdditiveBlending, transparent: true });
    this.mRay = m(`varying vec2 v;uniform sampler2D tD,t0;uniform vec2 sun;uniform float k;void main(){vec2 d=(sun-v)/30.;vec2 p=v+d*fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));vec3 s=vec3(0.);float w=1.;for(int i=0;i<30;i++){if(texture2D(tD,p).r>.99999)s+=min(texture2D(t0,p).rgb,vec3(1.6))*w;p+=d;w*=.955;}gl_FragColor=vec4(s/30.*k,1.);}`, { tD: t(), t0: t(), sun: v2(), k: { value: 0 } });
    this.mOut = m(/*glsl*/`varying vec2 v;uniform sampler2D t0,tA,tB,tR;uniform float ex,uAO,uN,tm;uniform vec3 rc;uniform vec2 asp;
      vec3 aces(vec3 c){mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);c=a*c;c=(c*(c+.0245786)-.000090537)/(c*(.983729*c+.4329510)+.238081);return clamp(b*c,0.,1.);}
      void main(){vec3 c=texture2D(t0,v).rgb;if(uAO>.5){float a=texture2D(tA,v).r;c*=mix(vec3(a),vec3(1.),vec3(.10,.05,.0)*(1.-a)+.04);}
        c+=texture2D(tB,v).rgb*.085+texture2D(tR,v).rgb*rc;
        c=aces(c*ex/.6);float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.12);
        c=mix(c,c*c*(3.-2.*c),.16);c+=mix(vec3(-.006,.0,.012),vec3(.012,.004,-.010),l)*(1.-uN);
        vec2 q=(v-.5)*asp;c*=1.-dot(q,q)*.42;
        c=mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055,step(.0031308,c));
        c+=(fract(sin(dot(gl_FragCoord.xy+tm,vec2(12.9898,78.233)))*43758.5453)-.5)*.016;gl_FragColor=vec4(c,1.);}`, { t0: t(), tA: t(), tB: t(), tR: t(), ex: { value: 1 }, uAO: { value: 1 }, uN: U.uNight, tm: { value: 0 }, rc: { value: new T.Vector3() }, asp: v2() });
  }
  size(w, h) {
    this.free?.(); const H = { type: T.HalfFloatType, depthBuffer: false }, rt = (a, b, o = H) => new T.WebGLRenderTarget(Math.max(1, a | 0), Math.max(1, b | 0), o);
    this.w = w; this.h = h; this.main = rt(w, h, { type: T.HalfFloatType, samples: this.samples, depthTexture: new T.DepthTexture(w, h, T.UnsignedIntType) });
    this.a0 = rt(w / 2, h / 2); this.a1 = rt(w / 2, h / 2); this.b = []; for (let i = 1; i <= 6; i++) this.b.push(rt(w >> i, h >> i)); this.ray = rt(w / 4, h / 4);
    this.free = () => { this.main.depthTexture.dispose();[this.main, this.a0, this.a1, this.ray, ...this.b].forEach(t => t.dispose()); };
  }
  pass(m, to, clear = true) { this.q.material = m; this.r.autoClear = clear; this.r.setRenderTarget(to); this.r.render(this.q, this.cam); }
  render(scene, cam, sunPos, look) {
    const { r, main, b } = this, D = main.depthTexture; r.autoClear = true; r.setRenderTarget(main); r.render(scene, cam);
    if (this.ao) { const u = this.mAO.uniforms; u.tD.value = D; u.px.value.set(1 / this.w, 1 / this.h); u.iP.value = cam.projectionMatrixInverse; u.P.value = cam.projectionMatrix; this.pass(this.mAO, this.a0); this.mBl.uniforms.t0.value = this.a0.texture; this.mBl.uniforms.px.value.set(2 / this.w, 2 / this.h); this.pass(this.mBl, this.a1); }
    let src = main; b.forEach((t, i) => { const u = this.mDn.uniforms; u.t0.value = src.texture; u.px.value.set(1 / src.width, 1 / src.height); u.th.value = i ? 0 : look.th; this.pass(this.mDn, t); src = t; });
    for (let i = b.length - 1; i > 0; i--) { this.mUp.uniforms.t0.value = b[i].texture; this.mUp.uniforms.px.value.set(1 / b[i].width, 1 / b[i].height); this.pass(this.mUp, b[i - 1], false); }
    const s = sunPos.clone().project(cam), f = Math.max(0, 1 - Math.max(Math.abs(s.x), Math.abs(s.y)) / 1.7) * (s.z < 1 ? 1 : 0) * look.rays, R = this.mRay.uniforms; R.tD.value = D; R.t0.value = b[0].texture; R.t0.value = main.texture; R.sun.value.set(s.x * .5 + .5, s.y * .5 + .5); R.k.value = f; this.pass(this.mRay, this.ray);
    const o = this.mOut.uniforms; o.t0.value = main.texture; o.tA.value = this.a1.texture; o.tB.value = b[0].texture; o.tR.value = this.ray.texture; o.ex.value = look.exposure; o.uAO.value = this.ao ? 1 : 0; o.tm.value = (o.tm.value + 1.37) % 61; o.rc.value.copy(look.rayCol); o.asp.value.set(Math.min(1.3, this.w / this.h), 1); this.pass(this.mOut, null); r.autoClear = true;
  }
}
