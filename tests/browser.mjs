import {chromium} from 'playwright-core';
import assert from 'node:assert/strict';
import {mkdir,writeFile} from 'node:fs/promises';

const base=process.env.AST_URL??'http://127.0.0.1:8000';
const secret=process.env.AST_DEMO_PASSWORD;
assert(secret, 'Configure AST_DEMO_PASSWORD y use una BD de demostración descartable');
await mkdir('evidence/capturas',{recursive:true});
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH??'/usr/bin/google-chrome'});
const results=[];
try {
  for(const [width,height] of [[360,800],[1366,768]]){
    const context=await browser.newContext({viewport:{width,height},acceptDownloads:true});
    const page=await context.newPage();
    const suffix=`${width}-${Date.now().toString(36).slice(-5)}`;
    const form=title=>page.locator('form').filter({has:page.getByRole('heading',{name:title,exact:true})});
    const section=title=>page.locator('section').filter({has:page.getByRole('heading',{name:title,exact:true})});
    const cell=(area,value)=>area.getByRole('cell',{name:value,exact:true});
    const row=(area,value)=>area.getByRole('row').filter({has:page.getByRole('cell',{name:value,exact:true})});
    const captures=[];
    async function capture(step,area,focus){
      if(focus) await focus.scrollIntoViewIfNeeded();
      // Use the app's native scrolling to frame the verified section at this viewport.
      await area.evaluate(el=>window.scrollBy(0,el.getBoundingClientRect().top-16));
      if(focus) await focus.evaluate(el=>{
        const rect=el.getBoundingClientRect();
        if(rect.bottom>innerHeight-16) window.scrollBy(0,rect.top-110);
      });
      const path=`evidence/capturas/${step}-${width}.png`;
      await page.screenshot({path,animations:'disabled'});
      captures.push(path);
    }
    async function send(title,values,action='Guardar',disappears=false){
      const f=form(title);
      for (const [name,value] of Object.entries(values)){
        const control=f.locator(`[name="${name}"]`);
        if(await control.evaluate(el=>el.tagName)==='SELECT') await control.selectOption(String(value));
        else await control.fill(String(value));
      }
      await f.getByRole('button',{name:action,exact:true}).click();
      if(disappears) await f.waitFor({state:'detached'});
      else await f.getByText('Operación realizada.',{exact:true}).waitFor();
    }
    async function login(app,role){
      await page.goto(`${base}/app-${app}/`);
      await form('Iniciar sesión').getByLabel('Correo').fill(`${role}@demo.test`);
      await form('Iniciar sesión').getByLabel('Contraseña').fill(secret);
      await page.getByRole('button',{name:'Entrar'}).click();
      await page.getByRole('button',{name:'Cerrar sesión'}).waitFor();
    }
    const day=width===360?'2026-03-12':'2026-03-13';
    await login('trabajador','cho');
    await send('Registrar carga de combustible',{vehicle:1,day,liters:10,total:10000,odometer:42,reference:'UX-C-'+suffix});
    await cell(section('Mis cargas'),'UX-C-'+suffix).waitFor();
    const fuelForm=form('Registrar carga de combustible');
    await capture('f1-combustible-confirmado',fuelForm,fuelForm.getByRole('status'));
    await send('Registrar viático o gasto',{day,kind:'UX-'+suffix,amount:2500,reason:'Colación',reference:'UX-V-'+suffix});
    const ownExpenses=section('Mis gastos');
    const ownPending=cell(row(ownExpenses,'UX-V-'+suffix),'pendiente');
    await ownPending.waitFor();
    await page.evaluate(()=>window.scrollTo(0,0));
    await page.screenshot({path:`evidence/capturas/trabajador-${width}.png`,fullPage:false});
    await capture('f2-gasto-trabajador',ownExpenses,ownPending);
    await login('admin','sup');
    await page.getByRole('button',{name:'Compras',exact:true}).click();
    await send('Registrar compra',{supplier:1,day,reference:'UX-R-'+suffix,part0:1,quantity0:2,price0:3500});
    await send('Historial de precios',{part:1},'Consultar');
    const history=section('Histórico');
    const price=history.getByText(/Mínimo: 3500/);
    await price.waitFor();
    await capture('f3-historial-precios',history,price);
    await page.getByRole('button',{name:'Taller',exact:true}).click();
    await send('Crear orden de trabajo',{vehicle:1,description:'UX OT '+suffix,priority:'media',day});
    const order=await form('Asignar tarea y objetivo diario').locator('select[name=id] option').filter({hasText:'UX OT '+suffix}).getAttribute('value');
    await send('Asignar tarea y objetivo diario',{id:order,assignee:2,goal:'UX meta '+suffix,day});
    await send('Filtrar tareas',{day},'Filtrar');
    const assignedTask=cell(row(section('Tareas'),'UX meta '+suffix),'pendiente');
    await assignedTask.waitFor();
    await capture('f4-tarea-asignada',section('Tareas'),assignedTask);
    await login('trabajador','mec');
    const title=await page.getByRole('heading',{name:new RegExp('Actualizar .*UX meta '+suffix)}).textContent();
    await send(title,{status:'en_curso',progress:'En revisión',part:1,quantity:1});
    const myTasks=section('Mis tareas y objetivos diarios');
    const progress=cell(row(myTasks,'UX meta '+suffix),'En revisión');
    await progress.waitFor();
    const advanceForm=form(title);
    await capture('f5-avance-mecanico',advanceForm,advanceForm.getByRole('status'));
    await send(title,{status:'hecha',progress:'Lista'},'Guardar',true);
    await login('admin','sup');
    await page.getByRole('button',{name:'Taller',exact:true}).click();
    await send('Cerrar orden',{id:order},'Cerrar OT');
    const closed=cell(row(section('Órdenes'),'UX OT '+suffix),'cerrada');
    await closed.waitFor();
    await capture('f5-orden-cerrada',section('Órdenes'),closed);
    await page.getByRole('button',{name:'Gastos',exact:true}).click();
    const expense=await form('Resolver gasto pendiente').locator('select[name=id] option').filter({hasText:'UX-'+suffix}).getAttribute('value');
    const adminExpenses=section('Gastos registrados');
    const adminPending=cell(row(adminExpenses,'UX-V-'+suffix),'pendiente');
    await adminPending.waitFor();
    await capture('f6-gasto-pendiente',adminExpenses,adminPending);
    await send('Resolver gasto pendiente',{id:expense,status:'aprobado'});
    const approved=cell(row(adminExpenses,'UX-V-'+suffix),'aprobado');
    await approved.waitFor();
    await capture('f6-gasto-aprobado',adminExpenses,approved);
    await page.getByRole('button',{name:'Reportes',exact:true}).click();
    const filtered=page.waitForResponse(r=>{
      const url=new URL(r.url());
      return url.pathname==='/api/dashboard' && url.searchParams.get('month')==='2026-03' && url.searchParams.get('vehicle')==='1';
    });
    await send('Filtrar reporte',{month:'2026-03',vehicle:1},'Consultar');
    const response=await filtered;
    assert(response.ok());
    const report=await response.json();
    const monthly=section('Resumen mensual');
    await monthly.locator('tbody tr').filter({has:page.getByRole('cell',{name:String(report.fuel),exact:true})}).waitFor();
    const download=page.waitForEvent('download');
    await send('Exportar reporte filtrado',{},'Descargar CSV');
    assert.equal((await download).suggestedFilename(),'ast-report.csv');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await capture('f6-reporte-filtrado',monthly);
    await page.evaluate(()=>window.scrollTo(0,0));
    await page.screenshot({path:`evidence/capturas/admin-${width}.png`,fullPage:false});
    results.push({viewport:[width,height],flows:['F1','F2','F3','F4','F5','F6'],csv:true,browser:browser.version(),captures});
    await context.close();
  }
  await mkdir('validation',{recursive:true});
  await writeFile('validation/browser.json',JSON.stringify({'VR-04':results},null,2)+'\n');
  console.log('VR-04: F1–F6 completados en ambos tamaños.');
} finally { await browser.close(); }
