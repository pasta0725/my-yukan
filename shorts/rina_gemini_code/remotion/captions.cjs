// 字幕の改行と字の大きさを、いつものひな形（shorts/_template/short.html）の決まりで決めて src/captions.json に書き、wrap_rules.js で確かめる
const {chromium}=require('playwright');const path=require('path'),fs=require('fs');const T=path.resolve(__dirname,'../../_template');const {check}=require(T+'/wrap_rules');
// 手で直した所：文の途中で意味が切れる改行と、長い社名（字が44pxまで小さくなる）
const FIX={'中に入り込みました':['中に入り込みました'],'何者かに盗み出されました':['何者かに','盗み出されました'],'アルファベットの':['アルファベットの']};
const SPLIT={'親会社アルファベットの株は':[['親会社',0],['アルファベットの',0.55],['株は',1.75]]};
(async()=>{const plan=require('./src/plan.json');plan.tel=plan.tel.flatMap(t=>SPLIT[t.text]?SPLIT[t.text].map(([x,d])=>({...t,text:x,start:t.start+d})):[t]);const b=await chromium.launch();const p=await b.newPage();
 const html=fs.readFileSync(T+'/short.html','utf8').replace(/<script src="[^"]*"><\/script>/g,'').replace('<script>','<script>window.PLAN={lines:[],tel:[]};</script><script>');
 await p.setContent(html);await p.evaluate(()=>document.fonts.ready);let bad=0;const out=[];
 for(const t of plan.tel){let sc=plan.lines[0].scene;for(const l of plan.lines)if(l.start<=t.start+0.01)sc=l.scene;
  const kind=sc==='open'?'telop':['hook','verdict'].includes(sc)?'caption':'bubble';
  const o=await p.evaluate(([k,s])=>{if(k!=='telop')return LAYOUT[k](s);s=s.replace(/[、。]$/,'');const L=wrapJa(s,150,860,2);return{lines:L,size:fitSize(L,150,860)}},[kind,t.text]);
  if(FIX[t.text]){const w=kind==='telop'?860:470;o.lines=FIX[t.text];o.size=await p.evaluate(([L,z,w])=>fitSize(L,z,w),[o.lines,kind==='telop'?150:74,w]);}
  const r=check(o.lines,{maxLines:kind==='bubble'?3:2,size:o.size,base:{bubble:74,telop:150,caption:66}[kind],minRatio:kind==='telop'?0.6:0.7});
  if(r.length){bad++;console.log('BREAK',sc,o.lines.join('／'),r.join('; '))}
  out.push({start:t.start,scene:sc,kind,text:o.lines.join(''),lines:o.lines,size:o.size});}
 fs.writeFileSync(__dirname+'/src/captions.json',JSON.stringify(out));console.log(out.length+'個の字幕、違反 '+bad);await b.close();})();
