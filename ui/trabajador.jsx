import React,{useState} from 'react';
import {start,Form,Table,useLoad,field,choices,date} from './common';

function Worker({api,role}){
  const [catalog,,error]=useLoad(api,'/catalogs');
  return error?<p role="alert">{error}</p>:!catalog?<p>Cargando…</p>:role==='CHO'?<Driver api={api} catalog={catalog}/>:<Mechanic api={api} catalog={catalog}/>;
}

function Driver({api,catalog}){
  const [filter,setFilter]=useState('');
  const [fuel,refreshFuel,fuelError]=useLoad(api,'/fuel'+filter);
  const [expenses,refreshExpenses,expenseError]=useLoad(api,'/expenses');
  const vehicles=choices(catalog.vehicles), vehicle=field('vehicle','Vehículo','id',vehicles);
  const day=field('day','Fecha','date',null,true,date());
  const ref=field('reference','Folio o referencia del comprobante');
  return <>
    <Form title="Registrar carga de combustible" fields={[vehicle,day,field('liters','Litros','number'),field('total','Total CLP','number'),field('odometer','Odómetro','number'),ref]} submit={b=>api('/fuel','POST',b)} onSuccess={refreshFuel}/>
    <Form title="Filtrar mis cargas" action="Filtrar" fields={[{...vehicle,required:false},field('month','Mes','month',null,false)]} submit={b=>setFilter('?'+new URLSearchParams(b))}/>
    <section><h2>Mis cargas</h2>{fuelError&&<p role="alert">{fuelError}</p>}<p>{fuel?.liters??0} L · ${fuel?.total??0} CLP</p><Table rows={fuel?.records} columns={[["day","Fecha"],["liters","Litros"],["total","CLP"],["price","$/L"],["reference","Comprobante"]]}/></section>
    <Form title="Registrar viático o gasto" fields={[{...vehicle,required:false},day,field('kind','Tipo'),field('amount','Monto CLP','number'),field('reason','Motivo'),ref]} submit={b=>api('/expenses','POST',b)} onSuccess={refreshExpenses}/>
    <section><h2>Mis gastos</h2>{expenseError&&<p role="alert">{expenseError}</p>}<Table rows={expenses??[]} columns={[["day","Fecha"],["kind","Tipo"],["amount","Monto"],["reference","Comprobante"],["status","Estado"],["decision","Motivo de decisión"]]}/></section>
  </>;
}

function Mechanic({api,catalog}){
  const [tasks,refresh,error]=useLoad(api,'/tasks');
  return <><section><h2>Mis tareas y objetivos diarios</h2>{error&&<p role="alert">{error}</p>}<Table rows={tasks??[]} columns={[["day","Fecha objetivo"],["description","Orden"],["goal","Objetivo"],["status","Estado"],["progress","Avance"]]}/></section>
    {(tasks??[]).filter(t=>t.status!=='hecha').map(t=><Form key={t.id} title={`Actualizar #${t.id}: ${t.goal}`} fields={[
      field('status','Nuevo estado','select',(t.status==='en_curso'?['en_curso','bloqueada','hecha']:['en_curso']).map(s=>[s,s])),field('progress','Observación','text',null,false),field('part','Repuesto usado','id',choices(catalog.parts),false),field('quantity','Cantidad','number',null,false)]}
      submit={({part,quantity,...body})=>{if(Boolean(part)!==Boolean(quantity))throw new Error('Completa repuesto y cantidad juntos');return api(`/tasks/${t.id}`,'PATCH',{...body,parts:part?[{part,quantity}]:[]});}} onSuccess={refresh}/>)}</>;
}

start('AST Trabajador',['CHO','MEC'],Worker);
