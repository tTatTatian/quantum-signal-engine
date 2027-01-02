import React,{useState,useRef} from 'react';
export type Candle={start:string;end:string;open:number;high:number;low:number;close:number};
export type Level={price:number;label:string;color:string};
export type Zone={low:number;high:number;label:string;color:string;forecast?:boolean};
export type Marker={timestamp:string;price:number;side:string;event:string};
export function CandleChart({candles,levels=[],zones=[],markers=[]}:{candles:Candle[];levels?:Level[];zones?:Zone[];markers?:Marker[]}){
 const [count,setCount]=useState(60);const [offset,setOffset]=useState(0);const [cursor,setCursor]=useState<number|null>(null);
 const drag=useRef<{x:number;offset:number}|null>(null);
 const valid=candles.every((c,i)=>[c.open,c.high,c.low,c.close].every(x=>Number.isFinite(x)&&x>0)&&c.high>=Math.max(c.open,c.close)&&c.low<=Math.min(c.open,c.close)&&Number.isFinite(Date.parse(c.start))&&Date.parse(c.end)>Date.parse(c.start)&&(!i||Date.parse(c.start)>=Date.parse(candles[i-1].end)));
 if(!valid||!candles.length)return <div className="chartempty" role="status">No verified candles available.</div>;
 const end=Math.max(1,candles.length-Math.min(offset,candles.length-1)),rows=candles.slice(Math.max(0,end-count),end);
 const low=Math.min(...rows.map(c=>c.low)),high=Math.max(...rows.map(c=>c.high)),pad=Math.max((high-low)*.06,high*.0001),lo=low-pad,hi=high+pad;
 const y=(p:number)=>12+250*(hi-p)/(hi-lo),step=280/rows.length;
 const selected=cursor===null?null:rows[Math.min(cursor,rows.length-1)];
 return <section><div className="viewbar"><button onClick={()=>setCount(n=>Math.max(10,n-10))}>Zoom +</button><button onClick={()=>setCount(n=>Math.min(300,n+10))}>Zoom −</button><button onClick={()=>setOffset(n=>Math.min(candles.length-1,n+10))}>Earlier</button><button onClick={()=>setOffset(n=>Math.max(0,n-10))}>Later</button><button onClick={()=>{setOffset(0);setCursor(null)}}>Latest</button></div>
 <svg viewBox="0 0 360 290" width="100%" role="img" aria-label="Candlestick price chart" style={{touchAction:'pan-y'}} onPointerDown={e=>{drag.current={x:e.clientX,offset};e.currentTarget.setPointerCapture(e.pointerId)}} onPointerUp={()=>{drag.current=null}} onPointerCancel={()=>{drag.current=null}} onPointerMove={e=>{if(drag.current){const delta=Math.round((e.clientX-drag.current.x)/e.currentTarget.getBoundingClientRect().width*rows.length);setOffset(Math.max(0,Math.min(candles.length-1,drag.current.offset+delta)));return;}const b=e.currentTarget.getBoundingClientRect();setCursor(Math.max(0,Math.min(rows.length-1,Math.floor((e.clientX-b.left)/b.width*360/step))))}} onPointerLeave={()=>setCursor(null)}>
 {Array.from({length:6},(_,i)=>{const p=hi-(hi-lo)*i/5;return <g key={i}><line x1="0" x2="280" y1={y(p)} y2={y(p)} stroke="#444" strokeDasharray="3 4"/><text x="284" y={y(p)+3} fill="#bbb" fontSize="9">{p.toPrecision(6)}</text></g>})}
 {zones.filter(z=>Number.isFinite(z.low)&&Number.isFinite(z.high)&&z.low<=z.high&&z.high>=lo&&z.low<=hi).map((z,i)=>{const top=y(Math.min(hi,z.high)),bottom=y(Math.max(lo,z.low)),x=z.forecast?196:0;return <g key={i}><rect x={x} y={top} width={280-x} height={Math.max(1,bottom-top)} fill={z.color} fillOpacity={.13} stroke={z.color} strokeOpacity={.7} strokeDasharray={z.forecast?"3 3":undefined}/><text x={x+3} y={Math.min(258,Math.max(21,top+10))} fontSize="8" fill={z.color}>{z.label}</text></g>})}
 {rows.map((c,i)=>{const x=(i+.5)*step,color=c.close>=c.open?'#26a69a':'#ef5350';return <g key={c.start}><line x1={x} x2={x} y1={y(c.high)} y2={y(c.low)} stroke={color}/><rect x={x-step*.32} y={Math.min(y(c.open),y(c.close))} width={step*.64} height={Math.max(1,Math.abs(y(c.open)-y(c.close)))} fill={color}/></g>})}
 {levels.filter(l=>Number.isFinite(l.price)&&l.price>=lo&&l.price<=hi).map((l,i)=><g key={i}><line x1="0" x2="280" y1={y(l.price)} y2={y(l.price)} stroke={l.color} strokeDasharray="4 3"/><text x="4" y={y(l.price)-3} fontSize="9" fill={l.color}>{l.label}</text></g>)}
 {markers.map((m,i)=>{const index=rows.findIndex(c=>Date.parse(c.end)===Date.parse(m.timestamp));if(index<0||!Number.isFinite(m.price)||m.price<lo||m.price>hi)return null;const x=(index+.5)*step,py=y(m.price),color=m.side==='BUY'?'#26a69a':'#ef5350';return <g key={i}><title>{m.timestamp} · {m.side} pivot {m.event}</title>{m.event==='CREATED'?<path d={m.side==='BUY'?`M${x} ${py-5} l-4 8 h8 Z`:`M${x} ${py+5} l-4 -8 h8 Z`} fill={color}/>:<circle cx={x} cy={py} r="3" fill="none" stroke={color}/>}</g>})}
 {selected&&cursor!==null&&<line x1={(Math.min(cursor,rows.length-1)+.5)*step} x2={(Math.min(cursor,rows.length-1)+.5)*step} y1="12" y2="262" stroke="#aaa" strokeDasharray="3 3"/>}
 <text x="0" y="280" fontSize="9" fill="#bbb">{rows[0].start.slice(0,10)}</text><text x="220" y="280" fontSize="9" fill="#bbb">{rows[rows.length-1].start.slice(0,10)}</text></svg>
 {selected&&<p>{selected.start} · O {selected.open} H {selected.high} L {selected.low} C {selected.close}</p>}</section>
}
