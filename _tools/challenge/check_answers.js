const fs=require('fs');const C='①②③④⑤';let n=0,bad=[];
for(const r of fs.readdirSync('study')){ if(!/^(\d{4}-\d\d-g\d|suneung-)/.test(r))continue;
 for(const d of fs.readdirSync('study/'+r)){const f=`study/${r}/${d}/index.html`; if(!fs.existsSync(f))continue;
  const s=fs.readFileSync(f,'utf8'); const m=s.match(/(?:const|var|let)\s+DATA\s*=\s*\{/); if(!m)continue;
  const body=s.slice(s.indexOf('{',m.index),s.indexOf('</script>',m.index)); let dep=0,q=null,k=0;
  for(;k<body.length;k++){const c=body[k]; if(q){if(c=='\\')k++;else if(c==q)q=null;continue} if(c=="'"||c=='"'||c=='`'){q=c;continue} if(c=='/'&&body[k+1]=='/'){k=body.indexOf('\n',k);continue} if(c=='{')dep++; if(c=='}'&&--dep==0)break}
  let D;try{D=new Function('return '+body.slice(0,k+1))()}catch(e){console.log('skip',f);continue}
  for(const [set,qs] of [['기본',D.quiz||[]],['도전',D.challenge||[]]]) qs.forEach((x,i)=>{ if(!x.e||x.a==null)return;
   const e=x.e.replace(/<[^>]+>/g,''); const plain=x.o.every((o,j)=>o.replace(/<[^>]+>/g,'').trim()===C[j]);
   let ex=null; const m1=e.match(/([①-⑤])(?:이|가|번이|번)? ?정답/); 
   if(m1) ex=C.indexOf(m1[1]);
   else if(plain){const m2=e.match(/^\s*(?:정답은 ?)?([①-⑤])/); if(m2)ex=C.indexOf(m2[1]);}
   else {const m3=e.match(/정답은 ?([①-⑤])/); if(m3)ex=C.indexOf(m3[1]);}
   if(ex==null||ex<0)return; n++; if(ex!==x.a)bad.push(`${f} ${set}${i+1} [${x.type}] 표시 ${C[x.a]} 해설 ${C[ex]} | ${e.slice(0,110)}`)})
 }}
console.log('대조',n,'의심',bad.length);console.log(bad.join('\n'))
