#version 430
#ifdef SHAPE
layout(location=0) in vec3 p;
layout(location=1) in vec3 n;
layout(location=2) in float occ;
layout(location=3) in vec4 row0;
layout(location=4) in vec4 row1;
layout(location=5) in vec4 row2;
layout(location=6) in vec4 paint;
uniform mat4 vp;
out vec3 N;
out vec4 C;
void main(){
    mat4x3 tr=transpose(mat3x4(row0,row1,row2));
    vec3 W=tr*vec4(p,1);
    N=normalize(tr*vec4(n,0));
    C=vec4(paint.xyz*occ,paint.a);
    gl_Position=vp*vec4(W,1);
}
#endif
#ifdef LAND
layout(location=0) in vec3 p;
layout(location=1) in vec3 n;
uniform mat4 vp;
out vec3 N;
out vec4 C;
void main(){
    N=n;
    C=vec4(.76,.862,.94,-2.);
    gl_Position=vp*vec4(p,1);
}
#endif
#ifdef BUFFER
in vec3 N;
in vec4 C;
layout(location=0) out vec4 Color;
layout(location=1) out vec4 Normal;
void main(){
    Color=C;
    Normal=vec4(normalize(N),0.);
}
#endif
#ifdef SHADOW
void main(){}
#endif
#ifdef SCREEN
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2-1,0,1);
}
#endif
#ifdef SHADE
in vec2 uv;
out vec4 O;
uniform sampler2D albedo, normals, zbuf, lut;
uniform sampler2DShadow sunmap;
uniform vec3 eye, fwd, right, up, sun;
uniform mat4 sm;
uniform float time, nearZ, farZ, pixel, phase, shadowScale;
uniform vec2 size;
uniform vec4 lights[16];
uniform int nlight;
float sat(float x){return clamp(x,0.,1.);}
float noise(vec2 p){return textureLod(lut,p*(1./512.),0.).r;}
float fb(vec2 p){
    mat2 R=mat2(1.74,1.11,-1.11,1.74);
    float a=noise(p)*.505;
    p=R*p; a+=noise(p)*.264;
    p=R*p; a+=noise(p)*.13;
    p=R*p; a+=noise(p)*.066;
    return a+noise(R*p)*.035;
}
const vec3 dusk=vec3(.83,1.09,1.43);
const vec3 gold=vec3(1.,.699,.422);
const vec3 bright=vec3(1.0,.855,.685);
const vec3 blue=vec3(.04,.176,.47);
vec3 sky(vec3 rd){
    float y=max(rd.z,.001);
    float sunD=length(rd-sun);
    vec3 hor=mix(dusk,vec3(2.,1.36,.8),exp(-1.75*sunD*sunD));
    vec3 c=mix(hor,blue,pow(1.-exp(-y*3.1),.8));
    c=mix(c,blue*.38,smoothstep(.31,1.3,y));
    vec2 st=rd.xy/(y+.074);
    st+=time*vec2(.004,-.002);
    vec2 w=vec2(.9*st.x,2.23*st.y);
    float n=fb(w*2.53+2.1*noise(w*1.4));
    float high=fb(w*vec2(2.37,7.83)+7.);
    float m=smoothstep(.373,.715,n*.86+high*.2);
    float lit=fb(w*2.53+2.1*noise(w*1.4)+sun.xy*.29);
    vec3 cloud=mix(vec3(.42,.58,.81),vec3(1.5,1.59,1.7),sat(1.83-lit*2.2));
    cloud+=gold*exp(-sunD*sunD*4.)*1.06;
    c=mix(c,cloud,m*smoothstep(.015,.325,y)*.91);
    c+=gold*(.061/(.035+sunD*sunD)+.77*exp(-sunD*sunD*30.)+13.*exp(-sunD*sunD*550.));
    c+=bright*40.*smoothstep(.038,.03,sunD);
    return c;
}
float distAt(vec2 u){
    float z=textureLod(zbuf,u,0.).r;
    return (nearZ*farZ)/(farZ-z*(farZ-nearZ));
}
float ao(vec3 rd,vec3 nor,float dist,float angle){
    // Project a world-space sampling hemisphere into the depth buffer
    vec2 d=vec2(cos(angle),sin(angle));
    float rad=min(2.6,max(.47,dist*.037));
    vec2 ds=vec2(1.,size.x/size.y)*min(.2,rad/(dist*length(right)*2.));
    float oc=0;
    for(int i=0;i<16;i++){
        float t=(i+.55)/16.;
        vec2 v=d*ds*(.035+.965*t*t);
        float z=distAt(uv+v);
        vec3 dv=(z-dist)*rd+2.*z*(right*v.x+up*v.y);
        float r2=dot(dv,dv)+.0001;
        float amt=sat(dot(nor,dv)*inversesqrt(r2)-.095-.005*dist/40.);
        oc+=amt*sat(1.-r2/(rad*rad*1.4));
        d=mat2(-.737,.675,-.675,-.737)*d;
    }
    return pow(max(.12,1.-oc*(2.03/16.)),2.);
}
float shadow(vec3 W,vec3 N,float angle){
    vec3 q=(sm*vec4(W+N*shadowScale*.026,1)).xyz*.5+.5;
    float fade=smoothstep(.415,.498,max(abs(q.x-.5),abs(q.y-.5)));
    if(fade>=1.)return 1.;
    vec2 d=vec2(sin(angle),cos(angle));
    float s=0.;
    for(int i=0;i<12;i++){
        s+=texture(sunmap,vec3(q.xy+d*(.000094+.000043*i),q.z-.000089*shadowScale));
        d=mat2(-.737,.675,-.675,-.737)*d;
    }
    return mix(s*(1./12.),1.,fade);
}
void main(){
    vec2 ndc=uv*2.-1.;
    vec3 ray=fwd+ndc.x*right+ndc.y*up;
    vec3 rd=normalize(ray);
    float z=distAt(uv);
    if(z>farZ*.999){O=vec4(sky(rd),farZ);return;}
    vec3 W=eye+ray*z;
    vec3 N=normalize(textureLod(normals,uv,0.).xyz);
    vec4 a=textureLod(albedo,uv,0.);
    bool land=a.a< -1.5;
    bool snow=land||a.a<-.4;
    float angle=6.283185*fract(noise(gl_FragCoord.xy)*2.+phase);
    float nv=sat(dot(-rd,N));
    float ns=dot(N,sun);
    float sh=ns>0.?shadow(W,N,angle):0.;
    float occ=z<180.?ao(ray,N,z,angle):1.;
    float nl=sat(ns);
    vec3 color=a.rgb;
    if(land){
        vec2 st=W.xy+W.z*vec2(.28,.81);
        float ice=fb(st*vec2(.22,.53));
        float rock=(1.-smoothstep(.36,.72,N.z+(ice-.5)*.66))*smoothstep(1.,8.,W.z);
        color=mix(color*(ice*.34+.79),vec3(.136,.206,.293)*ice,rock);
        occ*=mix(1.,.78+.22*ice,smoothstep(1.,12.,W.z));
    }
    // Broad sky fill, luminous snow bounce and a warm, low key.
    vec3 skycol=mix(vec3(.158,.237,.36),vec3(.472,.675,1.02),N.z*.5+.5);
    vec3 fill=skycol*.75+vec3(.23,.38,.53)*max(0.,-N.z);
    fill*=.77+.23*dot(N,normalize(vec3(1.,-.42,.26)));
    vec3 diffuse=fill*occ+sh*(nl*2.13)*bright*mix(occ,1.,.79);
    vec3 R=reflect(rd,N);
    float sr=sat(dot(R,sun));
    float fres=.04+.71*pow(1.-nv,4.9);
    vec3 env=mix(vec3(.33,.47,.64),vec3(.12,.31,.6),smoothstep(-.5,.45,R.z));
    env+=vec3(.59,.78,1.)*exp(-R.z*R.z*38.);
    env+=vec3(.69,.84,1.)*smoothstep(.76,.98,R.z);
    env+=vec3(.42,.62,1.)*smoothstep(.25,.38,R.z)*smoothstep(.55,.39,R.z);
    vec3 shine=occ*(env*fres+gold*.35*pow(sr,10.));
    shine+=sh*bright*(2.84*pow(sr,105.)+.34*pow(sr,12.)+8.6*pow(sr,460.))*(.35+fres*5.);
    if(snow)shine*=.076;
    vec3 lit=diffuse*color+shine;
    if(land)lit*=mix(1.,.65,smoothstep(3.,27.,W.z));
    lit+=max(0.,a.a)*color;
    for (int j=0;j<nlight;j++){
        vec4 l=lights[j];
        vec3 delta=l.xyz-W;
        float d2=dot(delta,delta)+.13;
        vec3 dir=delta*inversesqrt(d2);
        vec3 hue= l.w<0.?vec3(.095, .59,1.):mix(vec3(1.,.02,.006),vec3(1.,.36,.057),smoothstep(48.,300.,l.w));
        float k=max(0.,abs(l.w)/(d2+1.)-.033);
        lit+=hue*k*(color*(sat(dot(dir,N))+.053)+pow(sat(dot(R,dir)),32.)*.55);
    }
    float haze=1.-exp(-pow(max(0.,length(W-eye)-19.)*.0029,1.88));
    float mist=exp(-abs(W.z)*.103)*smoothstep(18.,174.,z)*(.154+.36*noise(W.xy*.037+time*.18));
    vec3 fog=dusk*.79+gold*.43*pow(max(dot(rd,sun),0.),4.);
    lit=mix(lit,fog,sat(haze+(1.-haze)*mist));
    lit+=gold*.116*pow(sat(dot(rd,sun)),7.);
    O=vec4(lit,z);
}
#endif
