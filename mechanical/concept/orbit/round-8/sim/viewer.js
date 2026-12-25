import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import parts from './mesh.json';
import data from './data.json';
const $=s=>document.querySelector(s), canvas=$('canvas'),stage=$('.stage'),pi=Math.PI,rad=pi/180;
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(2,devicePixelRatio));renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.1,4500);cam.up.set(0,0,1);
const orbit=new OrbitControls(cam,canvas);orbit.enablePan=false;orbit.minZoom=.5;orbit.maxZoom=5;orbit.maxPolarAngle=pi*.54;
const V=(x,y,z)=>new T.Vector3(x,y,z);
function attach(o,p,x=0,y=0,z=0){p.add(o);o.position.set(x,y,z);return o}
const group=(p,...pos)=>attach(new T.Group(),p,...pos);
function mesh(g,m,p,...pos){const o=attach(new T.Mesh(g,m),p,...pos);o.castShadow=o.receiveShadow=true;return o}
const paint=(color,roughness=.57,metalness=.09)=>new T.MeshStandardMaterial({color,roughness,metalness});
const white=paint(0xf3f5ee),dark=paint(0x35443f),green=paint(0x679e57),lime=paint(0xaff07b),metal=paint(0x99aaa9,.4,.46),birch=paint(0xd6bd99),teal=paint(0x2e7266),gold=paint(0xe1ac4e);
function box(p,m,x,y,z,w,d,h,r=1){return mesh(r?new RoundedBoxGeometry(w,d,h,2,r):new T.BoxGeometry(w,d,h),m,p,x,y,z)}
function rod(p,m,x,y,z,r,h){const o=mesh(new T.CylinderGeometry(r,r,h,32),m,p,x,y,z);o.rotation.x=pi/2;return o}
scene.add(new T.HemisphereLight(0xfffdfa,0xc6d6db,1.85));
const sun=attach(new T.DirectionalLight(0xfff7e8,2.05),scene,-280,-360,670);
sun.castShadow=true;Object.assign(sun.shadow.camera,{left:-410,right:410,top:420,bottom:-420,near:5,far:1450});sun.shadow.camera.updateProjectionMatrix();
sun.shadow.mapSize.set(2048,2048);sun.shadow.normalBias=.22;sun.shadow.bias=-.00012;
attach(new T.DirectionalLight(0xe0f6ff,1.2),scene,400,150,300);
const floor=mesh(new T.PlaneGeometry(3000,3000),new T.ShadowMaterial({opacity:.17}),scene,0,0,-.15);floor.castShadow=false;
const grid=new T.GridHelper(1200,48,0x91a99c,0xa8bcb1);grid.rotation.x=pi/2;grid.material.transparent=true;grid.material.opacity=.34;scene.add(grid);
const robot=group(scene),arms={},wheels=[],dummy=new T.Object3D();let tread;
for(const side of [-1,1]){
 const axis=group(robot,38*side,-42,78.4);arms[side]=axis;
 for(const y of [-52,52,0]){
  const pivot=group(robot,side*59.8,y,y===0?43:17);
  box(pivot,lime,0,5,0,.52,2.7,1.1,.22);wheels.push({side,pivot});
 }
}
const unpack=(str,typ)=>new typ(Uint8Array.from(atob(str),s=>s.charCodeAt(0)).buffer);
for(const d of parts){
 const g=new T.BufferGeometry(),p=Float32Array.from(unpack(d.p,Int16Array),v=>v/100);
 g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(unpack(d.n,Int8Array),3,true));g.setIndex(new T.BufferAttribute(unpack(d.i,Uint32Array),1));
 const color=new T.Color(...d.color),m=new T.MeshStandardMaterial({color,roughness:d.rough,metalness:d.metal,emissive:color,emissiveIntensity:Math.min(.35,d.glow),side:T.DoubleSide});
 if(d.part==='shoe'){tread=attach(new T.InstancedMesh(g,m,104),robot);tread.castShadow=true;tread.frustumCulled=false}
 else if(d.part==='body')mesh(g,m,robot);
 else{const a=arms[Number(d.part.slice(3))];mesh(g,m,a,-a.position.x,-a.position.y,-a.position.z)}
}
// Exact circular arcs and common tangents of the three wheel centres.
const pieces=[];let length=0;const R=15.35, alpha=Math.atan2(52,26);
const corners=[[-52,17,-pi-alpha,-pi/2],[52,17,-pi/2,alpha],[0,43,alpha,pi-alpha]];
function add(len,fn){pieces.push({start:length,end:length+len,fn});length+=len}
corners.forEach(([y,z,a,b],i)=>{
 const [ny,nz]=corners[(i+1)%3];
 add(R*(b-a),u=>[y+15.8*Math.cos(a+u/R),z+15.8*Math.sin(a+u/R),a+u/R+pi/2]);
 const ang=b+pi/2;add(Math.hypot(ny-y,nz-z),u=>[y+15.8*Math.cos(b)+u*Math.cos(ang),z+15.8*Math.sin(b)+u*Math.sin(ang),ang]);
});
function moveTreads(l,r){
 for(let i=0;i<104;i++){
  const side=i<52?-1:1,s=((length*(i%52)/52+(side>0?l:r))%length+length)%length;
  const seg=pieces.find(q=>q.end>s)||pieces[0], [y,z,a]=seg.fn(s-seg.start);
  dummy.position.set(47*side,y,z);dummy.rotation.set(a,0,0);dummy.updateMatrix();tread.setMatrixAt(i,dummy.matrix);
 }
 tread.instanceMatrix.needsUpdate=true;
 for(const {side,pivot} of wheels)pivot.rotation.x=(side>0?l:r)/15.35;
}
const drive=group(scene),dock=group(scene),deck=group(dock),gates=[];
const path=data.scenes.drive.rows.filter((_,i)=>i%4===0).map(v=>V(v[0],v[1],.3));
const line=new T.Line(new T.BufferGeometry().setFromPoints(path),new T.LineDashedMaterial({color:0x42836b,dashSize:6,gapSize:4}));line.computeLineDistances();drive.add(line);
for(const p of [path[0],path.at(-1)])rod(drive,teal,p.x,p.y,.22,4,.35);
box(dock,dark,0,0,3,143,148,6,2);
box(deck,white,0,0,-2,142,150,4,1);
for(const s of [-1,1]){
 box(deck,white,68*s,0,14,7,148,30,2);
 box(deck,teal,68*s,0,28.7,5,142,1.2,.5);
 const gate=group(deck,0,75*s,0);gates.push(gate);
 const shape=new T.Shape();shape.moveTo(0,0);shape.lineTo(80*s,0);shape.lineTo((s>0?48:80)*s,-4);shape.lineTo(0,-4);shape.closePath();
 const g=new T.ExtrudeGeometry(shape,{depth:126,bevelEnabled:false});g.translate(0,0,-63);g.applyMatrix4(new T.Matrix4().makeBasis(V(0,1,0),V(0,0,1),V(1,0,0)));
 mesh(g,green,gate);
 for(const y of [20,32,44])box(gate,lime,0,s*y,.08,45,1.4,.14,0);
 for(const x of [-66,66]){const h=rod(deck,dark,x,75*s,0,3,6);h.rotation.z=pi/2;h.rotation.x=0}
}
box(dock,white,101,0,7,54,155,14,3);box(dock,dark,96,0,164,24,30,308,3);
box(dock,metal,80,0,164,8,14,305,1);box(deck,dark,79,0,12,21,46,27,2);
for(const s of [-1,1]){
 rod(dock,green,100,s*48,162,10,299);
 for(let j=0;j<6;j++)rod(dock,lime,100,s*48,40+j*51,11,3);
}
box(dock,dark,99,0,315,42,126,10,3);
for(let j=0;j<=10;j++)box(dock,j%5?metal:lime,75,0,11+18.9*j,.7,j%5?6:12,1,0);
// Proposed 4.5 mm receiving pocket, 2 mm beyond the open bridge tip.
box(dock,birch,0,-236,187.75,184,312,15.5,1);
box(dock,birch,0,-274.5,197.75,184,235,4.5,.4);
for(const s of [-1,1])box(dock,birch,s*80,-118.5,197.75,24,77,4.5,.5);
const descriptions={
 drive:['01   /   DIFFERENTIAL DRIVE','双履带差速行走','直行 180 mm，原地转向 90°，再沿半径 90 mm 的弧线行驶，最后倒车。','轨距 94 mm','两侧各 52 个履带齿沿三轮外公切线循环。虚线为车体中心的计划轨迹。','原地转向会发生侧滑。需实测有效轨距、履带张紧和不同桌面上的停车距离。'],
 arms:['02   /   SHOULDER SWEEP','双臂独立摆动','先举单掌，再双掌捧脸、放下，最后演示抱笋与收臂。每侧只有一个肩轴。','臂长 19 mm · 行程 96°','按 14 × 18 mm 掌部包络估算内侧净距。抱笋姿态依靠胸前磁吸定位。','未计舵盘、线束、安装偏差和负载。肩轴角度是相对待机位置的行程。'],
 lift:['03   /   LIFT CYCLE','进站与升降往返','驶上坡道，收起翻板后升至置物架，再沿原路径返回。采用居中停车候选方案。','行程 189 mm · 单程 19.5 s','台面 11 → 200 mm。丝杆导程 2 mm，峰值 300 rpm。两端翻板闭合后才升降。','预留 4.5 mm 接板槽，底部坡道末端削薄。尚需确认层板能否改造、顶针压缩量及断电防坠。']
};
let mode='drive',t=0,playing=false,sceneData,span,last=0,dirty=true;
const fields={drive:[['左履带',13,'mm/s'],['右履带',14,'mm/s'],['航向角',3,'°'],['中心 X',0,'mm'],['中心 Y',1,'mm']],arms:[['左肩行程',7,'°'],['右肩行程',8,'°'],['双掌净距',12,'mm'],['全程最小值',-1,'mm']],lift:[['平台高度',9,'mm'],['升降速度',15,'mm/s'],['下层翻板',10,'°'],['上层翻板',11,'°'],['车体俯仰',4,'°']]};
function resize(){const w=stage.clientWidth,h=stage.clientHeight,a=w/h;renderer.setSize(w,h,false);const hh=Math.max(span,({drive:400,arms:195,lift:760}[mode])/a)/2;Object.assign(cam,{left:-hh*a,right:hh*a,top:hh,bottom:-hh});cam.updateProjectionMatrix();dirty=true}
function view(which){
 const lift=mode==='lift',arm=mode==='arms';span=lift?530:arm?235:405;
 orbit.target.copy(lift?V(0,-24,165):arm?V(0,0,80):V(40,-8,65));
 const dir=which==='front'?[0,-1,.001]:which==='side'?[-1,0,.001]:which==='top'?[0,-.001,1]:lift?[-1,-.52,.39]:arm?[-.28,-1,.16]:[-.78,-1,.73];
 cam.position.copy(orbit.target).add(V(...dir).normalize().multiplyScalar(1150));cam.zoom=1;orbit.update();resize()
}
function play(v){playing=v;$('#play').textContent=v?'暂停':t>=sceneData.duration?'重播':'播放';$('#state').textContent=v?'正在播放':t>=sceneData.duration?'回放结束':'已暂停';dirty=true}
function seek(x){t=Math.max(0,Math.min(sceneData.duration,x));dirty=true}
function select(id){
 mode=id;sceneData=data.scenes[id];seek(0);play(false);dock.visible=id==='lift';drive.visible=id==='drive';grid.visible=id!=='arms';
 $('input').max=sceneData.duration;$('select').value=id==='lift'?'4':'1';
 document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('active',b.dataset.id===id));
 ['index','title','desc','key','fact','risk'].forEach((key,i)=>$('#'+key).textContent=descriptions[id][i]);
 $('#metrics').innerHTML=fields[id].map(([label,k,unit])=>'<div class="metric"><span>'+label+'</span><div><strong></strong> <small>'+unit+'</small></div></div>').join('');
 $('.steps').replaceChildren(...sceneData.phases.map(([start,label])=>{const b=document.createElement('button');b.textContent=label;b.onclick=()=>{seek(start);play(false)};return b}));
 view('reset')
}
function update(){
 const n=t*data.hz,i=Math.floor(n),a=sceneData.rows[i],b=sceneData.rows[i+1]||a,v=a.map((x,j)=>x+(b[j]-x)*(n-i));
 const [x,y,z,yaw,pitch,l,r,al,ar,h,lo,hi]=v;
 robot.position.set(x,y,z+.04);robot.rotation.set(pitch*rad,0,yaw*rad,'ZXY');arms[-1].rotation.y=-ar*rad;arms[1].rotation.y=al*rad;moveTreads(l,r);
 deck.position.z=h;gates[0].rotation.x=-hi*rad;gates[1].rotation.x=lo*rad;
 $('input').value=t;$('#clock').textContent=t.toFixed(1)+' / '+sceneData.duration+' s';
 const phase=sceneData.phases.findLastIndex(p=>t>=p[0]);$('#phase').textContent=sceneData.phases[phase][1];
 document.querySelectorAll('.steps button').forEach((b,j)=>b.classList.toggle('active',j===phase));
 document.querySelectorAll('.metric strong').forEach((el,j)=>{const k=fields[mode][j][1];el.textContent=(k<0?data.stats.min_palm_gap_mm:v[k]).toFixed(k===12||k<0?2:1)});
 renderer.render(scene,cam);dirty=false
}
$('input').oninput=e=>{seek(+e.target.value);play(false)};$('#play').onclick=()=>{if(t>=sceneData.duration)seek(0);play(!playing)};
window.addEventListener('keydown',e=>{if(e.code==='Space'&&!['BUTTON','SELECT'].includes(e.target.tagName)){e.preventDefault();$('#play').click()}});
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>select(b.dataset.id));
document.querySelectorAll('.tools button').forEach(b=>b.onclick=()=>view(b.id));orbit.addEventListener('change',()=>dirty=true);
new ResizeObserver(resize).observe(stage);select('drive');
function frame(now){const dt=Math.min(.2,(now-last)/1000);last=now;if(playing){seek(t+dt*Number($('select').value));if(t>=sceneData.duration)play(false)}if(dirty)update();requestAnimationFrame(frame)}
requestAnimationFrame(frame);
