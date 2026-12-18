import React,{useState} from 'react';
import {start,Form,Table,useLoad,field,choices,date} from './common';

const nav=['Reportes','Gastos','Compras','Taller','Catálogos'];
const day=field('day','Fecha','date',null,true,date());

function Admin({api,role}){
  const [section,setSection]=useState(nav[0]);
  const [catalog,reload,error]=useLoad(api,'/catalogs');
  const allowed=role==='ADM'?nav:nav.slice(0,-1);
  return <><nav aria-label="Módulos">{allowed.map(n=><button key={n} aria-pressed={n===section} onClick={()=>setSection(n)}>{n}</button>)}</nav>
    {error?<p role="alert">{error}</p>:!catalog?<p>Cargando…</p>:section==='Reportes'?<Reports api={api} catalog={catalog}/>:section==='Gastos'?<Expenses api={api}/>:section==='Compras'?<Purchases api={api} catalog={catalog} role={role}/>:section==='Taller'?<Workshop api={api} catalog={catalog} role={role}/>:<Catalogs api={api} catalog={catalog} reload={reload}/>}</>;
}

function Reports({api,catalog}){
  const [query,setQuery]=useState('month='+date().slice(0,7));
  const [data,,error]=useLoad(api,'/dashboard?'+query);
  return <><Form title="Filtrar reporte" action="Consultar" fields={[field('month','Mes','month',null,true,date().slice(0,7)),field('vehicle','Vehículo','id',choices(catalog.vehicles),false)]} submit={b=>setQuery(String(new URLSearchParams(b)))}/>
    <section><h2>Resumen mensual</h2>{error&&<p role="alert">{error}</p>}<Table rows={data?[data]:[]} columns={[["fuel","Combustible CLP"],["liters","Litros"],["expenses","Viáticos y gastos CLP"],["purchases_global","Compras del mes (global)"],["orders_open","OT activas"],["orders_closed","OT cerradas"]]}/>
    <Form title="Exportar reporte filtrado" fields={[]} action="Descargar CSV" submit={async()=>{const url=URL.createObjectURL(await api('/report.csv?'+query));const link=document.createElement('a');link.href=url;link.download='ast-report.csv';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}}/></section></>;
}

function Expenses({api}){
  const [data,reload,error]=useLoad(api,'/expenses');
  return <><section><h2>Gastos registrados</h2>{error&&<p role="alert">{error}</p>}<Table rows={data??[]} columns={[["id","ID"],["kind","Tipo"],["reason","Motivo"],["amount","CLP"],["reference","Comprobante"],["status","Estado"],["decision","Motivo de decisión"]]}/></section>
    <Form title="Resolver gasto pendiente" fields={[field('id','Gasto','id',(data??[]).filter(e=>e.status==='pendiente').map(e=>[e.id,`#${e.id} · ${e.kind} · $${e.amount}`])),field('status','Decisión','select',[["aprobado","Aprobar"],["rechazado","Rechazar"]]),field('reason','Motivo (obligatorio al rechazar)','text',null,false)]} submit={({id,...b})=>api(`/expenses/${id}`,'PATCH',b)} onSuccess={reload}/></>;
}

function Purchases({api,catalog,role}){
  const [part,setPart]=useState(null),[count,setCount]=useState(1);
  const [history,reload,error]=useLoad(path=>part?api(path):Promise.resolve(null),`/parts/${part}/prices`);
  const options=choices(catalog.parts);
  return <><button onClick={()=>setCount(n=>Math.min(10,n+1))}>Agregar ítem</button>{count>1&&<button onClick={()=>setCount(n=>n-1)}>Quitar último ítem</button>}
    <Form title="Registrar compra" fields={[field('supplier','Proveedor','id',choices(catalog.suppliers)),day,field('reference','Referencia'),...Array.from({length:count},(_,i)=>[field(`part${i}`,`Repuesto ${i+1}`,'id',options),field(`quantity${i}`,`Cantidad ${i+1}`,'number'),field(`price${i}`,`Precio unitario ${i+1}`,'number')]).flat()]}
      submit={b=>api('/purchases','POST',{supplier:b.supplier,day:b.day,reference:b.reference,items:Array.from({length:count},(_,i)=>({part:b[`part${i}`],quantity:b[`quantity${i}`],price:b[`price${i}`]}))})} onSuccess={reload}/>
    <Form title="Historial de precios" fields={[field('part','Repuesto','id',options)]} action="Consultar" submit={b=>b.part===part?reload():setPart(b.part)}/>
    <section><h2>Histórico</h2>{error&&<p role="alert">{error}</p>}{history&&<p>Mínimo: {history.min??'—'} · Máximo: {history.max??'—'} · Promedio: {history.average??'—'}</p>}<Table rows={history?.records} columns={[["id","Ítem"],["day","Fecha"],["quantity","Cantidad"],["price","Precio real"]]}/></section>
    {role==='ADM'&&<Form title="Corregir precio real" fields={[field('id','Ítem','id',(history?.records??[]).map(r=>[r.id,`#${r.id} · $${r.price}`])),field('price','Nuevo precio CLP','number')]} submit={({id,...b})=>api(`/items/${id}/price`,'PATCH',b)} onSuccess={reload}/>}</>;
}

function Workshop({api,catalog,role}){
  const [orders,refreshOrders,ordersError]=useLoad(api,'/orders');
  const [filter,setFilter]=useState('');
  const [tasks,refreshTasks,tasksError]=useLoad(api,'/tasks'+filter);
  const active=choices((orders??[]).filter(o=>o.status!=='cerrada'));
  return <><Form title="Crear orden de trabajo" fields={[field('vehicle','Vehículo','id',choices(catalog.vehicles)),field('description','Descripción'),field('priority','Prioridad','select',['baja','media','alta'].map(s=>[s,s])),day]} submit={b=>api('/orders','POST',b)} onSuccess={refreshOrders}/>
    {role==='SUP'&&<><Form title="Asignar tarea y objetivo diario" fields={[field('id','Orden','id',active),field('assignee','Mecánico','id',choices(catalog.mechanics)),field('goal','Objetivo diario'),day]} submit={({id,...b})=>api(`/orders/${id}/tasks`,'POST',b)} onSuccess={refreshTasks}/><Form title="Cerrar orden" fields={[field('id','Orden','id',active)]} action="Cerrar OT" submit={b=>api(`/orders/${b.id}/close`,'POST')} onSuccess={refreshOrders}/></>}
    <section><h2>Órdenes</h2>{ordersError&&<p role="alert">{ordersError}</p>}<Table rows={orders??[]} columns={[["id","ID"],["description","Orden"],["priority","Prioridad"],["status","Estado"]]}/></section>
    <Form title="Filtrar tareas" fields={[field('status','Estado','select',['pendiente','en_curso','bloqueada','hecha'].map(s=>[s,s]),false),field('day','Fecha','date',null,false)]} action="Filtrar" submit={b=>setFilter('?'+new URLSearchParams(b))}/>
    <section><h2>Tareas</h2>{tasksError&&<p role="alert">{tasksError}</p>}<Table rows={tasks??[]} columns={[["description","Orden"],["day","Fecha"],["goal","Objetivo"],["assignee","Responsable (ID)"],["status","Estado"],["progress","Avance"]]}/></section></>;
}

function Catalogs({api,catalog,reload}){
  return Object.entries({vehicles:'Vehículos',suppliers:'Proveedores',parts:'Repuestos'}).map(([table,title])=><section key={table}><Form title={title} fields={[field('name','Nombre')]} submit={b=>api('/catalogs/'+table,'POST',b)} onSuccess={reload}/><Table rows={catalog[table]} columns={[["id","ID"],["name","Nombre"]]}/></section>);
}

start('AST Administración',['SUP','ADM'],Admin);
