// Count paragraphs the speech chunker splits mid-sentence, per work and chapter.
// node tools/scorecard/seams.js <readings-root> <amenti-voice.js> > seams.json
const fs=require('fs'),[R,AV]=process.argv.slice(2);const src=fs.readFileSync(AV,'utf8');
function grab(name){const i=src.indexOf('function '+name);let d=0,j=src.indexOf('{',i);for(let k=j;k<src.length;k++){if(src[k]=='{')d++;else if(src[k]=='}'){d--;if(!d)return src.slice(i,k+1)}}}
eval(grab('splitSentences'));eval(grab('hardSplit'));const restFor=()=>0,RATE_SLOW=1,RATE_FAST=1;eval(grab('chunkText'));
const ABB=/\b(Mr|Mrs|Dr|St|Messrs|Mme|Mlle|M)\.$/;const out={};
for(const w of fs.readdirSync(R)){if(!fs.existsSync(`${R}/${w}/ep01.json`))continue;out[w]={};
 for(const f of fs.readdirSync(`${R}/${w}`).filter(f=>/^ep\d+\.json$/.test(f))){const n=+f.match(/\d+/)[0];
  for(const q of JSON.parse(fs.readFileSync(`${R}/${w}/${f}`)).cues){if(q.audio||!q.text)continue;
   const ch=chunkText(q.text.replace(/\s*\n+\s*/g,' '),320);if(ch.length<2)continue;
   if(ch.slice(0,-1).some(c=>{const p=c.text.trim();return !/[.!?]['"”’)]*$/.test(p)||ABB.test(p)}))(out[w][n]=out[w][n]||[]).push(q.n);}}}
process.stdout.write(JSON.stringify(out));
