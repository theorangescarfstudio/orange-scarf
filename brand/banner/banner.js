const IMG=new Image();IMG.src='data:image/png;base64,@@';
// 배너 2560x1440. 어디서나 보이는 구역 x507~2053, y508~931
const W=2560,H=1440,Z=.93;
const GR=(x0,y0,x1,y1,st)=>{const q=X.createLinearGradient(x0,y0,x1,y1);st.forEach(([o,c])=>q.addColorStop(o,c));return q};
const PB=[[-200,1100],[60,1060],[330,668],[515,905],[1265,908],[1440,664],[1590,876],[1660,884],[1990,872],[2240,800],[2420,560],[2700,860]];
const PD=[[-200,1100],[60,1060],[330,668],[515,905],[1235,908],[1330,884],[1640,892],[1990,878],[2240,800],[2420,560],[2700,860]];const PC=[[-200,1100],[60,1060],[330,668],[515,905],[1235,908],[1410,700],[1570,880],[1760,620],[1990,890],[2240,800],[2420,560],[2700,860]];let P=PB;
const g0=x=>{for(let i=1;i<P.length;i++)if(x<=P[i][0]){const a=P[i-1],b=P[i];return L(a[1],b[1],(x-a[0])/(b[0]-a[0]))}return 860},g=x=>(g0(x-14)+g0(x)*2+g0(x+14))/4;
function path(p){X.beginPath();p.forEach((q,i)=>X[i?'lineTo':'moveTo'](...q))}
function banner(tag,mode){P=mode=='D'?PD:mode=='C'?PC:PB;C.width=W;C.height=H;
 X.fillStyle=GR(0,0,0,1000,[[0,'#070a16'],[.5,'#131e40'],[.8,'#2b3566'],[1,'#4a4470']]);X.fillRect(0,0,W,H);
 let q=X.createRadialGradient(1900,930,0,1900,930,1150);q.addColorStop(0,'rgba(255,170,100,.72)');q.addColorStop(.35,'rgba(226,120,92,.42)');q.addColorStop(1,'rgba(120,70,110,0)');X.fillStyle=q;X.fillRect(0,0,W,H);
 for(let i=0;i<260;i++){const x=rnd(i+20)*W,y=rnd(i+400)*900;X.globalAlpha=(.2+.6*rnd(i))*cl((Math.hypot(x-1900,y-930)-350)/700);X.fillStyle='#dfe8ff';X.beginPath();X.arc(x,y,1+2.4*rnd(i+60),0,7);X.fill()}X.globalAlpha=1;
 [[730,210,'#25305c','#a25f6c',250,3],[850,190,'#18214a','#643f5e',190,77]].forEach(([b,h,c1,c2,w,s])=>{const p=[[0,H]];for(let i=-1;i<16;i++)p.push([i*w+rnd(i+s)*60,b+(rnd(i*3+s)*.7-(i%2?0:.6))*h]);p.push([W,H]);X.fillStyle=GR(0,0,W,0,[[0,c1],[.35,c1],[.72,c2],[1,c1]]);path(p);X.fill()});
 const pts=[];for(let x=-10;x<=W+10;x+=5)pts.push([x,g(x)+rnd(Math.round(x/14))*3]);
 path([[-10,H],...pts,[W+10,H]]);X.fillStyle=GR(0,650,0,H,[[0,'#1b2140'],[1,'#05070e']]);X.fill();
 for(let i=0;i<W/80;i++)for(let j=0;j<12;j++){const x=i*80+rnd(i*7+j)*60,y=g(x)+44+j*72+rnd(i+j*13)*40;X.fillStyle=`rgba(170,180,225,${.04+.05*Math.abs(rnd(i*j+2))})`;X.beginPath();for(let k=0;k<6;k++){const a=k/6*6.28,r=10+18*rnd(i*5+j);X[k?'lineTo':'moveTo'](x+Math.cos(a)*r,y+Math.sin(a)*r*.6)}X.fill()}
 path(pts);X.strokeStyle=GR(0,0,W,0,[[0,'#8fa0c4'],[.5,'#a9a8c8'],[.74,'#ffd9a0'],[1,'#c9a0a0']]);X.lineWidth=4.5;X.lineJoin='round';X.stroke();
 // 목도리: 점마다 두께가 다르고, r이 커질수록 뜨개 질감이 드러난다
 const arc=(A,B,sag,pw=0,N=90)=>Array.from({length:N+1},(_,k)=>{const u=k/N;return[L(A[0],B[0],u),L(A[1],B[1],u)+(pw?1-Math.pow(Math.abs(2*u-1),pw):4*u*(1-u))*sag+(pw?Math.sin(u*40)*2.5*cl(8*u*(1-u)-.6):0)]});
 const cloth=(S,wf,rf)=>{const n=S.length,a=[],b=[],T=[];let d=0;S.forEach((p,i)=>{const q=S[Math.min(n-1,i+1)],o=S[Math.max(0,i-1)],l=Math.hypot(q[0]-o[0],q[1]-o[1])||1,nx=-(q[1]-o[1])/l,ny=(q[0]-o[0])/l,w=wf(p[0])/2;if(i)d+=Math.hypot(p[0]-S[i-1][0],p[1]-S[i-1][1]);a.push([p[0]-nx*w,p[1]-ny*w]);b.unshift([p[0]+nx*w,p[1]+ny*w]);T.push([p,nx,ny,w,d])});
  const E=[a,b].map(e=>e);X.save();X.shadowColor='rgba(255,138,61,.6)';X.shadowBlur=26;path([...a,...b]);X.closePath();X.fillStyle='#c9602a';X.fill();X.restore();
  path([...a,...T.slice().reverse().map(([p,x,y,w])=>[p[0]+x*w*.55,p[1]+y*w*.55])]);X.fillStyle='#ff8a3d';X.fill();
  let nx=0;T.forEach(([p,x,y,w,d])=>{if(d<nx)return;const k=rf(p[0]);nx=d+Math.max(7,w*.62);if(k<=0)return;X.globalAlpha=k*.6;X.strokeStyle='#a8430f';X.lineWidth=Math.max(2,w*.17);X.lineCap='butt';X.beginPath();X.moveTo(p[0]-x*w,p[1]-y*w);X.quadraticCurveTo(p[0]+w*.25,p[1],p[0]+x*w,p[1]+y*w);X.stroke()});X.globalAlpha=1};
 cam={x:0,y:0,z:Z};const man=(hx,z,q)=>{cam.z=z;const o={x:(hx-540)/z,y:(g(hx)+2-1180)/z,t:1.3,ph:.97,walk:1,lean:.24,nod:-.05,col:'#fff',dim:'#aab4cc',scarf:'rgba(0,0,0,0)',...q},r=fig({...o,a:0});return{o,r,n:[sx(r.sh[0])-12,sy(r.sh[1])-15],draw(){fig(o);ln([[r.sh[0]-14,r.sh[1]-17],[r.sh[0]+13,r.sh[1]-14]],25,'#ff8a3d')}}};
 const left=[...arc([-60,800],[330,656],26)];
 if(mode=='D'){const m=man(1455,.9,{lean:.12}),bh=338,bw=bh*IMG.width/IMG.height,bx=1862-bw/2,by=g(1862)+8-bh,nk=[bx+bw*.2,by+bh*.3];
  X.fillStyle='rgba(5,6,16,.45)';for(const[x,w]of[[1862,95]]){X.beginPath();X.ellipse(x,g(x)+5,w,9,0,0,7);X.fill()}
  cloth([...left,...arc([330,656],m.n,256,6).slice(1)],x=>15,x=>0);m.draw();
  cloth(arc([m.n[0]+14,m.n[1]],nk,62),x=>L(16,38,E((x-1480)/300)),x=>E((x-1500)/170));X.drawImage(IMG,bx,by,bw,bh)}
 else if(mode=='C'){const end=Array.from({length:80},(_,k)=>{const u=k/79;return[1760+u*245,606+Math.sin(u*6.6)*-34*u**.5-u*26]});
  const S=[...left,...arc([330,654],[1410,688],222,6).slice(1),...arc([1410,688],[1760,606],78).slice(1),...end.slice(1)],e=S[S.length-1];
  for(let i=-3;i<=3;i++){X.strokeStyle=i%2?'#c9602a':'#ff8a3d';X.lineWidth=5;X.lineCap='round';X.beginPath();X.moveTo(e[0]-4,e[1]+i*5);X.quadraticCurveTo(e[0]+16,e[1]+i*6-3,e[0]+34+rnd(i+9)*8,e[1]+i*7+4);X.stroke()}
  cloth(S,x=>L(20,40,E((x-1250)/500)),x=>1)}
 else{const m=man(1815,Z,{});cloth([...left,...arc([330,656],[1440,652],243,6).slice(1),...arc([1440,652],m.n,24).slice(1)],x=>15,x=>0);m.draw()}
 for(let i=0;i<90;i++){X.globalAlpha=.15+.35*rnd(i+9);X.fillStyle=rnd(i+3)>.5?'#ffe7b0':'#cfdcff';X.beginPath();X.arc(rnd(i+50)*W,380+rnd(i+90)*700,1.5+3*rnd(i+5),0,7);X.fill()}X.globalAlpha=1;
 const V=X.createRadialGradient(W/2,720,700,W/2,720,1500);V.addColorStop(0,'rgba(0,0,0,0)');V.addColorStop(1,'rgba(0,0,0,.6)');X.fillStyle=V;X.fillRect(0,0,W,H);
 X.textAlign='left';X.textBaseline='alphabetic';X.shadowColor='rgba(4,6,14,.7)';X.shadowBlur=18;X.font='400 122px Anton';X.fillStyle='#fff';X.fillText('ORANGE SCARF',545,645);X.fillStyle='#ff8a3d';X.fillText('STORIES',545,784);
 X.font='600 34px Inter';X.fillStyle='#e6ecff';X.fillText(tag,547,843);X.shadowBlur=0;return C.toDataURL('image/png')}
