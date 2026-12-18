import React, {useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';

export const date = () => new Date().toISOString().slice(0,10);
export const choices = rows => rows.map(r=>[r.id,r.name ?? r.email ?? r.description]);
export const field = (name,label,type='text',options=null,required=true,value=undefined) => ({name,label,type,options,required,value});

export function Form({title,fields,submit,action='Guardar',onSuccess=()=>{}}){
  const [message, setMessage]=useState(''), [busy,setBusy]=useState(false);
  async function send(e){
    e.preventDefault(); const form=e.currentTarget, raw=new FormData(form), data={};
    for(const f of fields){const v=raw.get(f.name); if(v!=='') data[f.name]=f.type==='number'||f.type==='id'?Number(v):v;}
    setBusy(true);setMessage('');
    try{await submit(data); await onSuccess();setMessage('Operación realizada.');}catch(err){setMessage(err.message);}finally{setBusy(false);}
  }
  return <form onSubmit={send}><h2>{title}</h2><div className="fields">{fields.map(f=><label key={f.name}>{f.label}{f.options?<select name={f.name} required={f.required} defaultValue={f.value??''}><option value="">Seleccionar</option>{f.options.map(([id,name])=><option key={id} value={id}>{name}</option>)}</select>:<input name={f.name} required={f.required} type={f.type} step={f.type==='number'?'any':undefined} defaultValue={f.value}/>}</label>)}</div><button disabled={busy}>{action}</button> <span role="status">{message}</span></form>;
}

export function Table({rows=[],columns}){
  return <div className="scroll"><table><thead><tr>{columns.map(([k,v])=><th key={k}>{v}</th>)}</tr></thead><tbody>{rows.map((r,i)=><tr key={r.id??i}>{columns.map(([k])=><td key={k}>{r[k]??'—'}</td>)}</tr>)}</tbody></table>{!rows.length&&<p>Sin resultados.</p>}</div>;
}

export function useLoad(api,path){
  const [data,setData]=useState(null),[error,setError]=useState('');
  const reload=()=>api(path).then(d=>{setData(d);setError('');}).catch(e=>setError(e.message));
  useEffect(()=>{reload();},[path]);
  return [data,reload,error];
}

export function start(title,allowed,Screen){
  function App(){
    const [session,setSession]=useState(null);
    async function api(path,method='GET',body){
      const r=await fetch('/api'+path,{method,headers:{...(body?{'Content-Type':'application/json'}:{}),...(session?{Authorization:'Bearer '+session.token}:{})},body:body?JSON.stringify(body):undefined});
      if(r.status===401&&session)setSession(null);
      if(!r.ok){const d=await r.json().catch(()=>({}));throw new Error(Array.isArray(d.detail)?d.detail.map(i=>`${i.loc.at(-1)}: ${i.msg}`).join(' • '):d.detail||'No se pudo completar la solicitud');}
      return r.headers.get('Content-Type')?.includes('text/csv')?r.blob():r.json();
    }
    return <><header><strong>{title}</strong>{session&&<><span>{session.user.email}</span><button onClick={()=>setSession(null)}>Cerrar sesión</button></>}</header><main>{session?<Screen api={api} role={session.user.role}/>:<Form title="Iniciar sesión" action="Entrar" fields={[field('email','Correo','email'),field('password','Contraseña','password')]} submit={async body=>{const s=await api('/login','POST',body);if(!allowed.includes(s.user.role))throw new Error('Usa la aplicación correspondiente a tu rol');setSession(s);}}/>}</main></>;
  }
  createRoot(document.getElementById('root')).render(<App/>);
  if('serviceWorker' in navigator&&import.meta.env.PROD) navigator.serviceWorker.register(import.meta.env.BASE_URL+'sw.js').catch(console.error);
}
