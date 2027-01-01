const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),L=(a,b,t)=>a+(b-a)*t,E=t=>{t=cl(t);return t*t*(3-2*t)},rmp=(t,a,b)=>E((t-a)/(b-a));
const rnd=s=>{const x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x)};
let cam;const sx=x=>(x-cam.x)*cam.z+540,sy=y=>(y-cam.y)*cam.z+1180;
const ln=(p,w,c)=>{X.strokeStyle=c;X.lineWidth=w*cam.z;X.lineCap=X.lineJoin='round';X.beginPath();p.forEach((q,i)=>X[i?'lineTo':'moveTo'](sx(q[0]),sy(q[1])));X.stroke()};
function ik(a,b,l,s){const dx=b[0]-a[0],dy=b[1]-a[1];let d=Math.hypot(dx,dy)||1;const q=Math.min(d,2*l-.5);const h=Math.sqrt(l*l-q*q/4);const ux=dx/d,uy=dy/d;return[a[0]+ux*q/2+uy*h*s,a[1]+uy*q/2-ux*h*s]}
function fig(o){const{x,y=null,dir=1,ph=0,walk=0,lean=0,kneel=0,col,scarf,a=1,t,hop=0,arms}=o;X.save();X.globalAlpha=a;
 const gy=f=>y===null?g(x+f):y,cr=Math.min(24,Math.abs(lean)*30);const hip=[x,gy(0)-L(146-cr+Math.abs(Math.sin(ph*2*Math.PI))*6*walk,78,kneel)];const ang=lean*dir;const sh=[hip[0]+Math.sin(ang)*118,hip[1]-Math.cos(ang)*118];
 const leg=k=>{const u=((ph+k/2)%1+1)%1;let fx=u<.5?L(47.5,-47.5,u*2):L(-47.5,47.5,E((u-.5)*2)),li=u<.5?0:Math.sin((u-.5)*2*Math.PI)*34;fx=L(k?-20:20,fx,walk)*dir;li*=walk;fx=L(fx,(k?-92:48)*dir,kneel);li=L(li,0,kneel)+hop*(k?50:8);const f=[x+fx,gy(fx)-6-li];return[hip,ik(hip,f,80,dir),f]};
 const hd=[sh[0]+Math.sin(ang*1.25+(o.nod||0)*dir)*56,sh[1]-Math.cos(ang*1.25+(o.nod||0)*dir)*56];
 const arm=k=>{let h;if(arms&&arms[k])h=arms[k](sh,hip);else{const s=(k?1:-1)*Math.cos(ph*2*Math.PI)*.5*walk;h=[sh[0]+Math.sin(s*dir+ang*.3)*104,sh[1]+Math.cos(s)*104]}return[sh,ik(sh,h,62,-dir),h]};
 if(o.glow){X.shadowColor=o.glow;X.shadowBlur=34}
 const dim=o.dim||col;ln(leg(1),19,dim);ln(arm(1),16,dim);if(o.sack)o.sack(sh,hip,ang);ln([hip,sh],23,col);ln(leg(0),19,col);
 X.fillStyle=col;X.beginPath();X.arc(sx(hd[0]),sy(hd[1]),36*cam.z,0,7);X.fill();
 X.shadowBlur=0;const wv=i=>[sh[0]-dir*(i*26),sh[1]-14+Math.sin(t*6-i*.9)*i*5+i*i*1.3];ln([0,1,2,3,4].map(wv),15,scarf);ln([[sh[0]-10,sh[1]-16],[sh[0]+12,sh[1]-14]],24,scarf);
 ln(arm(0),16,col);X.restore();return{sh,hip,hd}}
function stone(x,y,s,rot,txt,done,seed){X.save();X.translate(sx(x),sy(y));X.rotate(rot);X.scale(s*cam.z,s*cam.z);X.beginPath();const n=9;for(let i=0;i<n;i++){const a=i/n*6.283+.2,r=.9+.16*rnd(seed+i);X[i?'lineTo':'moveTo'](Math.cos(a)*92*r,Math.sin(a)*48*r)}X.closePath();
 const gr=X.createLinearGradient(0,-50,0,50);gr.addColorStop(0,done?'#f4c069':'#7e8799');gr.addColorStop(1,done?'#a8652c':'#434b5d');X.fillStyle=gr;if(done){X.shadowColor='#ffb648';X.shadowBlur=26}X.fill();X.shadowBlur=0;X.lineWidth=4;X.strokeStyle=done?'#ffe3ae':'#a6afc0';X.stroke();
 if(txt){X.fillStyle=done?'#2a1606':'#fff';X.font='400 31px Anton';X.textAlign='center';X.textBaseline='middle';X.fillText(txt,0,3,150)}X.restore()}
function label(txt,x,y,a,col){if(a<=0)return;X.save();X.globalAlpha=a;X.font='400 36px Anton';X.letterSpacing='5px';X.textAlign='center';X.fillStyle=col;X.shadowColor='#000';X.shadowBlur=12;X.fillText(txt,sx(x),sy(y));X.restore()}
const mix=(a,b,k)=>{const p=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));const A=p(a),B=p(b);return`rgb(${A.map((v,i)=>Math.round(L(v,B[i],k)))})`};
function dust(t,t0,x,y,n,col){const k=(t-t0)/.8;if(k<0||k>1)return;for(let i=0;i<n;i++){const a=Math.PI*(1+rnd(i+t0)),v=60+130*rnd(i*3+t0);X.globalAlpha=(1-k)*.7;X.fillStyle=col;X.beginPath();X.arc(sx(x+Math.cos(a)*v*k*1.6),sy(y+Math.sin(a)*v*k*.7+40*k*k),(5+9*rnd(i))*cam.z*(1-k*.5),0,7);X.fill()}X.globalAlpha=1}
const bez=(a,b,h,k)=>[L(a[0],b[0],k),L(a[1],b[1],k)-Math.sin(Math.PI*k)*h];