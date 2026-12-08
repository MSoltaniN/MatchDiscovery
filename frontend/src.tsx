import React,{useState,useEffect} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
type Result={id:number;summary:string;source_url:string;evidence:string;review_status:string;note:string};
async function api(path:string,body?:unknown){
 const r=await fetch('/api/'+path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
 if(!r.ok) throw Error('HTTP '+r.status);
 return r.json();
}
function App(){
 const [items,setItems]=useState<Result[]>([]),[url,setUrl]=useState(''),[terms,setTerms]=useState(''),[allowed,setAllowed]=useState(false),[status,setStatus]=useState(''),[busy,setBusy]=useState(false),[analysis,setAnalysis]=useState<Record<number,string>>({});
 const [filter,setFilter]=useState('all'),[query,setQuery]=useState('');
 async function load(){setItems(await api('results'))}
 useEffect(()=>{load().catch(e=>setStatus(String(e)))},[]);
 async function run(action:()=>Promise<void>){setBusy(true);setStatus('');try{await action()}catch(e){setStatus(String(e))}finally{setBusy(false)}}
 return <main><h1>MatchDiscovery</h1><p>نسخه آزمایشی شخصی — کشف اجتماعات</p><form onSubmit={e=>{e.preventDefault();run(async()=>{const r=await api('discover/communities',{feed_url:url,keywords:terms.split(',').map(x=>x.trim()).filter(Boolean),authorized_community_directory:allowed});await load();setStatus('نتایج جدید: '+r.added)})}}>
 <label>آدرس RSS مجاز<input type="url" required value={url} onChange={e=>setUrl(e.target.value)}/></label><label>کلمات جست‌وجو (با کاما جدا کنید)<input value={terms} onChange={e=>setTerms(e.target.value)}/></label><label><input type="checkbox" checked={allowed} onChange={e=>setAllowed(e.target.checked)}/> منبع مجاز معرفی اجتماعات است، نه نوشته‌های شخصی</label><button disabled={!allowed||busy}>جست‌وجو</button></form>
 <button disabled={busy} onClick={()=>run(async()=>{await api('model/test',{});setStatus('ارتباط مدل برقرار است')})}>تست مدل</button><p role="status">{status}</p><a href='/api/export.xlsx'>دریافت اکسل</a><label>جست‌وجو در نتایج<input value={query} onChange={e=>setQuery(e.target.value)}/></label><select value={filter} onChange={e=>setFilter(e.target.value)}>{['all','new','reviewed','saved','archived'].map(s=><option key={s}>{s}</option>)}</select><h2>نتایج ({items.length})</h2>{items.filter(i=>(filter==='all'||i.review_status===filter)&&i.summary.includes(query)).map(i=><article key={i.id}><h3>{i.summary}</h3><a href={i.source_url} target="_blank" rel="noreferrer">منبع</a><p>{i.evidence}</p><button disabled={busy} onClick={()=>run(async()=>{const a=await api('results/'+i.id+'/analysis',{topic:terms});setAnalysis(prev=>({...prev,[i.id]:a.description+' — '+a.relevance_reason}))})}>تحلیل عنوان با مدل</button><p>{analysis[i.id]}</p><form onSubmit={e=>{e.preventDefault();const data=new FormData(e.currentTarget);run(async()=>{await api('results/'+i.id+'/review',{review_status:data.get('status'),note:data.get('note')});await load()})}}><select name='status' defaultValue={i.review_status}>{['new','reviewed','saved','archived'].map(s=><option key={s}>{s}</option>)}</select><input name='note' defaultValue={i.note} placeholder='یادداشت شخصی'/><button disabled={busy}>ذخیره</button></form><button disabled={busy} onClick={()=>{if(confirm('نتیجه حذف شود؟'))run(async()=>{const r=await fetch('/api/results/'+i.id,{method:'DELETE'});if(!r.ok)throw Error('HTTP '+r.status);await load()})}}>حذف</button></article>)}</main>
}
createRoot(document.getElementById('root')!).render(<App/>);
