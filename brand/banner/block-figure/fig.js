// node render.js 출력폴더 프레임...  (SCALE=.25이면 작은 점검용 그림으로 저장)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const [o,...fr]=process.argv.slice(2);
const html=fs.readFileSync(__dirname+'/head.html','utf8')+fs.readFileSync(__dirname+'/scene.js','utf8')+'</script></div></body></html>';
const s=http.createServer((q,r)=>{if(q.url==='/'){r.setHeader('content-type','text/html');return r.end(html)}const f=path.join(__dirname,path.normalize(q.url));if(!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('content-type','text/javascript');r.end(fs.readFileSync(f))}).listen(0,'127.0.0.1',async()=>{
 const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await br.newPage({viewport:{width:1080,height:1920}});let bad=0;p.on('pageerror',e=>{bad=1;console.log('ERR',e.message,(e.stack||'').slice(0,300))});
 let T=Date.now();await p.goto('http://127.0.0.1:'+s.address().port);await p.waitForFunction('window.ready',null,{timeout:20000}).catch(()=>{});fs.mkdirSync(o,{recursive:true});
 if(!bad)for(const f of fr){const d=await p.evaluate(f=>{renderAt(0);return figure(["#000000","#ffffff"][f%2],f>1)},+f);fs.writeFileSync(`${o}/${String(f).padStart(4,'0')}.png`,Buffer.from(d.split(',')[1],'base64'))}
 console.log('done',fr.length,Date.now()-T,'ms');await br.close();s.close()});
