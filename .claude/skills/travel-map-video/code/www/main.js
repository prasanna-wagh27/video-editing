import * as THREE from './three.module.js';
import {P,legs,stones,labels,cam,END,K,LAST} from './timeline.js';
const W=1080,H=1920,R=6371,D2=Math.PI/180;
const q=new URLSearchParams(location.search),SC=+(q.get('s')||1);
const rn=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});rn.setPixelRatio(1);rn.setSize(W*SC,H*SC,false);rn.autoClear=false;
const out=document.createElement('canvas');out.width=W*SC;out.height=H*SC;document.body.append(out);const g=out.getContext('2d');
const scene=new THREE.Scene(),vs=new THREE.Scene(),sky=new THREE.Scene(),C=new THREE.PerspectiveCamera(42,W/H,1,1e5);
const dir=(lo,la)=>new THREE.Vector3(Math.cos(la*D2)*Math.cos(lo*D2),Math.cos(la*D2)*Math.sin(lo*D2),Math.sin(la*D2));
const mx=lo=>(lo+180)/360,my=la=>{const s=Math.sin(la*D2);return .5-Math.log((1+s)/(1-s))/(4*Math.PI)};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t;
const U={ex:{value:2},dist:{value:1000},cp:{value:new THREE.Vector3()},fog:{value:1},px:{value:new THREE.Vector2(W*SC,H*SC)},haze:{value:new THREE.Vector3(.74,.84,.95)}};
const maps={};
const TV=`attribute float h;attribute vec2 m;varying vec2 vU,vM;varying vec3 vP,vN;uniform float ex;uniform vec4 r1,r2;uniform float w1,w2;
float ins(vec4 r,vec2 p){vec2 a=(p-r.xy)/(r.zw-r.xy);a=min(a,1.-a);return min(a.x,a.y)/.07;}
void main(){vU=uv;vM=m;float s=max(smoothstep(.5,1.,ins(r1,m))*w1,smoothstep(.5,1.,ins(r2,m))*w2);
vec3 p=position*(${R}.+h*ex-s*(1.2*ex+2.));vP=p;vN=position;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const TF=`precision highp float;varying vec2 vU,vM;varying vec3 vP,vN;uniform sampler2D t;uniform vec4 r0;uniform float w0,dist,fog;uniform vec3 cp,haze;
void main(){vec3 c=texture2D(t,vU).rgb;vec2 a=(vM-r0.xy)/(r0.zw-r0.xy);a=min(a,1.-a);float al=smoothstep(0.,.5,min(a.x,a.y)/.07)*w0;if(w0>1.5)al=1.;if(al<.004)discard;
vec3 v=cp-vP;float d=length(v);v/=d;
float f=1.-exp(-max(d-dist*1.12,0.)/(dist*2.1+60.));c=mix(c,haze,f*.95*fog);
float rim=pow(1.-max(dot(vN,v),0.),3.2)*(1.-fog);c=mix(c,vec3(.36,.62,1.),rim*.9);
gl_FragColor=vec4(c,al);}`;
async function patch(n,ord){
 const j=await(await fetch(n+'.json')).json(),hb=new Float32Array(await(await fetch(n+'.bin')).arrayBuffer());
 const tx=await new THREE.TextureLoader().loadAsync(n+'.jpg');tx.colorSpace=THREE.NoColorSpace;tx.anisotropy=4;tx.generateMipmaps=true;tx.minFilter=THREE.LinearMipmapLinearFilter;
 const N=j.w*j.h,ps=new Float32Array(N*3),uv=new Float32Array(N*2),m=new Float32Array(N*2),h=new Float32Array(N),[x0,y0,x1,y1]=j.b;
 for(let y=0,i=0;y<j.h;y++){const v=y/(j.h-1),my_=mix(y0,y1,v),la=Math.atan(Math.sinh(Math.PI*(1-2*my_)))/D2;for(let x=0;x<j.w;x++,i++){const u=x/(j.w-1),mx_=mix(x0,x1,u);let L=la;if(n=='W'&&y==0)L=90;if(n=='W'&&y==j.h-1)L=-90;const d=dir(mx_*360-180,L);ps[i*3]=d.x;ps[i*3+1]=d.y;ps[i*3+2]=d.z;uv[i*2]=u;uv[i*2+1]=1-v;m[i*2]=mx_;m[i*2+1]=my_;h[i]=hb[i]/1000;}}
 const ix=new Uint32Array((j.w-1)*(j.h-1)*6);let k=0;for(let y=0;y<j.h-1;y++)for(let x=0;x<j.w-1;x++){const a=y*j.w+x,b=a+1,c=a+j.w,d=c+1;ix[k++]=a;ix[k++]=c;ix[k++]=b;ix[k++]=b;ix[k++]=c;ix[k++]=d;}
 const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.BufferAttribute(ps,3));G.setAttribute('uv',new THREE.BufferAttribute(uv,2));G.setAttribute('m',new THREE.BufferAttribute(m,2));G.setAttribute('h',new THREE.BufferAttribute(h,1));G.setIndex(new THREE.BufferAttribute(ix,1));
 const z=()=>({value:new THREE.Vector4(-9,-9,-8,-8)});
 const M=new THREE.ShaderMaterial({vertexShader:TV,fragmentShader:TF,transparent:n!='W',polygonOffset:true,polygonOffsetFactor:-ord,polygonOffsetUnits:-ord*8,uniforms:{t:{value:tx},r0:{value:new THREE.Vector4(...j.b)},w0:{value:n=='W'?2:1},r1:z(),r2:z(),w1:{value:0},w2:{value:0},...U}});
 const O=new THREE.Mesh(G,M);O.frustumCulled=false;O.renderOrder=ord;scene.add(O);maps[n]={j,hb,O,M};
}
function hAt(lo,la,ns='DCBA'){const X=mx(lo),Y=my(la);for(const n of ns){const {j,hb}=maps[n],[a,b,c,d]=j.b,u=(X-a)/(c-a),v=(Y-b)/(d-b);if(u<.035||v<.035||u>.965||v>.965)continue;const x=u*(j.w-1),y=v*(j.h-1),i=Math.floor(x),k=Math.floor(y),f=x-i,e=y-k,G=(p,q)=>hb[Math.min(k+q,j.h-1)*j.w+Math.min(i+p,j.w-1)];return((G(0,0)*(1-f)+G(1,0)*f)*(1-e)+(G(0,1)*(1-f)+G(1,1)*f)*e)/1000;}return 0;}
await Promise.all([['W',0],['A',1],['B',2],['C',2],['D',3]].map(a=>patch(...a)));
{const s=(n,a,b)=>{const u=maps[n].M.uniforms;u.r1.value.set(...maps[a].j.b);if(b)u.r2.value.set(...maps[b].j.b)};s('W','A');s('A','B','C');s('C','D');}
// ---- sky
const skyM=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{...U,iv:{value:new THREE.Matrix4()},low:{value:0}},vertexShader:`varying vec2 v;void main(){v=position.xy;gl_Position=vec4(position.xy,0.,1.);}`,
fragmentShader:`precision highp float;varying vec2 v;uniform mat4 iv;uniform vec3 cp,haze;uniform float low;
float hs(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
void main(){vec4 f=iv*vec4(v,1.,1.);vec3 r=normalize(f.xyz/f.w-cp);float b=dot(-cp,r);float cr=length(cp);float a=(b>0.?sqrt(max(cr*cr-b*b,0.)):cr)-${R}.;
vec3 s=vec3(.012,.018,.04);vec3 k=r*170.;vec3 c=floor(k);float n=hs(c);float st=n>.985?smoothstep(.32,.0,length(fract(k)-.5))*(.4+.6*hs(c+3.)):0.;s+=st;
s+=vec3(.25,.52,1.)*exp(-max(a,0.)/170.)*1.15+vec3(.7,.85,1.)*exp(-max(a,0.)/40.)*.6;
float el=asin(clamp(dot(r,cp/cr),-1.,1.))+acos(clamp(${R}./cr,0.,1.));vec3 day=mix(haze,vec3(.13,.38,.78),smoothstep(-.02,.30,el));gl_FragColor=vec4(mix(s,day,low),1.);}`});
{const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),skyM);m.frustumCulled=false;sky.add(m);}
// ---- clouds
const ct=await new THREE.TextureLoader().loadAsync('clouds.png');ct.colorSpace=THREE.NoColorSpace;ct.wrapS=THREE.RepeatWrapping;
const cloudM=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:{value:ct},o:{value:1},off:{value:0},cp:U.cp},vertexShader:`varying vec2 u;varying vec3 p;void main(){u=uv;p=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
fragmentShader:`precision highp float;varying vec2 u;varying vec3 p;uniform sampler2D t;uniform float o,off;uniform vec3 cp;void main(){vec2 w=u+vec2(off,0.);float a=texture2D(t,w).r;float s=texture2D(t,w+vec2(.0016,-.0016)).r;float f=max(dot(normalize(p),normalize(cp-p)),0.);gl_FragColor=vec4(mix(vec3(1.),vec3(.62,.70,.82),clamp(s*1.1-a*.55,0.,1.)),a*.92*o*smoothstep(.0,.35,f));}`});
{const G=new THREE.SphereGeometry(R+95,192,96);G.rotateX(Math.PI/2);const m=new THREE.Mesh(G,cloudM);m.renderOrder=20;m.frustumCulled=false;scene.add(m);}
// ---- routes
const RT=await(await fetch('routes.json')).json();
const LV=`attribute vec3 pa,pb;attribute float h,ha,hb,s,side;varying float vS,vD;uniform float ex,lift,wd;uniform vec2 px;
void main(){mat4 m=projectionMatrix*viewMatrix;vec4 c=m*vec4(position*(${R}.+h*ex+lift),1.),a=m*vec4(pa*(${R}.+ha*ex+lift),1.),b=m*vec4(pb*(${R}.+hb*ex+lift),1.);
vS=s;vD=side;if(c.w<=0.01||a.w<=0.01||b.w<=0.01){gl_Position=vec4(9.,9.,9.,1.);return;}
vec2 A=a.xy/a.w*px,B=b.xy/b.w*px,Q=c.xy/c.w*px;vec2 t1=Q-A,t2=B-Q;float l1=length(t1),l2=length(t2);t1=l1>.001?t1/l1:vec2(0.);t2=l2>.001?t2/l2:vec2(0.);vec2 t=t1+t2;t=length(t)>.05?normalize(t):(l1>.001?t1:vec2(1.,0.));
vec2 n=vec2(-t.y,t.x);c.xy+=n*side*wd*2./px*c.w;gl_Position=c;}`;
const LF=`precision highp float;varying float vS,vD;uniform float head,tail,wd,op,mode;uniform vec3 col;void main(){if(vS>head||vS<tail)discard;float d=abs(vD);float a;vec3 c=col;
if(mode<.5){a=exp(-d*d*6.5)*.42*(1.-smoothstep(.8,1.,d));}else{a=1.-smoothstep(1.-2.2/wd,1.,d);if(mode>1.5)c=mix(col,vec3(1.),smoothstep(.55,.1,d)*.65);}
gl_FragColor=vec4(c,a*op);}`;
const L=legs.map(([n,rev,t0,t1,col,veh,date,xtra,arr],i)=>{
 let p=RT[n].pts.slice();if(rev)p.reverse();const N=p.length,km=Math.round(RT[n].km)+xtra;
 const d=p.map(a=>dir(...a)),h=p.map(a=>hAt(...a));
 if(n=='man_kok'){let a=-1,b=-1;p.forEach((q,i)=>{if(q[1]>32.364&&q[1]<32.444&&q[0]<77.172){if(a<0)a=i;b=i;}});let h0=h[a],h1=h[b];for(let i=a;i<=b;i++)h[i]=mix(h0,h1,(i-a)/(b-a));}
 const s=[0];for(let i=1;i<N;i++)s.push(s[i-1]+d[i].distanceTo(d[i-1])*R);const T=s[N-1];
 const F=k=>new Float32Array(N*2*k),ps=F(3),pa=F(3),pb=F(3),hh=F(1),ha=F(1),hb=F(1),S=F(1),sd=F(1),ix=[];
 for(let i=0;i<N;i++)for(let e=0;e<2;e++){const k=i*2+e,a=Math.max(i-1,0),b=Math.min(i+1,N-1);d[i].toArray(ps,k*3);d[a].toArray(pa,k*3);d[b].toArray(pb,k*3);hh[k]=h[i];ha[k]=h[a];hb[k]=h[b];S[k]=s[i];sd[k]=e*2-1;if(e&&i<N-1)ix.push(k-1,k,k+1,k,k+2,k+1);}
 const G=new THREE.BufferGeometry();const B=(n,a,k)=>G.setAttribute(n,new THREE.BufferAttribute(a,k));B('position',ps,3);B('pa',pa,3);B('pb',pb,3);B('h',hh,1);B('ha',ha,1);B('hb',hb,1);B('s',S,1);B('side',sd,1);G.setIndex(ix);
 const head={value:0},tail={value:0},lift={value:1},op={value:1},main=col!='#ffb703';
 const k0=.72,mk=(mode,wd,c,ro,dt,o)=>{const M=new THREE.ShaderMaterial({vertexShader:LV,fragmentShader:LF,transparent:true,depthWrite:false,depthTest:dt,side:THREE.DoubleSide,uniforms:{ex:U.ex,px:U.px,head,tail,lift,wd:{value:wd*SC*k0},col:{value:new THREE.Color().setStyle(c,THREE.LinearSRGBColorSpace)},mode:{value:mode},op:{value:o}}});if(mode==0){M.blending=THREE.CustomBlending;M.blendEquation=THREE.AddEquation;M.blendSrc=THREE.SrcAlphaFactor;M.blendDst=THREE.OneFactor;}
  const m=new THREE.Mesh(G,M);m.frustumCulled=false;m.renderOrder=ro+i*.01;m.userData.o=o;scene.add(m);return m;};
 const k=main?1:.72;const ms=[mk(1,6*k,col,5,false,main?.62:.0),mk(0,30*k,col,6,true,main?.8:.45),mk(1,11*k,'#140d08',7,true,.75),mk(2,7*k,col,8,true,1)];
 return{n,t0,t1,col,veh,date,arr,km,T,s,d,h,head,tail,lift,ms,main};
});
const ease=x=>{x=cl(x);return mix(x,.5-.5*Math.cos(Math.PI*x),.75)};
function at(l,s){s=cl(s,0,l.T);let a=0,b=l.s.length-1;while(b-a>1){const m=(a+b)>>1;l.s[m]<=s?a=m:b=m}const f=(s-l.s[a])/(l.s[b]-l.s[a]||1);return{d:l.d[a].clone().lerp(l.d[b],f).normalize(),h:mix(l.h[a],l.h[b],f)}}
function cur(t){let k=0;for(let i=0;i<L.length;i++)if(t>=L[i].t0)k=i;return L[k]}
const headD=t=>{const l=cur(t);return at(l,ease((t-l.t0)/(l.t1-l.t0))*l.T).d};
// ---- vehicles
const std=(c,r=.45,m=0)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m});
const ext=(pts,w,b,mat)=>{const s=new THREE.Shape();pts.forEach((p,i)=>i?s.lineTo(...p):s.moveTo(...p));const G=new THREE.ExtrudeGeometry(s,{depth:w-2*b,bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelSegments:3});G.translate(0,0,-(w-2*b)/2);G.rotateX(Math.PI/2);return new THREE.Mesh(G,mat)};// x fwd, z up
function car(){const o=new THREE.Group(),b=std('#f4f1ea',.3),k=std('#15181c',.25),y=std('#ffd21f',.4),t=std('#101010',.8);
 o.add(ext([[-1.0,.3],[1.0,.3],[1.03,.62],[.5,.72],[-1.0,.74]],.92,.06,b));o.add(ext([[-.95,.72],[.42,.72],[.12,1.08],[-.9,1.1]],.82,.05,k));const rf=ext([[-.88,1.1],[.1,1.08],[.08,1.15],[-.86,1.17]],.84,.03,b);o.add(rf);
 for(const x of[-.62,.6])for(const z of[-.44,.44]){const w=new THREE.Mesh(new THREE.CylinderGeometry(.24,.24,.18,20),t);w.position.set(x,z,.24);o.add(w);const c=new THREE.Mesh(new THREE.CylinderGeometry(.11,.11,.19,14),b);c.position.copy(w.position);o.add(c)}
 for(const z of[-.3,.3]){const l=new THREE.Mesh(new THREE.BoxGeometry(.06,.18,.12),new THREE.MeshBasicMaterial({color:'#fff3c0'}));l.position.set(1.07,z,.55);o.add(l);const r=new THREE.Mesh(new THREE.BoxGeometry(.05,.14,.12),new THREE.MeshBasicMaterial({color:'#ff2a1a'}));r.position.set(-1.05,z,.6);o.add(r)}
 const bag=ext([[-.7,1.2],[-.1,1.2],[-.14,1.4],[-.66,1.42]],.6,.05,std('#ff6a2b',.7));o.add(bag);return o}
function coach(loco){const o=new THREE.Group(),b=std(loco?'#f3efe6':'#c8202c',.35),s=std(loco?'#c8202c':'#d9dcdf',.4),k=std('#12161b',.2),t=std('#22262a',.8);
 o.add(ext(loco?[[-1.1,.25],[1.12,.25],[1.2,.55],[1.0,1.02],[-1.1,1.02]]:[[-1.15,.25],[1.15,.25],[1.15,1.0],[-1.15,1.0]],.74,.07,b));o.add(ext([[-1.05,1.03],[.95,1.03],[.9,1.12],[-1.0,1.12]],.6,.04,s));
 const st=new THREE.Mesh(new THREE.BoxGeometry(loco?1.9:2.2,.77,.16),loco?s:k);st.position.set(loco?-.05:0,0,loco?.5:.72);o.add(st);
 if(loco){const w=new THREE.Mesh(new THREE.BoxGeometry(.1,.62,.26),k);w.position.set(1.12,0,.82);w.rotation.y=-.38;o.add(w);const l=new THREE.Mesh(new THREE.BoxGeometry(.08,.2,.1),new THREE.MeshBasicMaterial({color:'#fff3c0'}));l.position.set(1.25,0,.5);o.add(l)}
 const f=new THREE.Mesh(new THREE.BoxGeometry(2,.5,.24),t);f.position.z=.14;o.add(f);return o}
const vCar=car(),vTr=[coach(1),coach(0),coach(0),coach(0)];
const sh=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.ShaderMaterial({transparent:true,depthWrite:false,depthTest:false,vertexShader:`varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec2 u;void main(){gl_FragColor=vec4(0.,0.,0.,.55*smoothstep(1.,.25,length(u)));}`}));
const shs=vTr.map(()=>sh.clone());
vs.add(vCar,...vTr,...shs,new THREE.HemisphereLight('#dfeaff','#6b5a45',1.5));const sun=new THREE.DirectionalLight('#fff0d8',3.2);vs.add(sun,sun.target);
function place(o,l,s,size,shd){const a=at(l,s),e=Math.max(size*.9,l.T*.002),b=at(l,s+e),c=at(l,s-e);const up=a.d.clone(),f=b.d.clone().sub(c.d);f.addScaledVector(up,-f.dot(up)).normalize();const r=up.clone().cross(f);
 const m=new THREE.Matrix4().makeBasis(f,r,up);o.quaternion.setFromRotationMatrix(m);o.position.copy(a.d).multiplyScalar(R+a.h*U.ex.value+l.lift.value);o.scale.setScalar(size);o.visible=true;shd.visible=true;shd.quaternion.copy(o.quaternion);shd.position.copy(o.position);shd.scale.set(size*3.3,size*1.9,1);}
// ---- camera
function pch(k,t){const n=cam.length;let i=0;while(i<n-2&&t>=cam[i+1][0])i++;const V=j=>k==3?Math.log(cam[j][3]):cam[j][k],x=j=>cam[j][0];const sl=j=>(V(j+1)-V(j))/(x(j+1)-x(j));
 const tg=j=>{if(j==0||j==n-1)return 0;const a=sl(j-1),b=sl(j);if(a*b<=0)return 0;const h0=x(j)-x(j-1),h1=x(j+1)-x(j),w1=2*h1+h0,w2=h1+2*h0;return(w1+w2)/(w1/a+w2/b)};
 const h=x(i+1)-x(i),u=cl((t-x(i))/h),u2=u*u,u3=u2*u;const r=(2*u3-3*u2+1)*V(i)+(u3-2*u2+u)*h*tg(i)+(-2*u3+3*u2)*V(i+1)+(u3-u2)*h*tg(i+1);return k==3?Math.exp(r):r}
let sH=null;
function ctr(t){const c=dir(pch(1,t),pch(2,t)),f=pch(6,t);if(f>.001){const a=new THREE.Vector3();let W=0;for(let i=-10;i<=10;i++){const w=Math.exp(-i*i/36);a.addScaledVector(headD(t+i*.13),w);W+=w}c.lerp(a.normalize(),f).normalize();}return c}
function setCam(t){const c=ctr(t);
 const dist=pch(3,t),p=pch(4,t)*D2,b=pch(5,t)*D2;
 const X=[[60,1.35],[150,1.6],[350,2.1],[1000,4],[2500,7],[8000,12]];let ex=X[0][1];for(let i=0;i<X.length-1;i++)if(dist>X[i][0])ex=mix(X[i][1],X[i+1][1],cl(Math.log(dist/X[i][0])/Math.log(X[i+1][0]/X[i][0])));U.ex.value=ex;U.dist.value=dist;
 let h=0,n=0;const r=dist*.0011;for(let k=-7;k<=7;k++){const q=ctr(cl(t+k*.12,0,END)),la=Math.asin(q.z)/D2,lo=Math.atan2(q.y,q.x)/D2,w=Math.exp(-k*k/18);for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++){h+=w*hAt(lo+i*r*.35,la+j*r*.35);n+=w}}h/=n;
 const e=new THREE.Vector3(-c.y,c.x,0).normalize(),no=c.clone().cross(e);const fw=no.clone().multiplyScalar(Math.cos(b)).addScaledVector(e,Math.sin(b));
 const T=c.clone().multiplyScalar(R+h*ex);C.position.copy(T).addScaledVector(c,dist*Math.cos(p)).addScaledVector(fw,-dist*Math.sin(p));C.up.copy(fw).multiplyScalar(Math.cos(p)).addScaledVector(c,Math.sin(p));C.lookAt(T);
 const alt=C.position.length()-R;C.near=Math.max(dist*.04,.5);C.far=dist*1.2+Math.sqrt(2*R*alt+alt*alt)*1.3+400;C.updateProjectionMatrix();C.updateMatrixWorld();
 U.cp.value.copy(C.position);const low=1-ss(900,3800,dist);U.fog.value=low;skyM.uniforms.low.value=low;skyM.uniforms.iv.value.copy(C.projectionMatrix).multiply(C.matrixWorldInverse).invert();
 cloudM.uniforms.o.value=ss(1500,5200,dist);cloudM.uniforms.off.value=.36+t*.0009;
 const wB=1-ss(1500,2600,dist),wD=1-ss(330,520,dist);maps.B.M.uniforms.w0.value=maps.C.M.uniforms.w0.value=wB;maps.D.M.uniforms.w0.value=wD;maps.B.O.visible=maps.C.O.visible=wB>0;maps.D.O.visible=wD>0;maps.A.M.uniforms.w1.value=maps.A.M.uniforms.w2.value=wB;maps.C.M.uniforms.w1.value=wD;maps.W.M.uniforms.w1.value=1;
 return{dist,ex,fw,c}}
const prj=(lo,la,up=0)=>{const v=dir(lo,la).multiplyScalar(R+hAt(lo,la)*U.ex.value+up).project(C);return[(v.x*.5+.5)*W,(.5-v.y*.5)*H,v.z]};
// ---- overlay
const F=(w,s)=>`${w} ${s}px Overpass`;
const back=x=>{x=cl(x);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
function txt(s,x,y,f,c,al='left',o=null,ow=0){g.font=f;g.textAlign=al;g.textBaseline='alphabetic';if(o){g.strokeStyle=o;g.lineWidth=ow;g.lineJoin='round';g.strokeText(s,x,y)}g.fillStyle=c;g.fillText(s,x,y)}
function label(name,x,y,a,al){g.globalAlpha=a;g.beginPath();g.arc(x,y,9,0,7);g.fillStyle='#140d08';g.fill();g.beginPath();g.arc(x,y,6,0,7);g.fillStyle='#fff';g.fill();txt(name,x+al*18,y+11,F(700,33),'#fff',al>0?'left':'right','rgba(16,10,6,.82)',8);g.globalAlpha=1}
function stone(name,cap,sub,x,y,k,a,sd){if(a<=0)return;g.save();g.font=F(800,60);{const w0=Math.max(250,g.measureText(name).width+72)/2;x=cl(x+sd*(w0+88),w0+30,W-w0-40)}g.globalAlpha=a;g.translate(x,y);g.scale(k,k);
 g.font=F(800,60);const w=Math.max(250,g.measureText(name).width+72),h=236,r=w/2,cr=Math.min(r,110),yT=-h-34;
 g.fillStyle='rgba(0,0,0,.35)';g.beginPath();g.ellipse(10,2,w*.52,15,0,0,7);g.fill();
 const sh=(dx,dy)=>{g.beginPath();g.moveTo(-w/2+dx,0+dy);g.lineTo(-w/2+dx,yT+cr+dy);g.bezierCurveTo(-w/2+dx,yT+cr*.32+dy,-w/2+cr*.5+dx,yT+dy,-w/2+cr+dx,yT+dy);g.lineTo(w/2-cr+dx,yT+dy);g.bezierCurveTo(w/2-cr*.5+dx,yT+dy,w/2+dx,yT+cr*.32+dy,w/2+dx,yT+cr+dy);g.lineTo(w/2+dx,0+dy);g.closePath()};
 for(let i=16;i>0;i--){sh(i,-i*.45);g.fillStyle=i>14?'#8d8778':'#a79f8e';g.fill()}
 sh(0,0);const G=g.createLinearGradient(-w/2,0,w/2,0);G.addColorStop(0,'#fffdf6');G.addColorStop(1,'#ece5d6');g.fillStyle=G;g.fill();g.save();g.clip();const Y=g.createLinearGradient(-w/2,0,w/2,0);Y.addColorStop(0,'#ffd83a');Y.addColorStop(1,'#f5b80c');g.fillStyle=Y;g.fillRect(-w/2,yT,w,104);g.fillStyle='rgba(0,0,0,.10)';g.fillRect(-w/2,-16,w,16);g.restore();
 txt(cap,0,yT+76,F(800,42),'#17130c','center');txt(name,0,yT+176,F(800,60),'#17130c','center');txt(sub,0,yT+226,F(600,32),'#5d5342','center');g.restore();g.globalAlpha=1}
function rr(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function odo(v,cx,y,k){const n=5,cw=66,ch=92,gp=6,tw=n*cw+(n-1)*gp;g.save();g.translate(cx,y);g.scale(k,k);g.translate(-tw/2-38,0);
 rr(-14,-14,tw+28,ch+28,18);g.fillStyle='rgba(18,14,10,.88)';g.fill();
 for(let i=0;i<n;i++){const p=Math.pow(10,n-1-i);let d=v/p;let base=Math.floor(d),fr=d-base;const low=p==1?fr:cl((v%p)/p*p-(p-1));fr=p==1?fr:low;const x=i*(cw+gp),last=i==n-1;g.save();rr(x,0,cw,ch,8);g.clip();const G=g.createLinearGradient(0,0,0,ch);const a=last?['#c9c2b2','#fffaf0','#c9c2b2']:['#0c0c0d','#34353a','#0c0c0d'];G.addColorStop(0,a[0]);G.addColorStop(.5,a[1]);G.addColorStop(1,a[2]);g.fillStyle=G;g.fillRect(x,0,cw,ch);
  const f=ss(0,1,fr);for(let j=0;j<2;j++)txt(String((base+j)%10),x+cw/2,ch*.75+(j-f)*ch,F(700,70),last?'#d42a1c':'#fff','center');g.restore()}
 txt('km',tw+28,ch*.75,F(700,48),'#fff','left','rgba(16,10,6,.7)',8);g.restore()}
const MON=['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC'];
const fmt=ms=>{const d=new Date(ms);return`${d.getUTCDate()} ${MON[d.getUTCMonth()]} ${d.getUTCFullYear()}`};
const nm={ambala:'Ambala',chandigarh:'Chandigarh',shimla:'Shimla',kasol:'Kasol',manali:'Manali',koksar:'Koksar',amritsar:'Amritsar',mumbai:'Mumbai',ganpatipule:'Ganpatipule'};
function overlay(t,cs){
 // cinematic grade: soft vignette + top scrim for the counter
 let G=g.createRadialGradient(W/2,H*.5,H*.32,W/2,H*.5,H*.68);G.addColorStop(0,'rgba(6,8,16,0)');G.addColorStop(1,'rgba(6,8,16,.42)');g.fillStyle=G;g.fillRect(0,0,W,H);
 G=g.createLinearGradient(0,0,0,620);G.addColorStop(0,'rgba(8,20,48,.34)');G.addColorStop(1,'rgba(6,8,16,0)');g.fillStyle=G;g.fillRect(0,0,W,620);
 {const e=ss(...K.ei,t);if(e>0){g.globalAlpha=e;{const G=g.createLinearGradient(0,0,0,700);G.addColorStop(0,'rgba(6,10,24,.78)');G.addColorStop(.72,'rgba(6,10,24,.55)');G.addColorStop(1,'rgba(6,10,24,0)');g.fillStyle=G;g.fillRect(0,0,W,700)}g.globalAlpha=1}}
 for(const[p,n,a,b,al]of labels){const o=ss(a,a+.35,t)*(1-ss(b-.35,b,t));if(o>0){const[x,y]=prj(...P[p]);if(y>470&&y<H-60&&x>-50&&x<W+50)label(n,x,y,o,al)}}
 for(const[p,a,b,cap,sub,sd]of stones){if(t<a-.12||t>b)continue;const[x,y]=prj(...P[p]);const k=back((t-a+.12)/.5)*(1-.3*ss(b-.3,b,t));stone(nm[p],cap,sub,x,y+26,Math.max(k,.01),ss(a-.12,a+.1,t)*(1-ss(b-.3,b,t)),sd)}
 const o=ss(...K.ci,t)*(1-ss(...K.co,t));let km=0;for(const l of L)km+=l.km*ease((t-l.t0)/(l.t1-l.t0));
 if(o>0){g.globalAlpha=o;let k=0;while(k<L.length-1&&t>=L[k+1].t0)k++;const l=L[k],d0=Date.parse(l.date),d2=k<L.length-1?Date.parse(L[k+1].date):Date.parse(LAST),d1=l.arr?Date.parse(l.arr):l.main?d0:d2,te=k<L.length-1?L[k+1].t0:l.t1+1;txt(fmt(t<l.t1?mix(d0,d1,cl((t-l.t0)/(l.t1-l.t0))):mix(d1,d2,cl((t-l.t1)/(te-l.t1)))),W/2,268,F(700,50),'#ffd21f','center','rgba(16,10,6,.6)',8);odo(km,W/2,304,1);g.globalAlpha=1}
 const a=ss(...K.ti,t)*(1-ss(...K.to,t));if(a>0){g.globalAlpha=a;txt('My Travel',W/2,330,F(800,136),'#fff','center');txt('Timeline',W/2,456,F(800,136),'#fff','center');txt('Jun 2025 – Dec 2026',W/2,532,F(600,48),'#ffd21f','center');g.globalAlpha=1}
 const e=ss(...K.ei,t);if(e>0){g.globalAlpha=e;txt('My Travel Timeline',W/2,268,F(800,72),'#fff','center');odo(Math.round(km*(1-Math.pow(1-cl((t-K.eu[0])/(K.eu[1]-K.eu[0])),3))),W/2,316,1.45);txt('Jun 2025 – Dec 2026  ·  40+ trips',W/2,530,F(700,46),'#ffd21f','center');g.globalAlpha=1}
 g.globalAlpha=.6;txt('NASA Blue Marble  ·  Sentinel-2 cloudless by EOX (CC BY 4.0)  ·  Roads © OpenStreetMap  ·  Music: “Inspired” Kevin MacLeod (CC BY 4.0)',W/2,H-26,F(500,16.5),'#fff','center');g.globalAlpha=1;
}
await document.fonts.load('700 40px Overpass');await document.fonts.load('800 40px Overpass');
window.info=()=>L.map(l=>[l.n,l.t0,l.t1,Math.round(l.km)]);
window.frame=(t,ty='image/jpeg')=>{
 const cs=setCam(t),lift=cs.dist*.0016;
 L.forEach((l,i)=>{const f=ease((t-l.t0)/(l.t1-l.t0));l.lift.value=lift;const on=t>l.t0;l.head.value=on?f*l.T+.001:0;let k=1;if(!l.main&&l.t0<K.dim[0])k=1-ss(K.dim[0],K.dim[1],t)*.65*(1-ss(K.dim[2],K.dim[2]+.6,t));l.ms.forEach(m=>{m.visible=on;m.material.uniforms.op.value=m.userData.o*k})});
 vCar.visible=false;vTr.forEach(v=>v.visible=false);shs.forEach(v=>v.visible=false);
 const l=cur(t);const near=l.main?1:.72;let sz=cs.dist*.0185*near;const vis=t>K.v[0]&&t<K.v[1];
 if(vis){const s=ease((t-l.t0)/(l.t1-l.t0))*l.T;if(l.veh=='car')place(vCar,l,s,sz,shs[0]);else{sz*=.62;vTr.forEach((v,i)=>place(v,l,s-i*sz*2.5,sz,shs[i]));vTr.forEach((v,i)=>{if(s-i*sz*2.5<0)v.visible=shs[i].visible=false})}}
 sun.position.copy(C.position).addScaledVector(cs.c,cs.dist*.9);sun.target.position.copy(cs.c).multiplyScalar(R);sun.target.updateMatrixWorld();
 rn.clear();rn.render(sky,C);rn.clearDepth();rn.render(scene,C);rn.clearDepth();rn.render(vs,C);
 g.setTransform(1,0,0,1,0,0);g.drawImage(rn.domElement,0,0);g.setTransform(SC,0,0,SC,0,0);overlay(t,cs);
 return out.toDataURL(ty,.96);
};
window.ready=1;
