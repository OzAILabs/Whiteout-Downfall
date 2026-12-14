#version 430
uniform float t;
uniform vec2 size;
float sat(float x){return clamp(x,0.,1.);}
float ease(float a,float b,float x){float k=sat((x-a)/(b-a));return k*k*(3.-2.*k);}
float hash(vec2 p){vec3 f=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));f+=dot(f,f.yzx+33.33);return fract((f.x+f.y)*f.z);}
mat2 angle(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
#ifdef QUAD
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}
#endif
#ifdef BRICK
in vec3 p,n;
in float occ;
in vec4 r0,r1,r2,gold;
out vec3 point,normal;
out vec4 surface;
uniform vec2 jitter;
uniform float aspect;
void main(){
    mat4x3 m=transpose(mat3x4(r0,r1,r2));
    point=m*vec4(p,1.);normal=normalize(m*vec4(n,0.));
    surface=vec4(gold.xyz,occ);
    float rot=.126*exp(-t*.89)-.013;
    vec3 q=point;
    q.yz=angle(.262*exp(-.59*t)+.082)*q.yz;
    q.xy=angle(rot)*q.xy;
    float d=81.+3.72*t+45.*pow(max(0.,t-3.58),2.82)-q.z;
    gl_Position=vec4(vec2(q.x,q.y*aspect*1.133)*1.602+d*jitter,d*1.0001-.421,d);
}
#endif
#ifdef PLASTIC
in vec3 point,normal;
in vec4 surface;
out vec4 o;
void main(){
    vec3 N=normalize(normal);
    vec3 V=normalize(vec3(0,0,91)-point);
    vec3 R=reflect(-V,N);
    vec3 L=normalize(vec3(-.53,.83,.69));
    float shade=max(0.,dot(N,L));
    float sweep=exp(-pow(abs((point.x-.45*point.y-32.*(t-3.22))*.132),2.));
    vec3 key=mix(vec3(1.,.605,.012),vec3(1.,.742,.043),surface.y);
    vec3 col=key*(.252+.89*shade+.25*max(0.,N.z)+.28*sweep);
    col*=pow(surface.w,1.7)*surface.x*vec3(1.,.84+.013*point.y,.95);
    col+=vec3(1.,.678,.091)*.94*pow(sat(dot(R,normalize(vec3(-.58,.6,.62)))),9.);
    col+=vec3(1.,.93,.65)*pow(sat(dot(R,L)),33.)*3.1;
    col+=vec3(1.,.84,.31)*sweep*(.21+.52*pow(sat(R.z),80.));
    col+=vec3(.94,.5,.057)*pow(1.-sat(dot(N,V)),3.)*.71;
    col*=mix(vec3(1.,.47,.23),vec3(1),sat(N.z*.96+.12));
    o=vec4(col,1.)*ease(.06,.86,surface.z);
}
#endif
#ifdef ACCUM
in vec2 uv;out vec4 o;uniform sampler2D tex;uniform float samples;
void main(){o=textureLod(tex,uv,0.)/samples;}
#endif
#ifdef SPACE
in vec2 uv;
out vec4 o;
uniform sampler2D letters,logo;
uniform sampler3D cloud;
const vec3 ice=vec3(.128,.485,1.);
const vec3 sun=vec3(1.,.744,.431);
float val(vec3 q){return textureLod(cloud,q/128.,0.).r;}
mat3 spin=mat3(.0,.8,.6,-.8,.36,-.48,-.6,-.48,.64);
float fb(vec3 p){
    float a=0.,w=.52;
    for(int i=0;i<7;i++){a+=val(p)*w;w*=.485;p=spin*p*2.06+vec3(7.,1.,8.);}
    return a;
}
float ridges(vec3 p){
    float a=0.,w=.55;
    for(int i=0;i<7;i++){a+=abs(val(p)-.5)*2.*w;w*=.51;p=spin*p*2.11+vec3(3.,5.,7.);}
    return a;
}
vec3 stars(vec2 uv,float density,float luminance){
    vec2 q=uv*density;
    vec2 cell=floor(q);
    float a=hash(cell);
    vec2 v=fract(q)-.12-.76*vec2(hash(cell+31.1),hash(cell+103.7));
    float mag=pow(a,6.);
    float pix=max(.87/size.x,.000393);
    vec2 s=v/(density*pix);
    float d=dot(s,s);
    vec3 hue=mix(vec3(.47,.72,1.),vec3(1.,.95,.78),hash(cell-9.36));
    float flare=0.;
    if(a>.984){
        flare=(exp(-length(s)*.51)*.17+exp(-abs(s.y)*2.83-abs(s.x)*.26)*.097)*ease(.0,.118,min(.5-abs(fract(q.x)-.5),.5-abs(fract(q.y)-.5)));
    }
    return hue*luminance*mag*(exp(-d/(.33+.78*mag))+flare);
}
vec3 voidsky(vec3 dir){
    vec2 p=dir.xy/dir.z;
    vec3 c=stars(p,54.,.126)+stars(p+3.61,29.,.49)+stars(p+12.41,13.,1.37);
    vec3 k=dir*4.+vec3(61.3,8.4,31.4);
    float g=fb(k+fb(k*3.)*.71);
    float w=dir.y+.28*dir.x+.16+.38*(g-.5);
    float haze=exp(-25.*w*w)*pow(sat(g+.03),3.);
    c+=vec3(.009,.025,.065)*haze*(.21+1.4*fb(k*8.));
    return c+vec3(.00021,.00039,.00096);
}
vec3 sphere(vec3 bg,vec3 ray,vec3 center,float radius,bool large){
    float b=dot(ray,center);
    float m=length(cross(ray,center))/radius;
    vec3 L=normalize(vec3(-.84,.66,.196));
    if(!large)L=normalize(vec3(-.81,.56,-.49));
    float edge=1.-m;
    vec3 limb=normalize(ray*b-center);
    float atmosphere=sat(dot(L,limb));
    vec3 glow=ice*exp(-abs(edge)*43.)*(.04+.57*atmosphere);
    if(b<0.||m>1.)return bg+(large?glow:glow*.065);
    vec3 n=normalize((ray*b-center)/radius-ray*sqrt(max(0.,1.-m*m)));
    vec3 q=n;
    q.xz=angle(.26+.003*(t-37.))*q.xz;
    float light=dot(n,L);
    float dusk=ease(-.12,.14,light);
    float detail=fb(q*14.);
    float altitude=ridges(q*18.+detail*2.);
    if(!large){
        vec3 rock=vec3(.227,.242,.28)*(.48+1.18*fb(q*6.)-.72*altitude);
        return rock*(.043+max(0.,light)*1.38)+ice*.021*pow(m,6.);
    }
    vec3 swirl=q+vec3(detail,fb(q*11.+8.),fb(q*8.-4.))*.084;
    float vapour=fb(swirl*23.+vec3(.31,t*.012,0.));
    float cloudcover=ease(.495,.68,vapour+.046*fb(swirl*101.));
    float ridge=ridges(q*107.+altitude*2.1);
    float cracks=ease(.262,.677,altitude+.34*ridge-.15*detail);
    float coast=fb(q*3.56+detail*.41);
    float land=ease(.41,.54,coast+.26*(altitude-.5));
    float dense=sat(.42+.35*(detail-.5)-.66*cracks+.34*altitude+.62*(.51-ridge));
    vec3 snow=mix(vec3(.044,.133,.26),vec3(.83,.92,1.),sat((dense-.309)*2.19));
    snow=mix(vec3(.009,.043,.097)+.097*ridge,snow,land);
    snow*=1.-.26*ease(.515,.71,fb(swirl*24.+1.26));
    float depth=sat(dot(n,-ray));
    vec3 albedo=mix(snow,vec3(.94,.961,1.)*(.53+vapour*.91),cloudcover);
    vec3 c=albedo*(vec3(.006,.014,.029)+dusk*vec3(.15,.269,.469)+max(light,0.)*vec3(1.19,1.13,1.17));
    c+=dusk*vec3(.078,.223,.49)*(1.-depth);
    c=mix(c,vec3(.27,.54,.94),(.1+.45*dusk)*pow(1.-depth,2.4));
    c+=glow+vec3(.62,.84,1.)*pow(1.-depth,7.)*(.09+2.4*atmosphere);
    return c;
}
const float lens=.246;
vec3 worldRay(vec2 ndc,float rush){
    float turn=ease(32.55,39.17,t);
    float pitch=.682*turn+.105*rush;
    vec3 ray=normalize(vec3(ndc*vec2(size.x/size.y,1.)*lens,1.));
    ray.xy=angle(-.084*rush)*ray.xy;
    ray.yz=angle(pitch)*ray.yz;
    return ray;
}
vec3 orbital(vec3 ray,float rush){
    vec3 sky=voidsky(ray);
    if(t<32.7)return sky;
    vec3 axis=normalize(vec3(.073,-.865,1.));
    vec3 moon=normalize(vec3(-.402,-.67,1.));
    sky=sphere(sky,ray,moon, .048+rush*.019,false);
    float flight=sat((t-38.10)/5.37);
    float dist=5.98-4.97*(1.-cos(flight*1.5707963));
    vec3 center=axis*dist+vec3(-.22*rush,.011*rush,0.);
    vec3 c=sphere(sky,ray,center,1.,true);
    vec3 glare=normalize(axis+vec3(-.144,.074,.068));
    float d=distance(ray,glare);
    float visible=ease(36.1,37.8,t)*(1.-ease(38.72,39.42,t));
    c+=visible*sun*(.00078/(.00138+d*d)+2.88*exp(-d*73.)+10.*ease(.013,.009,d));
    c+=visible*vec3(.49,.68,1.)*exp(-abs(ray.y/ray.z-glare.y/glare.z)*394.-abs(ray.x-glare.x)*9.);
    if(t>42.15){
        vec3 p=ray*9.6+vec3(4.6,3.7,11.84);
        float clouds=fb(p*(1.+rush*1.63+7.*ease(42.32,44.12,t))+t*.52);
        c=mix(c,vec3(.85,1.09,1.48)*(.51+clouds),ease(42.68,43.94,t+.35*(clouds-.5)));
        c=mix(c,vec3(1.56,1.89,2.25),ease(43.14,44.,t));
    }
    return c;
}
vec3 script(vec3 sky,vec3 ray){
    // The crawl stays in space. Reproject the viewing ray onto the original
    // plane so that only the scroll advances the letters relative to the stars.
    vec2 plane=.5+.5*ray.xy/(ray.z*lens*vec2(size.x/size.y,1.));
    float y=1.-plane.y;
    float horizon=.091;
    float d=(y-horizon)/(1.-horizon);
    if(d<.13)return sky;
    float row=(t-6.21)/1.332-(1./d-1.)/.193;
    float x=(plane.x-.5)/(.933*d)+.5;
    if(x<=0.||x>=1.||row<0.)return sky;
    vec2 wh=textureSize(letters,0);
    vec2 pos=vec2(x*wh.x,row*460.);
    if(pos.y>=wh.y)return sky;
    float alpha=texture(letters,pos/wh).r;
    // Small plates and molded studs share the type's perspective.
    vec2 b=pos/27.;
    vec2 s=fract(b)-.5;
    float r=length(s);
    float lit=dot(s,vec2(.86,.52));
    float knob=.73*exp(-pow(abs(r-.24)*16.,2.))*sat(.45-lit*2.6)-.39*ease(.34,.26,r)*sat(.35+lit*2.);

    float cut=min(min(fract(b.y),1.-fract(b.y)),abs(fract((b.x+floor(b.y)+1.)*.5)-.5)*2.);
    float weight=ease(.39,.97,d);
    vec3 face=vec3(1.46,1.094,.018)*(1.+weight*(knob-.34*ease(.071,.009,cut)));
    float extrude=texture(letters,(pos-vec2(0,5.))/wh).r;
    float vanish=ease(.242,.434,d)*ease(35.14,31.54,t)*ease(.99,.78,uv.y);
    sky=mix(sky,vec3(.51,.185,.009),extrude*vanish*.75);
    return mix(sky,face,alpha*vanish);
}
void main(){
    float rush=ease(38.13,44.32,t);
    vec3 ray=worldRay(uv*2.-1.,rush);
    vec3 c=orbital(ray,rush);
    if(t<8.4){
        vec4 a=textureLod(logo,uv,0.);
        float fade=ease(8.16,6.07,t);
        c=mix(c,a.rgb+max(0.,1.-a.a)*c,fade);
    }
    if(t>6.1&&t<35.14)c=script(c,ray);
    o=vec4(c,1.);
}
#endif
#ifdef PRINT
in vec2 uv;out vec4 o;uniform sampler2D img;
void main(){
    vec3 c=textureLod(img,uv,0.).rgb;
    vec3 bloom=textureLod(img,uv,2.).rgb*.046+textureLod(img,uv,4.).rgb*.067;
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
        bloom+=textureLod(img,uv+vec2(i,j)*46./size,6.).rgb*(.0132);
    }
    float k=.14+.26*ease(7.5,5.,t)+.29*ease(35.,37.,t);
    c+=k*bloom;
    c*=1.04-.44*dot(uv-.5,uv-.5);
    c=pow(max(vec3(0.),1.-exp(-1.69*c)),vec3(.5));
    c=max(vec3(0.),1.037*c-.034);
    c+=(hash(gl_FragCoord.xy+fract(t)*77.)-.5)*.006;
    o=vec4(c*ease(.0,.58,t),1.);
}
#endif
