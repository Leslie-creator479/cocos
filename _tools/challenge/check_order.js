const fs=require('fs'),path=require('path');
const norm=t=>t.replace(/<[^>]+>/g,' ').replace(/[^A-Za-z]+/g,'').toLowerCase();
let n=0,skip=0,bad=[];
for(const r of fs.readdirSync('study')){ if(!/^(\d{4}-\d\d-g\d|suneung-)/.test(r))continue;
 for(const d of fs.readdirSync('study/'+r)){const f=`study/${r}/${d}/index.html`; if(!fs.existsSync(f))continue;
  const s=fs.readFileSync(f,'utf8'); const m=s.match(/(?:const|var|let)\s+DATA\s*=\s*\{/); if(!m){skip++;continue}
  let D; try{const st=s.indexOf('{',m.index); let end=s.indexOf('</script>',st); let body=s.slice(st,end);
   // cut at matching brace
   let dep=0,q=null,k=0; for(;k<body.length;k++){const c=body[k]; if(q){if(c=='\\')k++;else if(c==q)q=null;continue} if(c=="'"||c=='"'||c=='`'){q=c;continue} if(c=='/'&&body[k+1]=='/'){k=body.indexOf('\n',k);continue} if(c=='{')dep++; if(c=='}'&&--dep==0)break}
   D=new Function('return '+body.slice(0,k+1))()}catch(e){skip++;console.log('skip',f,e.message);continue}
  const arr=D.sentences||D.S||Object.values(D).find(v=>Array.isArray(v)&&v[0]&&v[0].en&&v[0].ko)||[]; const full=norm(arr.map(x=>x.en).join(' '));
  if(!full){skip++;continue}
  for(const q of D.quiz||[]){ if(!/순서/.test(q.type)||!q.q)continue; const t=q.q.replace(/<span class="box">.*?<\/span>/s,''); const p={}; let mm; const re=/\(([ABC])\)([\s\S]*?)(?=\([ABC]\)|$)/g;
   while(mm=re.exec(t)) p[mm[1]]=norm(mm[2]).slice(0,45);
   if(!p.A||!p.B||!p.C)continue; const pos=['A','B','C'].map(k=>[k,full.indexOf(p[k])]);
   if(pos.some(x=>x[1]<0)){skip++;continue} n++;
   const want=pos.sort((a,b)=>a[1]-b[1]).map(x=>x[0]).join(''); const got=q.o[q.a].replace(/[^ABC]/g,'');
   if(want!==got)bad.push(`${f} 표시 ${got} 실제 ${want}`)}
 }}
console.log('검사',n,'건너뜀',skip,'불일치',bad.length); console.log(bad.join('\n'));
