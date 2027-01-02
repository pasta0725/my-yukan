// 引用動画（2027-01-02 ぱすたの依頼で追加）。コマは tools/quote_clip.py が作る。決まりは tools/shorts_rules.md「引用動画」。
// 使い方：short.html の <head> 側で vid/quotes.js とこのファイルを読み、render の中で場面を描く前に await Quote.ready(鍵, 場面の中の秒)、
// 場面の中で Quote.card(g, 鍵, x, y, 幅, 高さ, 角の丸み)。枠（青い線）と「引用：…」の札は card が必ず付ける。画面いっぱいは Quote.full。
window.Quote=(()=>{
  const Q=window.QUOTES||{fps:24,credit:'',n:{}},cache={},now={};
  const load=(key,k)=>{const id=key+'/'+k;return cache[id]||(cache[id]=new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src='vid/'+key+'/'+String(k+1).padStart(4,'0')+'.jpg';}));};
  async function ready(key,u){const n=Q.n[key]||0;if(!n)return null;const k=Math.max(0,Math.min(n-1,Math.floor(u*Q.fps+1e-6)));
    now[key]=await load(key,k);for(const id of Object.keys(cache))if(id.startsWith(key+'/')&&Math.abs(+id.split('/')[1]-k)>3)delete cache[id];return now[key];}
  function cover(g,key,x,y,w,h){const i=now[key];if(!i){g.fillStyle='#141A2B';g.fillRect(x,y,w,h);return;}
    const s=Math.max(w/i.width,h/i.height),sw=w/s,sh=h/s;g.drawImage(i,(i.width-sw)/2,(i.height-sh)/2,sw,sh,x,y,w,h);}
  function badge(g,right,y,size=26){const s=Q.credit;g.save();g.font=`800 ${size}px "Noto Sans CJK JP",sans-serif`;g.textAlign='right';g.textBaseline='middle';const w=g.measureText(s).width;
    g.fillStyle='rgba(20,26,43,0.78)';g.beginPath();g.roundRect(right-w-size*1.1,y-size*0.85,w+size*1.1,size*1.7,size*0.4);g.fill();g.fillStyle='#FFFFFF';g.fillText(s,right-size*0.55,y+1);g.restore();}
  function card(g,key,x,y,w,h,r=28,credit=true){g.save();g.beginPath();g.roundRect(x,y,w,h,r);g.clip();cover(g,key,x,y,w,h);g.restore();
    g.save();g.strokeStyle='#458FDE';g.lineWidth=8;g.beginPath();g.roundRect(x,y,w,h,r);g.stroke();g.restore();if(credit)badge(g,x+w-16,y+h-38);}
  function full(g,key,W,H,dim=0){cover(g,key,0,0,W,H);if(dim){g.fillStyle=`rgba(11,18,34,${dim})`;g.fillRect(0,0,W,H);}badge(g,1010,322,28);}
  return {ready,card,full,badge,credit:Q.credit};
})();
