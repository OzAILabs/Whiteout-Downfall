#version 430
in vec2 uv;
out vec4 O;
uniform sampler2D src;
#ifdef ADD
uniform float weight;
void main(){vec4 a=textureLod(src,uv,0.);O=vec4(min(a.rgb,vec3(78.)),a.a)*weight;}
#endif
#ifdef DOWN
uniform vec2 dx;
void main(){
    vec3 a=textureLod(src,uv,0.).rgb*4.;
    a+=textureLod(src,uv+dx,0.).rgb;
    a+=textureLod(src,uv-dx,0.).rgb;
    a+=textureLod(src,uv+vec2(dx.x,-dx.y),0.).rgb;
    a+=textureLod(src,uv+vec2(-dx.x,dx.y),0.).rgb;
    O=vec4(a*.125,1.);
}
#endif
#ifdef PRINT
uniform vec2 size;
uniform sampler2D b1,b2,b3,b4,b5,b6,lut;
uniform float focal,iris,fade,grain,exposure;
float coc(float z){return min(1.,abs(1.-focal/max(z,.2))*iris);}
vec3 blur(vec2 st,float a) {
    vec4 base=textureLod(src,st,0.);
    float amt=coc(base.a);
    if(amt<.04)return base.rgb;
    vec2 d=vec2(cos(a),sin(a));
    vec3 c=base.rgb;
    float w=1.;
    for(int i=0;i<24;i++){
        float r=sqrt((i+.5)/24.);
        vec4 s=textureLod(src,st+d*r*amt*vec2(1.,size.x/size.y)*.007,0.);
        float k=smoothstep(.0,.31,coc(s.a)+.21-amt*r);
        w+=k;
        c+=k*s.rgb;
        d=mat2(-.737,.675,-.675,-.737)*d;
    }
    return c/w;
}
vec3 film(vec3 x) {
    // soft white shoulder, retaining primary colors on translucent pieces
    x=max(x-.004,vec3(0.));
    x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);
    return pow(max(x,vec3(0.)),vec3(1./2.2));
}
void main(){
    vec2 l=uv-.5;
    float v=dot(l,l);
    float n=textureLod(lut,gl_FragCoord.xy/512.+grain,0.).r-.5;
    vec3 col=blur(uv,n*6.28318);
    vec2 shift=l*v*.0024;
    vec2 ca=vec2(texture(src,uv+shift).r,texture(src,uv-shift).b);
    col.rb=mix(col.rb,ca,.38*(1.-coc(texture(src,uv).a)));
    vec3 halo=texture(b1,uv).rgb*.33+texture(b2,uv).rgb*.29+texture(b3,uv).rgb*.29+texture(b4,uv).rgb*.41+texture(b5,uv).rgb*.53+texture(b6,uv).rgb*.59;
    vec3 streak=vec3(0.);
    for(int i=-14;i<=14;i++){
        float x=float(i)*.0033;
        vec3 a=textureLod(b2,uv+vec2(x,0.),0.).rgb;
        streak+=max(a-vec3(1.57),vec3(0.))*.012*(1.-abs(x)*19.);
    }
    col=col*.87+max(vec3(0.),halo-.81)*.089+streak*vec3(.75,.73,.91);
    col*=exposure*(1.086-1.04*v);
    col=film(col);
    col=col*1.106-.074;
    col=mix(vec3(dot(col,vec3(.2126,.7152,.0722))),col,1.145);
    O=vec4(clamp(col+n*.019,0.,1.)*fade,1.);
}
#endif
