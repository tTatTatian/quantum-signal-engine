import React,{useEffect,useState} from 'react';
type Outcome={status:string;probability?:number|null;conditional_on_fill?:boolean};
type RegistryOutcome=Outcome&{research_probability?:number|null;disagreement?:number;model_created_at?:string;reason?:string;model_probabilities?:Record<string,number>};
type RegistryEstimate={side:string;strategy:string;outcomes:Record<string,RegistryOutcome>};
type Plan={side:string;type:string;entry_zone:number[];stop:number;exit_targets:number[];ranking_reasons?:string[];predictive_outcomes?:Record<string,Outcome>};
type Snapshot={registry_research?:{status?:string;provider?:string;estimates?:RegistryEstimate[]};market:string;timeframe:string;status:string;signal:string;operational_authorized:boolean;reason?:string;as_of?:string;next_refresh_at?:string;snapshot_status?:string;buy?:Plan[];sell?:Plan[];master?:{scenario?:string;blocked_reasons?:string[]}};
export function ResearchPanel({market,frame,view}:{market:string;frame:string;view:string}){
 const [data,setData]=useState<Snapshot|null>(null);const [status,setStatus]=useState('LOADING');
 useEffect(()=>{let stopped=false;let active:AbortController|undefined;let timer:ReturnType<typeof setTimeout>|undefined;
 const base=(import.meta as unknown as {env:Record<string,string|undefined>}).env.VITE_API_BASE;
 setData(null);setStatus(base?'LOADING':'BACKEND_NOT_CONFIGURED');
 async function load(){active=new AbortController();const timeout=setTimeout(()=>active?.abort(),15000);
 try{const url=new URL(base!.replace(/\/$/,'')+'/research');url.searchParams.set('market',market);url.searchParams.set('timeframe',frame);
 const res=await fetch(url,{signal:active.signal,credentials:'omit'});if(!res.ok)throw Error('HTTP');const rows=await res.json();const p=rows?.[0];
 if(!Array.isArray(rows)||rows.length!==1||p?.market!==market||p?.timeframe!==frame||p.signal!=='WAIT'||p.operational_authorized!==false)throw Error('Invalid snapshot');
 if(!stopped){setData(p);setStatus(p.status);}
 }catch{if(!stopped){setData(null);setStatus('UNAVAILABLE');}}finally{clearTimeout(timeout);if(!stopped)timer=setTimeout(load,60000);}}
 if(base)void load();return()=>{stopped=true;active?.abort();clearTimeout(timer);};
 },[market,frame]);
 const p=data?.market===market&&data?.timeframe===frame?data:null;
 const stale=p?.snapshot_status==='STALE'||!!(p?.next_refresh_at&&Date.parse(p.next_refresh_at)<=Date.now());
 const percent=(v:unknown)=>typeof v==='number'&&Number.isFinite(v)&&v>=0&&v<=1?(v*100).toFixed(1)+'%':'Unavailable';
 const registry=(side:string,strategy:string)=>{
 const matches=(p?.registry_research?.estimates??[]).filter(e=>e.side===side&&e.strategy===strategy);
 if(matches.length!==1)return <p>Experimental AI models: unavailable</p>;
 return <section aria-label="Experimental AI estimates"><h5>Experimental AI estimates · {p?.registry_research?.provider??'Unknown provider'}</h5><p>Not validated for live signals.</p>
 {['ENTRY','TP1','TP2','TP3','STOP'].map(k=>{const o=matches[0].outcomes?.[k];const age=o?.model_created_at?Date.now()-Date.parse(o.model_created_at):NaN;
 const valid=!stale&&o?.status==='RESEARCH_ONLY'&&Number.isFinite(age)&&age>=0&&age<=7*86400000;
 return <div key={k}><p><strong>{k}</strong>: {valid?percent(o?.research_probability):'Unavailable'} {k!=='ENTRY'?'(conditional on entry fill)':''}</p>
 {valid&&<p>Model disagreement: {percent(o?.disagreement)} · Model date: {o?.model_created_at}</p>}
 {valid&&Object.entries(o?.model_probabilities??{}).map(([name,v])=><span key={name} style={{marginRight:12}}>{name}: {percent(v)}</span>)}
 {o?.reason&&<p>{o.reason}</p>}</div>})}</section>;
 };
 const price=(v:number)=>Number.isFinite(v)?String(v):'Unavailable';
 return <section className="research-panel"><h3>Persistent research · {market} · {frame}</h3><p role="status">{stale?'STALE — historical snapshot':p?.status??status} · Operational signal: WAIT</p>
 <p>Last calculation: {p?.as_of??'Unavailable'} · Next refresh: {p?.next_refresh_at??'Unavailable'}</p>
 {p?.reason&&<p>{p.reason}</p>}{p?.master&&<p>Combined scenario: {p.master.scenario??'WAIT'} · {p.master.blocked_reasons?.join(' / ')}</p>}
 {['BUY','SELL'].map(side=><section key={side}><h4>{side} research</h4>{(Array.isArray(side==='BUY'?p?.buy:p?.sell)?(side==='BUY'?p?.buy:p?.sell)??[]:[]).filter(x=>view!=='Smart Pivot'||['PIVOT','EXTREME_PIVOT'].includes(x.type)).map((x,i)=><details key={x.type+i}><summary>{x.type} · {x.ranking_reasons?.length?'Blocked':'Research only'}</summary><p>Entry: {x.entry_zone?.map(price).join(' – ')} · Stop: {price(x.stop)}</p><p>Targets: {x.exit_targets?.map(price).join(' / ')}</p><p>{x.ranking_reasons?.join(' / ')}</p>{Object.entries(x.predictive_outcomes??{}).map(([k,o])=><p key={k}>{k}: {!stale&&typeof o.probability==='number'&&Number.isFinite(o.probability)&&o.probability>=0&&o.probability<=1?(o.probability*100).toFixed(1)+'% research estimate':'Unavailable'} {o.conditional_on_fill?'(conditional on entry fill)':''}</p>)}{registry(side,x.type)}</details>)}{!(side==='BUY'?p?.buy:p?.sell)?.length&&<p>No stored plans.</p>}</section>)}</section>;
}
