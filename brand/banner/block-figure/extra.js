window.figure=(bgc,who)=>{scene.children.forEach(o=>{if(o!==B&&!o.isLight&&!(o.isObject3D&&o.type==='Object3D'))o.visible=false});ALL.forEach(p=>p.parts.forEach(o=>o.visible=false));[...BX,ROPE,...EX,...KN,sco].forEach(o=>o.visible=false);fl.forEach(f=>f[0].visible=false);
 scene.background=new THREE.Color(bgc);scene.fog.density=0;warmAt();stage.sun.intensity=1.15;stage.hemi.intensity=.95;
 const wv=1;pose3(hero,V(0,0,0),.34,{ph:.12,walk:1,lean:.06,hy:-.1,face:'happy'});
 if(who)pose3(hero,V(0,0,0),-.3,{ph:.25,lean:.02,hy:-.12,roll:.05,face:'happy',hands:{R:V(1.0,-.35,2.5)},hk:1});
 camera3(V(0,-11,1.5),V(0,0,1.3),62,10,V(0,0,1.3));stage.sun.position.copy(toW(V(-5,-8,9)));stage.sun.target.position.copy(toW(V(0,0,1)));
 stage.render();return document.getElementById('c').toDataURL('image/png')};
