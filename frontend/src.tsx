import React,{useState,useEffect} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
type Result={id:number;summary:string;source_url:string;evidence:string};
async function api(path:string,body?:unknown){
 const r=await fetch('/api/'+path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
 if(!r.ok) throw Error('HTTP '+r.status);
 return r.json();
}
function App(){
 const [items,setItems]=useState<Result[]>([]),[url,setUrl]=useState(''),[terms,setTerms]=useState(''),[allowed,setAllowed]=useState(false),[status,setStatus]=useState(''),[busy,setBusy]=useState(false),[analysis,setAnalysis]=useState<Record<number,string>>({});
 async function load(){setItems(await api('results'))}
 useEffect(()=>{load().catch(e=>setStatus(String(e)))},[]);
 async function run(action:()=>Promise<void>){setBusy(true);setStatus('');try{await action()}catch(e){setStatus(String(e))}finally{setBusy(false)}}
 return <main><h1>MatchDiscovery</h1><p>نسخه آزمایشی شخصی — کشف اجتماعات</p><form onSubmit={e=>{e.preventDefault();run(async()=>{const r=await api('discover/communities',{feed_url:url,keywords:terms.split(',').map(x=>x.trim()).filter(Boolean),authorized_community_directory:allowed});await load();setStatus('نتایج جدید: '+r.added)})}}>
 <label>آدرس RSS مجاز<input type="url" required value={url} onChange={e=>setUrl(e.target.value)}/></label><label>کلمات جست‌وجو (با کاما جدا کنید)<input value={terms} onChange={e=>setTerms(e.target.value)}/></label><label><input type="checkbox" checked={allowed} onChange={e=>setAllowed(e.target.checked)}/> منبع مجاز معرفی اجتماعات است، نه نوشته‌های شخصی</label><button disabled={!allowed||busy}>جست‌وجو</button></form>
 <button disabled={busy} onClick={()=>run(async()=>{await api('model/test',{});setStatus('ارتباط مدل برقرار است')})}>تست مدل</button><p role="status">{status}</p><h2>نتایج ({items.length})</h2>{items.map(i=><article key={i.id}><h3>{i.summary}</h3><a href={i.source_url} target="_blank" rel="noreferrer">منبع</a><p>{i.evidence}</p><button disabled={busy} onClick={()=>run(async()=>{const a=await api('results/'+i.id+'/analysis',{topic:terms});setAnalysis(prev=>({...prev,[i.id]:a.description+' — '+a.relevance_reason}))})}>تحلیل عنوان با مدل</button><p>{analysis[i.id]}</p></article>)}</main>
}
createRoot(document.getElementById('root')!).render(<App/>);
