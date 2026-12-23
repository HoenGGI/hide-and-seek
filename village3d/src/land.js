// 땅, 먼 산, 길, 개울, 하늘
import * as T from 'three';
import { U, SKY, FNOISE, patch, fbm, smooth, lerp, V3 } from './util.js';
import { S, N, HALF, H, ROAD, ROAD_W, STREAM, WATER_Y, maskTex, FIELDS, hillAmount, baseY } from './world.js';

export function makeLand(scene, tx) {
  // ---- 땅 ----
  const ground = patch(new T.MeshStandardMaterial({ roughness: 1 }), {
    uniforms: { uMask: { value: maskTex }, uNoise: { value: tx.noise }, uGrass: { value: tx.grass }, uDirt: { value: tx.dirt.map }, uDirtN: { value: tx.dirt.normalMap } },
    fPars: FNOISE + 'uniform sampler2D uMask,uGrass,uDirt,uDirtN; float gD;',
    fColor: /*glsl*/`{
      vec2 w=vWp.xz; vec3 mk=texture2D(uMask,w/${S}.+.5).rgb; if(max(abs(w.x),abs(w.y))>${HALF - 1}.)mk=vec3(0.);
      vec4 n=texture2D(uNoise,w*.19), n2=texture2D(uNoise,w*.017);
      vec3 g=mix(texture2D(uGrass,w*.31).rgb,texture2D(uGrass,w.yx*.071).rgb,.4);
      g*=mix(vec3(.72,.86,.62),vec3(1.22,1.08,.72),smoothstep(.25,.8,n2.r)); g*=.82+n.g*.4;
      float hill=smoothstep(1.,9.,vWp.y-4.5+n2.g*3.); vec3 lf=texture2D(uDirt,w*.23).rgb*vec3(.36,.40,.20); g=mix(g*vec3(.7,.82,.6),lf,hill*.55);
      vec3 d=mix(texture2D(uDirt,w*.37).rgb,texture2D(uDirt,w.yx*.11).rgb,.35)*(.8+n2.r*.35);
      vec3 mud=d*vec3(.42,.38,.33);
      gD=smoothstep(.22,.62,mk.r+(n.r-.5)*.55); float gM=smoothstep(.3,.6,mk.g+(n.r-.5)*.15);
      vec3 c=mix(g,d,gD); c=mix(c,mud,gM);
      float wet=smoothstep(${WATER_Y + .45},${WATER_Y - .05},vWp.y); c*=1.-wet*.5;
      diffuseColor.rgb=c; gD=max(gD,gM);
    }`,
    fNormal: `{vec2 q=texture2D(uDirtN,vWp.xz*.37).xy*2.-1.; normal=normalize(normal+(viewMatrix*vec4(q.x,0.,q.y,0.)).xyz*(.2+gD*.3));}`,
  });
  const g = new T.PlaneGeometry(S, S, N - 1, N - 1).rotateX(-Math.PI / 2), P = g.attributes.position, Q = g.attributes.normal;
  for (let i = 0; i < P.count; i++) P.setY(i, H(P.getX(i) * .999999, P.getZ(i) * .999999));
  g.computeVertexNormals(); Q.needsUpdate = true;
  const mesh = new T.Mesh(g, ground); mesh.receiveShadow = true; scene.add(mesh);

  // 바깥 언덕
  const n2 = 128, st = HALF / 16, g2 = new T.PlaneGeometry(st * n2, st * n2, n2, n2).rotateX(-Math.PI / 2), P2 = g2.attributes.position;
  for (let i = 0; i < P2.count; i++) { const x = P2.getX(i), z = P2.getZ(i), m = Math.max(Math.abs(x), Math.abs(z)); P2.setY(i, H(x, z) - (m < HALF - 2 ? 8 : 0)); }
  g2.computeVertexNormals(); scene.add(new T.Mesh(g2, ground));

  // ---- 먼 산줄기 ----
  const ridge = (x, z) => { x += (fbm(x * .004 + 9, z * .004, 2) - .5) * 160; z += (fbm(x * .004 + 30, z * .004 + 7, 2) - .5) * 160; let s = fbm(x * .0014 + 60, z * .0014 + 60, 2) * 1.15, a = .34, f = .0031, w = 1; for (let i = 0; i < 5; i++) { const n = fbm(x * f + 60 + i * 9, z * f + 60, 1) * 2 - 1, v = 1 - Math.sqrt(n * n + .012); s += v * a * w; w = .35 + v * .65; a *= .46; f *= 2.05; } return s - .25; };
  const nr = 46, na = 420, pos = [], idx = [];
  for (let j = 0; j <= nr; j++) for (let i = 0; i <= na; i++) {
    const a = i / na * Math.PI * 2, r = 330 * Math.pow(7, j / nr), x = Math.cos(a) * r, z = Math.sin(a) * r;
    const north = .72 + .42 * Math.max(0, -Math.sin(a)) + .12 * Math.sin(a * 3 + 1);
    const y = -34 + ridge(x, z) * north * (95 + smooth(330, 1500, r) * 420) * smooth(300, 760, r);
    pos.push(x, y, z); if (i && j) { const k = j * (na + 1) + i; idx.push(k - na - 2, k - na - 1, k, k - na - 2, k, k - 1); }
  }
  const mg = new T.BufferGeometry(); mg.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); mg.setIndex(idx); mg.computeVertexNormals();
  scene.add(new T.Mesh(mg, patch(new T.MeshLambertMaterial({ side: T.DoubleSide }), {
    uniforms: { uNoise: { value: tx.noise } }, fPars: FNOISE,
    fColor: `{vec4 a=texture2D(uNoise,vWp.xz*.012+vWp.y*.01),b=texture2D(uNoise,vWp.xz*.0021);diffuseColor.rgb=mix(vec3(.045,.085,.030),vec3(.15,.15,.05),smoothstep(.2,.85,a.g*.6+b.r*.5))*(.55+a.b*.8);}`,
  })));

  // ---- 콘크리트 농로 ----
  {
    const pos = [], uv = [], ix = []; let len = 0; const W = ROAD_W / 2;
    ROAD.forEach((p, i) => {
      const a = ROAD[Math.max(i - 1, 0)], b = ROAD[Math.min(i + 1, ROAD.length - 1)], dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz), nx = -dz / l, nz = dx / l; if (i) len += p.distanceTo(ROAD[i - 1]);
      const y = baseY(p.z) + .09; for (const [o, dy, u] of [[-W - .08, -.4, -.1], [-W, 0, 0], [-W, 0, 0], [0, .025, .5], [W, 0, 1], [W, 0, 1], [W + .08, -.4, 1.1]]) { pos.push(p.x + nx * o, y + dy, p.z + nz * o); uv.push(u * ROAD_W, len); }
      if (i) for (const c of [0, 2, 3, 5]) { const k = i * 7 + c; ix.push(k - 7, k + 1, k, k - 7, k - 6, k + 1); }
    });
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals();
    const m = new T.Mesh(g, patch(new T.MeshStandardMaterial({ roughness: .95, side: T.DoubleSide, normalMap: tx.concrete.normalMap, normalScale: new T.Vector2(.7, .7) }), {
      uniforms: { uNoise: { value: tx.noise }, uCon: { value: tx.concrete.map } }, fPars: FNOISE + 'uniform sampler2D uCon;',
      fColor: /*glsl*/`{vec2 q=vNormalMapUv; vec3 c=texture2D(uCon,q*.5).rgb*mix(vec3(.9),vec3(1.05,1.,.92),texture2D(uNoise,q*.05).r);
        vec4 n=texture2D(uNoise,q*.16),n3=texture2D(uNoise,q*.045+.3);
        float e=min(q.x,${ROAD_W}-q.x); c*=mix(.62,1.,smoothstep(.0,.45,e+(n.r-.5)*.4));
        float jx=abs(mod(q.y+2.,4.)-2.)+(n.g-.5)*.02; float j=1.-smoothstep(.012,.035,jx); c=mix(c,vec3(.09,.10,.045),j*.85);
        float cr=(1.-smoothstep(.0,.012,abs(n3.r-.52)))*smoothstep(.45,.6,n.r); c*=1.-cr*.55;
        float tr=smoothstep(.45,.0,abs(abs(q.x-${ROAD_W / 2})-.75)); c*=1.-tr*.1; c*=.78+n3.g*.4;
        c=mix(c,vec3(.33,.27,.18),smoothstep(.35,.0,e)*smoothstep(.4,.65,n.r)*.7);
        diffuseColor.rgb=c*.92;}`,
    })); m.receiveShadow = true; scene.add(m);
  }

  // ---- 개울물 ----
  {
    const pos = [], uv = [], ix = []; let len = 0;
    STREAM.forEach((p, i) => { const a = STREAM[Math.max(i - 1, 0)], b = STREAM[Math.min(i + 1, STREAM.length - 1)], dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz); if (i) len += p.distanceTo(STREAM[i - 1]); for (const o of [-4.6, 0, 4.6]) { pos.push(p.x - dz / l * o, WATER_Y, p.z + dx / l * o); uv.push(o, len); } if (i) for (const c of [0, 1]) { const k = i * 3 + c; ix.push(k - 3, k, k + 1, k - 3, k + 1, k - 2); } });
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(ix);
    const m = new T.Mesh(g, new T.ShaderMaterial({
      transparent: true, side: T.DoubleSide, depthWrite: false, uniforms: { ...U, uNoise: { value: tx.noise }, uLC: U.uLC },
      vertexShader: 'varying vec3 vWp;varying vec2 vU;void main(){vU=uv;vec4 p=modelMatrix*vec4(position,1.);vWp=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
      fragmentShader: /*glsl*/`varying vec3 vWp;varying vec2 vU;${SKY}uniform sampler2D uNoise;uniform vec3 uLC;
        float hh(vec2 p){return texture2D(uNoise,p*vec2(.30,.12)-vec2(.0,uTime*.055)).r+.6*texture2D(uNoise,p*vec2(.62,.33)+vec2(.02*uTime,-uTime*.11)).g+.18*texture2D(uNoise,p*.7-vec2(0.,uTime*.2)).b;}
        void main(){float e=.09;float h=hh(vU),a=hh(vU+vec2(e,0.)),b=hh(vU+vec2(0.,e));vec3 I=vWp-uCam;float d=length(I);I/=d;
          vec3 n=normalize(vec3((h-a)*.34,1.+d*.06,(h-b)*.34));
          float F=.07+.93*pow(1.-max(dot(-I,n),0.),2.6);vec3 R=reflect(I,n);R.y=abs(R.y)+.10;R=normalize(R);
          float tr=texture2D(uNoise,vWp.xz*.035).r;vec3 sk=mix(uZen*.72+uHor*.32,skyBase(R),.45)*mix(vec3(.42,.52,.38),vec3(1.12),smoothstep(.12,.42,R.y+tr*.22));
          float sp=pow(max(dot(R,uL),0.),380.)*9.;
          vec3 deep=(uZen*.22+uHor*.10)*vec3(.5,.95,.8);
          float shore=smoothstep(2.6,4.4,abs(vU.x)+(h-.8)*1.2);
          float foam=smoothstep(1.05,1.5,h)*.10;
          vec3 c=mix(deep,sk,F)+uLC*(sp+foam*.35)*.5;
          gl_FragColor=vec4(fogged(c,vWp),clamp(mix(mix(.66,.25,shore),1.,F)+foam,0.,1.));}`,
    })); m.renderOrder = 2; scene.add(m);
  }

  // ---- 하늘 ----
  const sky = new T.Mesh(new T.SphereGeometry(2400, 48, 24), new T.ShaderMaterial({
    side: T.BackSide, depthWrite: false, uniforms: { ...U, uNoise: { value: tx.noise }, uMoon: { value: V3(-.35, .5, -.7).normalize() } },
    vertexShader: 'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);gl_Position=p.xyww;}',
    fragmentShader: /*glsl*/`varying vec3 vD;${SKY}uniform sampler2D uNoise;uniform vec3 uMoon,uLC;
      float cl(vec2 p){vec4 a=texture2D(uNoise,p*.11+uTime*.0004),b=texture2D(uNoise,p*.37+uTime*.0009),c=texture2D(uNoise,p*1.3-uTime*.001);return a.r*.62+b.r*.27+c.r*.11;}
      float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
      void main(){vec3 r=normalize(vD);vec3 c=skyBase(r);float up=smoothstep(.01,.22,r.y);
        float s=max(dot(r,uSunDir),0.);
        // 별과 달
        if(uNight>.01&&r.y>0.){vec3 q=r*210.;vec2 g=vec2(atan(r.z,r.x)*120.,r.y*190.);vec2 i=floor(g),f=fract(g)-.5;float k=hs(i);vec2 o=(vec2(hs(i+3.),hs(i+7.))-.5)*.6;
          c+=vec3(.8,.9,1.)*smoothstep(.12,.0,length(f-o))*step(.93,k)*(.3+2.*hs(i+1.)*hs(i+5.))*(.75+.25*sin(uTime*2.+k*90.))*uNight*up;
          float m=dot(r,uMoon);float md=smoothstep(.99962,.99972,m);vec3 mc=vec3(1.,.96,.86)*(1.25+.5*texture2D(uNoise,r.xy*9.).r);c=mix(c,mc*1.6,md*uNight);c+=vec3(.35,.45,.6)*pow(max(m,0.),260.)*.22*uNight;}
        // 구름
        if(r.y>.0){vec2 p=r.xz/(r.y+.13)*1.5;float d=cl(p);vec2 ld=normalize(uSunDir.xz+1e-4)*.22;float d2=cl(p+ld);
          float a=smoothstep(.50,.72,d)*up;float lit=clamp(.55+(d-d2)*3.6,0.,1.);
          vec3 sh=mix(uHor,uZen,.45)*.82,li=uHor*.75+uLC*(.20+.35*pow(s,3.));
          c=mix(c,mix(sh,li,lit),a*.86);c+=uLC*pow(s,40.)*(1.-a)*.05;}
        c+=uLC*smoothstep(.99955,.99985,s)*14.*(1.-uNight)*step(-.02,r.y);
        gl_FragColor=vec4(c,1.);}`,
  })); sky.frustumCulled = false; sky.renderOrder = 1; scene.add(sky);
  return { ground: mesh };
}
