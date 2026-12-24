import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
export async function mountChair(host:HTMLElement){
 const cv=host.querySelector('canvas')!,pic=host.querySelector<HTMLImageElement>('.chair-image img')!,label=host.querySelector<HTMLElement>('#chair-status')!;
 let renderer:T.WebGLRenderer;
 try{renderer=new T.WebGLRenderer({canvas:cv,alpha:true,antialias:true,powerPreference:'low-power'})}catch{cv.hidden=true;throw Error('WebGL недоступен')}
 const reduce=matchMedia('(prefers-reduced-motion:reduce)'),mobile=matchMedia('(max-width:700px)');
 renderer.setPixelRatio(Math.min(devicePixelRatio,mobile.matches?1.25:1.75));renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.18;
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(33,1,.01,100),pmrem=new T.PMREMGenerator(renderer),room=new RoomEnvironment(),env=pmrem.fromScene(room,.05);scene.environment=env.texture;
 scene.add(new T.HemisphereLight(0xffeed2,0x353931,1.8));const key=new T.DirectionalLight(0xffebcc,2.4);key.position.set(3,5,4);scene.add(key);const rim=new T.DirectionalLight(0xd0e2e8,1.2);rim.position.set(-5,3,-2);scene.add(rim);
 let obj:T.Object3D;try{obj=(await new GLTFLoader().loadAsync(import.meta.env.BASE_URL+'assets/chair.glb')).scene}catch(err){env.dispose();room.dispose();pmrem.dispose();renderer.dispose();throw err}
 const box=new T.Box3().setFromObject(obj),center=box.getCenter(new T.Vector3()),size=box.getSize(new T.Vector3());obj.position.sub(center);scene.add(obj);
 const radius=Math.max(size.y,size.x*.8,size.z*.85)*.57;let turn=.63,goal=turn,scroll=0,targetScroll=0,frame=0,active=false,down=false,px=0,dead=false;
 const status=()=>{label.textContent='Вращение: жест или стрелки'};cv.hidden=false;pic.hidden=true;status();cv.focus({preventScroll:true});
 function draw(){frame=0;if(!active||document.hidden||dead)return;turn+=(goal-turn)*(reduce.matches?1:.21);scroll+=(targetScroll-scroll)*(reduce.matches?1:.14);const aspect=camera.aspect;const dist=radius/(Math.tan(T.MathUtils.degToRad(camera.fov/2))*Math.min(aspect,1))*1.09;const a=turn+(reduce.matches?0:scroll*.055);camera.position.set(Math.sin(a)*dist,dist*(.22+scroll*.015),Math.cos(a)*dist);camera.lookAt(0,0,0);renderer.render(scene,camera);if(Math.abs(goal-turn)+Math.abs(targetScroll-scroll)>.001)queue()}
 function queue(){if(!frame&&active&&!document.hidden&&!dead)frame=requestAnimationFrame(draw)}
 function onScroll(){const r=host.getBoundingClientRect();targetScroll=reduce.matches?0:Math.min(1,Math.max(-1,(r.top+r.height/2-innerHeight/2)/innerHeight));queue()}
 const resize=()=>{const r=cv.parentElement!.getBoundingClientRect();if(!r.width||!r.height)return;renderer.setSize(r.width,r.height,false);camera.aspect=r.width/r.height;camera.updateProjectionMatrix();queue()};
 const io=new IntersectionObserver(x=>{active=!!x[0]?.isIntersecting;if(active){resize();onScroll()}else if(frame){cancelAnimationFrame(frame);frame=0}});io.observe(host);
 const ro=new ResizeObserver(resize);ro.observe(cv.parentElement!);
 const press=(e:PointerEvent)=>{if(!e.isPrimary)return;down=true;px=e.clientX;cv.setPointerCapture(e.pointerId)};
 const move=(e:PointerEvent)=>{if(!down)return;goal-=(e.clientX-px)*.013;px=e.clientX;queue()};
 const release=()=>{down=false};
 const keydown=(e:KeyboardEvent)=>{if(['ArrowLeft','ArrowRight','Home'].includes(e.key)){e.preventDefault();if(e.key==='Home')goal=.63;else goal+=e.key==='ArrowLeft'?-.22:.22;queue()}};
 const onVis=()=>{if(!document.hidden)queue();else if(frame){cancelAnimationFrame(frame);frame=0}};
 cv.addEventListener('pointerdown',press);cv.addEventListener('pointermove',move);cv.addEventListener('pointerup',release);cv.addEventListener('pointercancel',release);cv.addEventListener('keydown',keydown);window.addEventListener('scroll',onScroll,{passive:true});document.addEventListener('visibilitychange',onVis);
 return ()=>{dead=true;cancelAnimationFrame(frame);io.disconnect();ro.disconnect();cv.removeEventListener('pointerdown',press);cv.removeEventListener('pointermove',move);cv.removeEventListener('pointerup',release);cv.removeEventListener('pointercancel',release);cv.removeEventListener('keydown',keydown);window.removeEventListener('scroll',onScroll);document.removeEventListener('visibilitychange',onVis);obj.traverse(x=>{if(x instanceof T.Mesh){x.geometry.dispose();const ms=Array.isArray(x.material)?x.material:[x.material];for(const m of ms){for(const v of Object.values(m))if(v instanceof T.Texture)v.dispose();m.dispose()}}});env.dispose();room.dispose();pmrem.dispose();renderer.dispose();cv.hidden=true;pic.hidden=false;label.textContent='Студийный ракурс'}
}
