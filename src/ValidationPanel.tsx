import React,{useEffect,useState} from 'react';
type Fold={train:number[];validation:number[];test:number[];config:string;validation_score:number|null;test_score:number|null;counts:number[]};
type Report={market:string;timeframe:string;side:string;entry_strategy:string;paired_samples:number;excluded_overlap:number;folds:Fold[];stability?:{status:string;folds:number;median_test?:number;median_degradation?:number;positive_test_fraction?:number;degradation_flag?:boolean}};
type Data={market:string;timeframe:string;status:string;provider?:string;reports:Report[]};
export function ValidationPanel({market,frame}:{market:string;frame:string}){
 const [data,setData]=useState<Data|null>(null);const [status,setStatus]=useState('LOADING');
 useEffect(()=>{const controller=new AbortController();setData(null);const base=(import.meta as unknown as {env:Record<string,string|undefined>}).env.VITE_API_BASE;
 if(!base){setStatus('BACKEND_NOT_CONFIGURED');return ()=>controller.abort();}
 setStatus('LOADING');const timer=setTimeout(()=>controller.abort(),15000);
 async function load(){try{const url=new URL(base!.replace(/\/$/,'')+'/validation');url.searchParams.set('market',market);url.searchParams.set('timeframe',frame);
 const res=await fetch(url,{signal:controller.signal,credentials:'omit'});if(!res.ok)throw Error('HTTP');const d=await res.json();
 if(d.market!==market||d.timeframe!==frame||d.signal!=='WAIT'||d.promotion_allowed!==false||!Array.isArray(d.reports))throw Error('Invalid scope');
 if(!controller.signal.aborted){setData(d);setStatus(d.status);}
 }catch{setStatus('UNAVAILABLE');}finally{clearTimeout(timer);}}void load();return()=>{controller.abort();clearTimeout(timer)}},[market,frame]);
 const fmt=(v:unknown)=>typeof v==='number'&&Number.isFinite(v)?v.toFixed(3):'Unavailable';
 const reports=data?.market===market&&data?.timeframe===frame?data.reports.filter(r=>r.market===market&&r.timeframe===frame):[];
 return <section><h3>Walk-forward reliability · {market} · {frame}</h3><p role="status">{status} · WAIT · Provider: {data?.provider??'Unavailable'}</p><p>Offline exit-policy research. Report freshness and predictive accuracy are not independently verified. Scores are risk-adjusted net R metrics, not probabilities.</p>
 {!reports.length&&<p>No scoped validation evidence available.</p>}
 {reports.map((r,i)=><details key={r.side+r.entry_strategy+i}><summary>{r.side} · {r.entry_strategy} · {r.folds?.length??0} folds</summary><p>Paired samples: {r.paired_samples} · Excluded overlap: {r.excluded_overlap}</p><p>Stability: {r.stability?.status??'Unavailable'} · Median test: {fmt(r.stability?.median_test)} · Median degradation: {fmt(r.stability?.median_degradation)}</p><p>Degradation warning: {r.stability?.status==='RESEARCH_ONLY'?(r.stability.degradation_flag?'Detected':'Not detected'):'Insufficient evidence'}</p>
 {(r.folds??[]).map((f,j)=><section key={j}><h5>Fold {j+1} · {f.config}</h5><p>Train {f.train?.join('–')} · Validation {f.validation?.join('–')} · Test {f.test?.join('–')}</p><p>Samples: {f.counts?.join(' / ')} · Validation score: {fmt(f.validation_score)} · Unseen test score: {fmt(f.test_score)}</p></section>)}</details>)}</section>
}
