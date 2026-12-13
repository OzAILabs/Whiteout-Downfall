#version 430
#ifdef VERT
in vec4 pt;
in vec4 rgba;
in vec4 props;
out vec2 st;
out vec4 C;
out vec4 param;
out float viewZ;
uniform mat4 vp;
uniform vec3 rt,up;
void main(){
    vec2 uv=vec2((gl_VertexID&1)*2-1,((gl_VertexID>>1)&1)*2-1);
    st=uv;
    float a=props.w;
    mat2 rot=mat2(cos(a),sin(a),-sin(a),cos(a));
    vec2 q=rot*(uv*vec2(pt.w,props.x));
    gl_Position=vp*vec4(pt.xyz+q.x*rt+q.y*up,1.);
    viewZ=gl_Position.w;
    C=rgba;
    param=vec4(props.y,props.z,pt.w,props.w);
}
#endif
#ifdef FRAG
in vec2 st;
in vec4 C;
in vec4 param;
in float viewZ;
out vec4 O;
uniform sampler2D lut,depth;
uniform vec2 size;
uniform float now;
float sat(float x){return clamp(x,0.,1.);}
float noise(vec2 p){return textureLod(lut,p/512.,0.).r;}
float fb(vec2 p){
    mat2 m=mat2(1.7,1.25,-1.25,1.7);
    return .51*noise(p)+.26*noise(m*p)+.13*noise(m*m*p)+.067*noise(m*m*m*p)+.033*noise(m*m*m*m*p);
}
void main(){
    float r2=dot(st,st);
    if(r2>=1.)discard;
    float d=texture(depth,gl_FragCoord.xy/size).x;
    d=.17*850./(850.-d*849.83);
    float fade=sat((d-viewZ)/min(2.15,param.z*.51));
    if(fade==0.)discard;
    float a=fade*C.a;
    float k=param.x;
    float t=param.y;
    if(k<.5){
        // drifting ice
        a*=smoothstep(1.,.05,r2);
        O=vec4(C.rgb*a,a*.74);
    }else if(k<1.5){
        // additive lens glow
        float v=exp(-r2*6.4)+.11*exp(-r2*1.95);
        O=vec4(C.rgb*a*v*(1.-r2),0.);
    }else if(k<2.5){
        // billowing powder
        vec2 wind=st*vec2(3.9,3.53)+vec2(param.w*13.1,-t*.66);
        float n=fb(wind+1.6*noise(wind*1.1+t*.43));
        a*=smoothstep(.05,.74,.68-r2+(n-.46)*1.3);
        O=vec4(C.rgb*(.61+.77*n)*a,a);
    }else{
        // turbulent fireball, ember, smoke. t is heat
        vec2 q=st*vec2(2.48,2.8);
        vec2 p=q+vec2(param.w*11.,t*1.82);
        p+=vec2(fb(p+9.+now*.26),fb(p+14.-t*.6))*2.47;
        float n=fb(p);
        float b=fb((p+q*.93)*2.4-t*.75);
        float density=1.-r2+(n-.53)*1.43+(b-.53)*.87;
        a*=smoothstep(.14,.47,density)*smoothstep(1.,.67,r2);
        float temp=sat((t-.43)*1.45+.44*density+(b-.67)*1.4);
        vec3 smoke=mix(vec3(.024,.033,.052),vec3(.216,.262,.35),sat(.5+st.y*.34-st.x*.25+n*.87-b));
        vec3 hot=vec3(2.66,.117,.003)*smoothstep(.0,.39,temp);
        hot+=vec3(8.1,1.19,.018)*smoothstep(.32,.78,temp);
        hot+=vec3(10.6,8.22,1.88)*smoothstep(.64,1.,temp);
        vec3 flame=hot+C.rgb*smoke;
        O=vec4(flame*a,a);
    }
}
#endif
