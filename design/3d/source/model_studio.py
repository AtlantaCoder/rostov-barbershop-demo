"""Original parameterized PBR product meshes. Blender >=4.3. See asset notes."""
import bpy, math, sys, random, os
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin,cos,pi,exp,sqrt
SRC=Path(__file__).parent
kind=sys.argv[sys.argv.index('--')+1]
OUT=Path(os.environ.get('SCULPT_OUTPUT',str(SRC.parent/'assets'/kind)))
OUT.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+2:]
outname='chair' if kind=='barber' else 'sofa'
random.seed(43)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,rgb,metal=0,rough=.45,text=None):
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if text:
  tree=m.node_tree;uv=tree.nodes.new('ShaderNodeTexCoord')
  for nm,slot in [('color','Base Color'),('normal','Normal')]:
   tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(SRC/(text+('-color.jpg' if nm=='color' else '-normal.png'))),check_existing=True)
   tree.links.new(uv.outputs['UV'],tex.inputs['Vector'])
   if nm=='normal':
    tex.image.colorspace_settings.name='Non-Color'; n=tree.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.28 if text=='leather' else .5
    tree.links.new(tex.outputs['Color'],n.inputs['Color']);tree.links.new(n.outputs['Normal'],p.inputs['Normal'])
   else:tree.links.new(tex.outputs['Color'],p.inputs['Base Color'])
 return m
def attach(o,m):o.data.materials.append(m);return o
def mesh(name,verts,faces,material,uvs=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);attach(o,material)
 if uvs is not None:
  l=me.uv_layers.new(name='SurfaceUV')
  for p,uv in zip(me.polygons,uvs):
   for j,coord in zip(p.loop_indices,uv):l.data[j].uv=coord
 for p in me.polygons:p.use_smooth=True
 return o
def box(name,loc,dimensions,r,m,step=.075,shape=None,tilt=None):
 # Six welded parameterized surface patches projected onto a rounded Minkowski hull, UV in physical units.
 verts=[];faces=[];uvlist=[];key={};h=[a*.5 for a in dimensions];rr=min(r,*[i*.975 for i in h])
 for axis,sg in [(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]:
  a=(axis+1)%3;b=(axis+2)%3;na=max(6,math.ceil(dimensions[a]/step)); nb=max(6,math.ceil(dimensions[b]/step))
  grid=[];uv=[]
  for j in range(nb+1):
   row=[];tex=[]
   for i in range(na+1):
    p=[0.,0.,0.];p[axis]=sg*h[axis];p[a]=(i/na*2-1)*h[a];p[b]=(j/nb*2-1)*h[b]
    core=[max(-h[k]+rr,min(h[k]-rr,p[k])) for k in range(3)];n=Vector([p[k]-core[k] for k in range(3)]).normalized()
    pos=Vector(core)+n*rr
    if shape:pos+=n*shape(*pos,n,h)
    idx=tuple(round(q,6) for q in pos)
    if idx not in key:key[idx]=len(verts);verts.append(tuple(pos))
    row.append(key[idx]);tex.append((p[a]/.26,p[b]/.26))
   grid.append(row);uv.append(tex)
  for j in range(nb):
   for i in range(na):
    ids=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
    if sg<0:ids=ids[::-1]
    faces.append([grid[y][x] for y,x in ids]);uvlist.append([uv[y][x] for y,x in ids])
 o=mesh(name,verts,faces,m,uvlist);o.location=loc
 if tilt:o.rotation_euler=tilt
 return o
def cyl(name,start,end,r,m,r2=None,seg=36,bevel=None):
 v=Vector(end)-Vector(start);bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r if r2 is None else r2,depth=v.length,location=(Vector(start)+Vector(end))*.5)
 o=bpy.context.object;o.name=name;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();attach(o,m)
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 if bevel:
  mod=o.modifiers.new('Machined radii','BEVEL');mod.width=bevel;mod.segments=3
  mod=o.modifiers.new('Polished edge normals','WEIGHTED_NORMAL')
 return o
def tube(name,coords,r,m,cyclic=False,sm=True):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=4;c.bevel_depth=r;c.bevel_resolution=2;c.use_fill_caps=True
 if sm:
  s=c.splines.new('BEZIER');s.bezier_points.add(len(coords)-1)
  for i,q in enumerate(coords):
   bp=s.bezier_points[i];bp.co=q;bp.handle_left_type=bp.handle_right_type='AUTO'
 else:
  s=c.splines.new('POLY');s.points.add(len(coords)-1)
  for bp,q in zip(s.points,coords):bp.co=(*q,1.)
 s.use_cyclic_u=cyclic;o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);attach(o,m);return o
def ring_rect(name,w,d,rad,z,m,r=.003):
 coords=[]
 for sx,sy,start in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
  cx=sx*(w/2-rad);cy=sy*(d/2-rad)
  for k in range(9):
   t=math.radians(start+k*90/8);coords.append((cx+cos(t)*rad,cy+sin(t)*rad,z))
 return tube(name,coords,r,m,True,False)
def turn(name,profile,m):
 vs=[];fs=[];n=120
 for r,z in profile:
  for i in range(n):
   a=2*pi*i/n;vs.append((r*cos(a),r*sin(a),z))
 for k in range(len(profile)-1):
  for i in range(n):j=(i+1)%n;fs.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
 fs.append(tuple(reversed(range(n))));fs.append(tuple(range((len(profile)-1)*n,len(profile)*n)))
 return mesh(name,vs,fs,m)
def target(obj,pos):obj.rotation_euler=(Vector(pos)-obj.location).to_track_quat('-Z','Y').to_euler()
metal=mat('Hand-polished steel',(.57,.61,.64),.94,.18);brass=mat('Satin champagne alloy',(.47,.32,.16),.86,.28);ink=mat('Black enamel',(.014,.019,.02),.58,.27);rubber=mat('Grip rubber',(.011,.013,.012),0,.64)
def chair():
 leather=mat('NORTH / oxblood grain',(.2,.07,.035),0,.47,'leather');welts=mat('Saddle piping',(.12,.043,.023),0,.35);thread=mat('Contrast stitch',(.26,.13,.06),0,.7)
 turn('Bell base / rolled steel',[(.285,.016),(.337,.023),(.342,.038),(.337,.054),(.315,.069),(.27,.076),(.175,.09),(.12,.128),(.094,.168)],metal)
 turn('Base / floating rubber lip',[(.294,.009),(.333,.014),(.335,.027)],rubber)
 turn('Hydraulic housing',[(.089,.116),(.098,.144),(.085,.297),(.063,.31)],ink)
 turn('Lifting piston',[(.059,.282),(.06,.308),(.046,.318),(.046,.47),(.074,.486)],metal)
 for z in [.17,.183,.196,.209]:turn('Housing / machined ring',[(.086,z),(.089,z+.003),(.087,z+.007)],metal)
 box('Under-seat steel casting',(0,.016,.492),(.58,.47,.074),.033,ink)
 def pad(x,y,z,n,h):
  return max(0,n.z)*(.023*(1-(x/h[0])**4)*(1-(y/h[1])**4)-.0025*cos(x*88)**12)
 box('Seat / crowned ribbed saddle',(0,-.015,.573),(.681,.591,.154),.075,leather,.018,pad)
 o=ring_rect('Seat / double topstitched welt',.67,.578,.085,.578,welts,.0045);o.location.y=-.015
 o=ring_rect('Seat / fine stitchline',.665,.573,.085,.583,thread,.0015);o.location.y=-.015
 backcenter=(0,.269,.847);angle=-.14;buttons=[(x,z) for row,z in enumerate([-.104,0,.104]) for x in ([-.172,0,.172] if row%2==0 else [-.086,.086])]
 def tuft(x,y,z,n,h):
  weight=max(0,-n.y);e=max(0,(1-(x/h[0])**8)*(1-(z/h[2])**8));v=.017*e
  for bx,bz in buttons:v-=.029*exp(-((x-bx)**2/(.034**2)+(z-bz)**2/(.03**2)))
  v-=.004*exp(-((sin(pi*(x/.172+z/.104)))**2)/.08)*e
  v-=.004*exp(-((sin(pi*(x/.172-z/.104)))**2)/.08)*e
  return weight*v
 back=box('Back / diamond-tufted leather',backcenter,(.672,.133,.454),.064,leather,.012,tuft,(angle,0,0))
 rot=Matrix.Rotation(angle,3,'X')
 def bp(x,y,z):return Vector(backcenter)+rot@Vector((x,y,z))
 for x,z in buttons:cyl('Leather-covered tuft button',bp(x,-.060,z),bp(x,-.066,z),.0095,welts,seg=20,bevel=.002)
 # Crown and adjustable head-rest separate from back.
 for x in [-.076,.076]:cyl('Headrest extension',bp(x,.004,.19),bp(x,.004,.31),.009,metal,seg=16)
 box('Adjustable padded headrest',bp(0,-.007,.311),(.368,.13,.135),.059,leather,.021,tilt=(angle,0,0))
 for s in [-1,1]:
  x=s*.357
  tube('Sculpted arm bracket',[(x,.228,.754),(x,.25,.535),(x,.176,.481),(x,-.155,.482),(x,-.242,.527),(x,-.243,.71)],.023,metal)
  tube('Satin side brace',[(x,.22,.728),(x,.192,.564),(x,-.17,.54),(x,-.214,.706)],.012,brass)
  box('Arm rail / chromed billet',(x,-.014,.717),(.087,.566,.045),.021,metal)
  box('Arm / saddle pad',(x,-.012,.749),(.107,.57,.07),.034,leather,.02)
  for y in [-.197,.176]:cyl('Flush brass fastener',(x+s*.031,y,.715),(x+s*.047,y,.715),.010,brass,seg=16)
  tube('Footbridge linkage',[(s*.234,-.198,.476),(s*.24,-.33,.429),(s*.24,-.461,.214),(s*.25,-.514,.202)],.014,metal)
  tube('Back hinge',( (s*.284,.07,.49),(s*.284,.266,.516),(s*.284,.317,.683),(s*.284,.333,.77)),.018,metal)
  cyl('Hinge nut',(s*.281,.285,.557),(s*.307,.285,.557),.025,brass,seg=22,bevel=.002)
 box('Footplate / cast platform',(0,-.482,.218),(.579,.265,.042),.02,metal)
 box('Footplate / recessed tread',(0,-.483,.241),(.542,.227,.01),.003,ink)
 for i in range(23):
  x=(i-11)*.0223;tube('Footplate / bright raised flute',[(x,-.582,.25),(x,-.383,.25)],.0026,metal,False,False)
 tube('Hydraulic foot lever',[(.06,.04,.203),(.20,.01,.192),(.267,.085,.14),(.32,.162,.151)],.011,metal)
 cyl('Rubber pedal grip',(.268,.098,.142),(.347,.199,.158),.017,rubber)
 # Precision clipper fitted into a removable steel sleeve on starboard side.
 bx=.392;by=-.01
 tube('Tool holster / ring',[(bx+.034*cos(i*2*pi/36),by+.041*sin(i*2*pi/36),.635) for i in range(36)],.005,metal,True,False)
 box('Detail trimmer / cast body',(bx,by,.633),(.048,.052,.171),.022,ink,.02,tilt=(0,-.10,0))
 box('Detail trimmer / brushed inset',(bx+.018,by,.635),(.013,.032,.126),.006,brass)
 box('Detail trimmer / T-blade',(bx-.006,by,.724),(.054,.031,.011),.004,metal)
 for i in range(12):box('Blade / fine tooth',(bx-.03+i*.0043,by-.017,.727),(.002,.009,.006),.0008,metal,step=.05)
def sofa():
 linen=mat('PURE FORM / woven oat',(.71,.64,.5),0,.87,'linen');seam=mat('Flax seam',(.37,.32,.239),0,.86);pillow=mat('Olive herringbone',(.31,.30,.18),0,.85,'olive');wood=mat('Solid smoked oak',(.054,.035,.021),0,.37)
 def puff(x,y,z,n,h):
  # Narrow textile creases in compressed edges, a shallow organic crown.
  x0=x/h[0];y0=y/h[1];z0=z/h[2]
  top=max(0,n.z);front=max(0,-n.y);dx=(1-abs(x0));dy=(1-abs(y0))
  return (.023*top*max(0,(1-x0**4)*(1-y0**4))
    +.008*(1-z0**4)*front*(1-x0**4)
    -.0045*max(0,sin(x*66+sin(y*14)*1.3+z*13))**7*exp(-max(0,dy)*4.5)*(top+.45*front)
    -.0035*max(0,cos(y*53+sin(x*15)+z*8))**5*exp(-max(0,dx)*4.5)*top)
 for x in [-.99,.99]:
  for y in [-.28,.26]:cyl('Inset oak foot',(x,y,.031),(x*.983,y*.986,.19),.044,wood,.053,seg=28,bevel=.006)
 box('Low shadow plinth',(0,.015,.187),(2.28,.812,.126),.061,wood,.07)
 box('Continuous upholstered deck',(0,-.008,.239),(2.436,.943,.184),.084,linen,.048,puff)
 for sx in [-1,1]:
  x=sx*.478
  box('Seat cushion '+('left' if sx<0 else 'right'),(x,-.054,.411),(.956,.847,.223),.093,linen,.026,puff)
  o=ring_rect('Seat / French welt',.942,.833,.115,.428,seam,.0027);o.location.x=x;o.location.y=-.054
  o=box('Back bolster '+('left' if sx<0 else 'right'),(x,.293,.658),(.958,.270,.497),.119,linen,.031,puff,(-.12,0,sx*.009))
  o=box('Sweep arm / sculpted bolster',(sx*1.092,-.008,.488),(.276,.949,.534),.13,linen,.03,puff,(0,sx*.028,0))
  tube('Arm / saddle seam',[(sx*1.101,-.447,.53),(sx*1.108,-.368,.716),(sx*1.106,-.179,.75),(sx*1.107,.194,.749),(sx*1.095,.386,.719),(sx*1.093,.439,.602)],.0025,seam)
 # Slouched accent scatter with soft corner pinches and envelope seam.
 def pinch(x,y,z,n,h):
  xx=x/h[0];zz=z/h[2];return abs(n.y)*(.053*(1-xx**2)*(1-zz**2)-.009*sin(x*41+z*22)**6*(abs(xx)**5+abs(zz)**5))
 box('Loose cushion / herb',( -.687,.067,.666),(.413,.121,.386),.053,pillow,.018,pinch,(-.25,-.17,.068))
 # An unbroken linen runner rests on the seat, with its hem folded over the front edge.
 profile=[(.01,.552),(-.18,.552),(-.32,.554),(-.39,.548),(-.445,.537),(-.478,.515),(-.50,.484),(-.513,.438),(-.521,.365),(-.529,.285),(-.535,.245)]
 vs=[];fs=[];uv=[];kn=49;wn=28
 for j in range(kn):
  t=j/(kn-1)*(len(profile)-1);k=min(len(profile)-2,int(t));f=t-k
  yy,zz=[profile[k][i]*(1-f)+profile[k+1][i]*f for i in [0,1]]
  down=min(1.,max(0.,(j/(kn-1)-.37)*3.))
  for i in range(wn):
   w=i/(wn-1);v=sin(w*10*pi+j*.03);vs.append((.227+w*.48+.014*sin(j*.056+w*3),yy-down*.005*v,zz+.006*v*(1-down)+.008*sin(w*7+j*.06)))
 for j in range(kn-1):
  for i in range(wn-1):
   ii=j*wn+i;fs.append((ii,ii+wn,ii+wn+1,ii+1));uv.append(((j/14,i/18),((j+1)/14,i/18),((j+1)/14,(i+1)/18),(j/14,(i+1)/18)))
 throw=mesh('Olive throw / hand-draped woven ripples',vs,fs,pillow,uv)
 solid=throw.modifiers.new('Woven selvage thickness','SOLIDIFY');solid.thickness=.003
 for i in range(wn):
  p=Vector(vs[(kn-1)*wn+i])
  tube('Throw / twisted fringe',[p,p+Vector((.0005,.002,-.012)),p+Vector((.003*sin(i),-.003*sin(i*4),-.027-.004*sin(i*14)))],.0014,pillow)
def studio():
 world=bpy.data.worlds.new('Studio ambient');bpy.context.scene.world=world;world.use_nodes=True
 bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.24,.27,.29,1) if kind=='barber' else (.83,.82,.75,1);bg.inputs[1].default_value=.28 if kind=='barber' else .32
 floor=mat('Exhibition floor',(.032,.032,.030) if kind=='barber' else (.57,.536,.465),0,.68)
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,.0));attach(bpy.context.object,floor)
 sc=1 if kind=='barber' else 1.65
 def area(name,pt,power,color,size,aim=(0,0,.5),shape='DISK',yy=None):
  data=bpy.data.lights.new(name,'AREA');data.energy=power*sc*sc;data.color=color;data.shape=shape;data.size=size*sc
  if yy and shape=='RECTANGLE':data.size_y=yy*sc
  o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o);o.location=Vector(pt)*sc;target(o,aim)
 if kind=='barber':
  area('Left silk',(-1.6,-1.7,2.2),210,(1,.83,.68),1.22)
  area('Strip reflection',(1.7,-.1,1.9),240,(.86,.91,1),.43,shape='RECTANGLE',yy=1.6)
  area('Rear warm rim',(-.4,.85,1.85),285,(1,.80,.62),.82)
  area('Lens fill',(.3,-2.,1.24),30,(.85,.89,1),1.4)
 else:
  area('Window sidelight',(-1.38,-1.6,2.16),155,(1,.935,.82),1.95)
  area('Pearl fill',(1.38,-.86,1.46),57,(.87,.92,1),1.7)
  area('Cove toplight',(.16,1.53,2.45),113,(1,.91,.77),1.5)
 c=bpy.data.cameras.new('Studio lens');o=bpy.data.objects.new(c.name,c);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4;scene.view_settings.exposure=-.68 if kind=='barber' else -.16
 scene.render.threads_mode='FIXED';scene.render.threads=3;scene.render.resolution_x=1200;scene.render.resolution_y=800;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='WEBP';scene.render.image_settings.quality=91;scene.render.film_transparent=False
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast' if kind=='barber' else 'AgX - Medium High Contrast'
 return o
def render(cam,loc,look,ortho,path):
 cam.location=loc;target(cam,look);cam.data.type='ORTHO';cam.data.ortho_scale=ortho;bpy.context.scene.render.filepath=str(OUT/path);bpy.ops.render.render(write_still=True)
def stains():
 # Match camera and original geometry; material layer only on upholstery, with local noise-edged discoloration.
 m=bpy.data.materials.get('PURE FORM / woven oat');t=m.node_tree;p=t.nodes.get('Principled BSDF');source=p.inputs['Base Color'].links[0].from_socket
 v=t.nodes.new('ShaderNodeTexCoord');noise=t.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=4.3;noise.inputs['Detail'].default_value=4.3;t.links.new(v.outputs['Generated'],noise.inputs['Vector'])
 ramp=t.nodes.new('ShaderNodeValToRGB');e=ramp.color_ramp.elements;e[0].position=.39;e[0].color=(.42,.34,.22,1);e[1].position=.59;e[1].color=(1,1,1,1);t.links.new(noise.outputs['Fac'],ramp.inputs[0])
 mix=t.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.92;t.links.new(source,mix.inputs[1]);t.links.new(ramp.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],p.inputs['Base Color'])
if kind=='barber':chair()
else:sofa()
# Convert all authoring curves, bevels and normals to portable glTF mesh primitives.
bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=bpy.context.selected_objects[0];bpy.ops.object.convert(target='MESH')
bpy.ops.export_scene.gltf(filepath=str(OUT/(outname+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_cameras=False,export_lights=False)
print('MODEL READY',kind,flush=True)
camera=studio()
if kind=='barber':
 render(camera,(1.98,-3.35,1.67),(0,-.075,.60),2.42,'chair.webp')
 render(camera,(1.37,-2.16,1.45),(0,.065,.767),1.22,'chair-detail.webp')
else:
 import shutil
 if 'finish' not in args:
  render(camera,(2.25,-3.62,1.77),(0,0,.44),3.22,'sofa.webp')
  shutil.copyfile(OUT/'sofa.webp',OUT/'sofa-after.webp')
 # Render the before side with identical camera, geometry, environment and framing.
 # Material discoloration alone changes. The fixed random seed is shared.
 scene=bpy.context.scene
 scene.cycles.samples=4
 clean_skin=bpy.data.materials.get('PURE FORM / woven oat')
 clean_source=clean_skin.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].links[0].from_socket
 stains();render(camera,(2.25,-3.62,1.77),(0,0,.44),3.22,'sofa-before.webp')
 clean_skin.node_tree.links.new(clean_source,clean_skin.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
 scene.render.resolution_x=960;scene.render.resolution_y=640
 render(camera,(1.64,-2.1,1.84),(.64,-.24,.50),1.46,'fabric-detail.webp')
print('ASSETS READY',kind,flush=True)
