import React,{useState,useEffect} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
type Result={kind:string;id:number;summary:string;source_url:string;evidence:string;review_status:string;note:string};
async function api(path:string,body?:unknown){
 const r=await fetch('/api/'+path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
 if(!r.ok) throw Error((await r.json().catch(()=>({}))).detail || 'HTTP '+r.status);
 return r.json();
}
const emptyProfile={goal:'',criteria:'',age:'',lang:'',geo:''};
const profileCacheKey='matchdiscovery.profile.v1';
function readDraft(){try{const raw=localStorage.getItem(profileCacheKey);return raw?{...emptyProfile,...JSON.parse(raw)}:null}catch{return null}}
function App(){
 const [profile,setProfile]=useState(()=>readDraft()||emptyProfile);
 function updateProfile(next:typeof emptyProfile){setProfile(next);try{localStorage.setItem(profileCacheKey,JSON.stringify(next))}catch{setStatus('ذخیره محلی مرورگر ممکن نیست')}}
 const [items,setItems]=useState<Result[]>([]),[terms,setTerms]=useState(''),[status,setStatus]=useState(''),[busy,setBusy]=useState(false),[analysis,setAnalysis]=useState<Record<number,string>>({});
 const [filter,setFilter]=useState('all'),[query,setQuery]=useState('');
 async function load(){setItems(await api('results'))}
 useEffect(()=>{load().catch(e=>setStatus(String(e)));api('profile').then(remote=>{if(!readDraft())updateProfile(remote)}).catch(()=>setStatus('ارتباط با بک‌اند برقرار نیست؛ پیش‌نویس محلی حفظ می‌شود'))},[]);
 async function run(action:()=>Promise<void>){setBusy(true);setStatus('');try{await action()}catch(e){setStatus(String(e))}finally{setBusy(false)}}
 return <main><h1>MatchDiscovery</h1><p>نسخه آزمایشی شخصی — کشف اجتماعات</p><form onSubmit={e=>{e.preventDefault();run(async()=>{await api('profile',profile);setStatus('پروفایل در بک‌اند ذخیره شد')})}}><h2>پروفایل جست‌وجو</h2>{Object.entries({goal:'هدف',criteria:'معیارهای فکری و موضوعی',age:'سن ترجیحی',lang:'زبان',geo:'محدوده جغرافیایی'}).map(([k,label])=><label key={k}>{label}<textarea value={profile[k as keyof typeof profile]} onChange={e=>updateProfile({...profile,[k]:e.target.value})}/></label>)}<button disabled={busy}>ذخیره پروفایل</button><button type='button' disabled={busy||!profile.goal.trim()} onClick={()=>run(async()=>{await api('profile',profile);const r=await api('discover/profile',{});await load();setStatus('منابع یافت شده: '+r.found+'؛ جدید: '+r.added)})}>جست‌وجوی هوشمند با پروفایل</button><p>جست‌وجوی فعلی در سطح اجتماعات عمومی است؛ سن برای فرصت‌های داوطلبانه آینده ذخیره می‌شود.</p></form><details><summary>جست‌وجوی دستی (اختیاری)</summary><form onSubmit={e=>{e.preventDefault();run(async()=>{const r=await api('discover/web',{topic:terms});await load();setStatus('نتایج جدید: '+r.added)})}}>
 <label>موضوع جست‌وجوی اجتماعات عمومی<input required minLength={3} maxLength={500} value={terms} onChange={e=>setTerms(e.target.value)}/></label><p>جست‌وجوی وب با گوگل؛ نتایج اولیه نیازمند بررسی هستند.</p><button disabled={terms.trim().length<3||busy}>جست‌وجو</button></form></details>
 <button disabled={busy} onClick={()=>run(async()=>{await api('model/test',{});setStatus('ارتباط مدل برقرار است')})}>تست مدل</button><p role="status">{status}</p><a href='/api/export.xlsx'>دریافت اکسل</a><label>جست‌وجو در نتایج<input value={query} onChange={e=>setQuery(e.target.value)}/></label><select value={filter} onChange={e=>setFilter(e.target.value)}>{['all','new','reviewed','saved','archived'].map(s=><option key={s}>{s}</option>)}</select><h2>نتایج ({items.length})</h2>{items.filter(i=>(filter==='all'||i.review_status===filter)&&i.summary.includes(query)).map(i=><article key={i.id}><h3>{i.summary}</h3><a href={i.source_url} target="_blank" rel="noreferrer">منبع</a><p>{i.evidence}</p><button disabled={busy||i.kind!=='community'} onClick={()=>run(async()=>{const a=await api('results/'+i.id+'/analysis',{topic:terms});setAnalysis(prev=>({...prev,[i.id]:a.description+' — '+a.relevance_reason}))})}>تحلیل عنوان با مدل</button><p>{analysis[i.id]}</p><form onSubmit={e=>{e.preventDefault();const data=new FormData(e.currentTarget);run(async()=>{await api('results/'+i.id+'/review',{review_status:data.get('status'),note:data.get('note')});await load()})}}><select name='status' defaultValue={i.review_status}>{['new','reviewed','saved','archived'].map(s=><option key={s}>{s}</option>)}</select><input name='note' defaultValue={i.note} placeholder='یادداشت شخصی'/><button disabled={busy}>ذخیره</button></form><button disabled={busy} onClick={()=>{if(confirm('نتیجه حذف شود؟'))run(async()=>{const r=await fetch('/api/results/'+i.id,{method:'DELETE'});if(!r.ok)throw Error('HTTP '+r.status);await load()})}}>حذف</button></article>)}</main>
}
createRoot(document.getElementById('root')!).render(<App/>);
