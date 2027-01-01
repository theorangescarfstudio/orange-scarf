()=>{const out={};const G=(x0,y0,x1,y1,st)=>{const g=X.createLinearGradient(x0,y0,x1,y1);st.forEach(([o,c])=>g.addColorStop(o,c));return g};
const poly=(p,c)=>{X.fillStyle=c;X.beginPath();p.forEach((q,i)=>X[i?'lineTo':'moveTo'](...q));X.closePath();X.fill()};
const sun=(x,y,r,R)=>{const g=X.createRadialGradient(x,y,0,x,y,R);g.addColorStop(0,'rgba(255,214,140,.75)');g.addColorStop(1,'rgba(255,150,80,0)');X.fillStyle=g;X.fillRect(0,0,C.width,C.height);X.fillStyle='#ffe3a6';X.beginPath();X.arc(x,y,r,0,7);X.fill()};
// ---- 프로필 1024
C.width=C.height=1024;X.fillStyle=G(0,0,0,1024,[[0,'#0b1230'],[.6,'#1d2b58'],[1,'#3b3a6b']]);X.fillRect(0,0,1024,1024);
for(let i=0;i<34;i++){X.globalAlpha=.3+.5*rnd(i);X.fillStyle='#dfe8ff';X.beginPath();X.arc(rnd(i+20)*1024,rnd(i+40)*620,2+3*rnd(i+60),0,7);X.fill()}X.globalAlpha=1;
poly([[0,1024],[0,800],[190,660],[400,850],[640,640],[1024,860],[1024,1024]],'#141d3f');
X.lineCap=X.lineJoin='round';
X.strokeStyle='#fff';X.lineWidth=100;X.beginPath();X.moveTo(560,640);X.lineTo(530,1100);X.stroke();
X.lineWidth=72;X.beginPath();X.moveTo(560,720);X.lineTo(735,860);X.lineTo(700,1090);X.stroke();X.beginPath();X.moveTo(545,720);X.lineTo(385,880);X.lineTo(420,1090);X.stroke();
// 목도리 꼬리
const tail=(pts,w0,w1,c)=>{const N=60,a=[],b=[];const P=k=>{const[m,n,o,p]=pts,u=1-k;return[0,1].map(j=>u*u*u*m[j]+3*u*u*k*n[j]+3*u*k*k*o[j]+k*k*k*p[j])};for(let i=0;i<=N;i++){const k=i/N,p=P(k),q=P(Math.min(1,k+.01)),r=P(Math.max(0,k-.01));const dx=q[0]-r[0],dy=q[1]-r[1],l=Math.hypot(dx,dy),w=L(w0,w1,k)/2;a.push([p[0]-dy/l*w,p[1]+dx/l*w]);b.unshift([p[0]+dy/l*w,p[1]-dx/l*w])}poly(a.concat(b),c)};
tail([[520,640],[380,760],[260,560],[95,735]],84,118,'#d9601c');tail([[520,620],[380,690],[270,450],[70,565]],88,126,'#ff8a3d');
X.fillStyle='#fff';X.beginPath();X.arc(590,385,196,0,7);X.fill();
X.strokeStyle='#ff8a3d';X.lineWidth=122;X.beginPath();X.moveTo(478,618);X.quadraticCurveTo(570,668,676,606);X.stroke();X.strokeStyle='#d9601c';X.lineWidth=12;X.beginPath();X.moveTo(455,640);X.quadraticCurveTo(570,696,700,628);X.stroke();
out.profile=C.toDataURL('image/png');
// ---- 배너 2560x1440, 안전영역 1546x423 (x507~2053, y508~931)
C.width=2560;C.height=1440;X.fillStyle=G(0,0,2560,300,[[0,'#0a1026'],[.42,'#1c2a55'],[.72,'#a65a58'],[1,'#f0a060']]);X.fillRect(0,0,2560,1440);
for(let i=0;i<170;i++){const x=rnd(i+20)*1500;X.globalAlpha=(1-x/1500)*(.3+.6*rnd(i));X.fillStyle='#dfe8ff';X.beginPath();X.arc(x,rnd(i+400)*1000,1.5+2.5*rnd(i+60),0,7);X.fill()}X.globalAlpha=1;
sun(1985,610,85,800);
poly([[0,1440],[0,900],[260,720],[520,930],[800,760],[1080,950],[1400,770],[1680,930],[2050,700],[2330,880],[2560,760],[2560,1440]],G(0,0,2560,0,[[0,'#18213f'],[.5,'#2b2a50'],[1,'#8a4c58']]));
const gy=x=>x<1480?905:x<1860?905-(x-1480)*.5:715;const pts=[];for(let x=0;x<=2560;x+=20)pts.push([x,gy(x)]);
poly(pts.concat([[2560,1440],[0,1440]]),G(0,700,0,1440,[[0,'#1b1c38'],[1,'#080a16']]));X.strokeStyle=G(0,0,2560,0,[[0,'#6c7ba6'],[1,'#ffd9a0']]);X.lineWidth=5;X.beginPath();pts.forEach((p,i)=>X[i?'lineTo':'moveTo'](...p));X.stroke();
cam={x:0,y:0,z:.52};const W=(x,y)=>[(x-540)/.52,(y-1180)/.52];
for(let i=0;i<4;i++){const x=1530+i*92,p=W(x,gy(x)+4);stone(p[0],p[1],.78,-.1,'DONE',true,i*11)}
const F=(x,y,o)=>{const p=W(x,y);fig({x:p[0],y:p[1],t:1.3,ph:.1,walk:1,lean:.1,...o})};
F(1210,905,{col:'#8fa8d8',dim:'#6f86b5',scarf:'#ff8a3d',a:.6,glow:'rgba(130,170,255,.8)'});
F(1400,905,{col:'#fff',dim:'#aab4cc',scarf:'#ff8a3d',ph:.35});
F(1905,715,{col:'#ffe9bd',dim:'#e0b570',scarf:'#ff7a2a',walk:0,lean:.03,glow:'rgba(255,200,110,.9)',arms:[s=>[s[0]+70,s[1]-98],s=>[s[0]-70,s[1]-98]]});
X.textAlign='left';X.textBaseline='alphabetic';X.font='400 122px Anton';X.fillStyle='#fff';X.fillText('ORANGE SCARF',545,665);X.fillStyle='#ff8a3d';X.fillText('STORIES',545,812);X.font='600 33px Inter';X.fillStyle='#d5def5';X.fillText('Who you were. Who you\u2019re becoming.',547,872);
out.banner=C.toDataURL('image/png');return out}
