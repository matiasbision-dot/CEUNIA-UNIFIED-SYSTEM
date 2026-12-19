const KEY="ceunia.studio.events.v1";
let storageLoadError=null;
let events=load();
let appendQueue=Promise.resolve();

function load(){
  try{
    const raw=localStorage.getItem(KEY);
    if(!raw)return[];
    const parsed=JSON.parse(raw);
    if(!Array.isArray(parsed))throw new Error("Stored events must be an array");
    return parsed;
  }catch(error){
    storageLoadError=error;
    console.error("Could not load CEUNIA Studio records.",error);
    return[];
  }
}
function uid(){
  return crypto.randomUUID?crypto.randomUUID():"evt-"+Date.now()+"-"+Math.random().toString(16).slice(2);
}
async function digest(value){
  const bytes=new TextEncoder().encode(value);
  const hash=await crypto.subtle.digest("SHA-256",bytes);
  return [...new Uint8Array(hash)].map(x=>x.toString(16).padStart(2,"0")).join("");
}
function addEvents(items){
  const operation=appendQueue.then(async()=>{
    if(storageLoadError)throw new Error("Local records could not be loaded; writes are disabled to protect them.");
    const nextEvents=[...events];
    for(const item of items){
      const previousHash=nextEvents.length?nextEvents[nextEvents.length-1].hash:"GENESIS";
      const record={id:uid(),type:item.type,created_at:new Date().toISOString(),data:item.data,previous_hash:previousHash};
      record.hash=await digest(JSON.stringify(record));
      nextEvents.push(record);
    }
    const serialized=JSON.stringify(nextEvents);
    localStorage.setItem(KEY,serialized);
    events=nextEvents;
    render();
    const status=document.querySelector("#appStatus");
    status.classList.add("hidden");
    return nextEvents.slice(-items.length);
  });
  appendQueue=operation.catch(()=>{});
  return operation;
}
function addEvent(type,data){return addEvents([{type,data}]).then(records=>records[0]);}
function esc(value){
  return String(value??"").replace(/[&<>"']/g,char=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char]));
}
function render(){
  const status=document.querySelector("#appStatus");
  if(storageLoadError){
    status.textContent="No se pudieron leer los registros locales. No se modificaron; las acciones de escritura y exportación están deshabilitadas para protegerlos.";
    status.classList.remove("hidden");
    document.querySelectorAll("form button[type=submit],#exportBtn,#downloadCer,#verifyBtn,#csvFile,#auditReportBtn").forEach(control=>control.disabled=true);
    ["#eventCount","#decisionCount","#obsMetric","#paMetric","#evidenceMetric","#lastHash"].forEach(selector=>document.querySelector(selector).textContent="—");
    document.querySelector("#fullHash").textContent="Registros no disponibles";
    document.querySelector("#activity").textContent="No se puede mostrar la actividad local.";
    return;
  }
  const obs=events.filter(event=>event.type==="observation").length;
  const pa=events.filter(event=>event.type==="punto_albedrio").length;
  document.querySelector("#eventCount").textContent=events.length;
  document.querySelector("#decisionCount").textContent=pa;
  document.querySelector("#obsMetric").textContent=obs;
  document.querySelector("#paMetric").textContent=pa;
  const auditSummary=window.CEUNIAAudit.summarize(events);
  document.querySelector("#evidenceMetric").textContent=auditSummary.evidenceComplete;
  document.querySelector("#auditDistinctSubjects").textContent=auditSummary.uniqueSubjects;
  document.querySelector("#auditLowConfidence").textContent=auditSummary.lowConfidence;
  document.querySelector("#auditMissingFields").textContent=auditSummary.missingFields;
  document.querySelector("#auditDuplicateSubjects").textContent=auditSummary.duplicateSubjects;
  const renderBreakdown=(selector,items)=>{document.querySelector(selector).innerHTML=items.length?items.map(item=>'<li><span>'+esc(item.label)+'</span><strong>'+item.count+'</strong></li>').join(""):"<li>Sin datos</li>";};
  renderBreakdown("#auditDomainBreakdown",auditSummary.domainBreakdown);
  renderBreakdown("#auditEvidenceBreakdown",auditSummary.evidenceBreakdown);
  const lastHash=events.at(-1)?.hash||"";
  document.querySelector("#lastHash").textContent=lastHash?lastHash.slice(0,12)+"…":"—";
  document.querySelector("#fullHash").textContent=lastHash||"Sin eventos todavía";
  const activity=document.querySelector("#activity");
  activity.innerHTML=events.length?events.slice().reverse().slice(0,12).map(event=>'<article class="event"><div class="event-top"><strong>'+esc(String(event.type||"evento").replaceAll("_"," ").toUpperCase())+'</strong><small>'+new Date(event.created_at).toLocaleString()+'</small></div><p>'+esc(event.data?.subject||event.data?.agent||event.data?.request||event.data?.trajectory||event.data?.detail||"Registro de actividad")+'</p><code>'+esc(String(event.hash||"sin hash").slice(0,22))+'…</code></article>').join(""):'<p class="empty">Todavía no hay registros. La evolución empieza con evidencia.</p>';
}
function showSaveError(error){
  console.error("Could not save CEUNIA Studio record.",error);
  const status=document.querySelector("#appStatus");
  status.textContent="No se pudo guardar. Los registros anteriores se conservaron; revisá el espacio disponible e intentá nuevamente.";
  status.classList.remove("hidden");
}
async function submitEvent(form,type){
  try{await addEvent(type,Object.fromEntries(new FormData(form)));form.reset();}
  catch(error){showSaveError(error);}
}
function activateTab(button,moveFocus=false){
  document.querySelectorAll(".tab").forEach(tab=>{
    const selected=tab===button;
    tab.classList.toggle("active",selected);
    tab.setAttribute("aria-selected",String(selected));
    tab.tabIndex=selected?0:-1;
  });
  document.querySelectorAll(".view").forEach(view=>{
    const selected=view.id==="view-"+button.dataset.view;
    view.classList.toggle("active",selected);
    view.hidden=!selected;
  });
  if(moveFocus)button.focus();
}
document.querySelectorAll(".tab").forEach(button=>{
  button.addEventListener("click",()=>activateTab(button));
  button.addEventListener("keydown",event=>{
    const tabs=[...document.querySelectorAll(".tab")];
    const index=tabs.indexOf(button);
    let next=index;
    if(event.key==="ArrowRight")next=(index+1)%tabs.length;
    else if(event.key==="ArrowLeft")next=(index-1+tabs.length)%tabs.length;
    else if(event.key==="Home")next=0;
    else if(event.key==="End")next=tabs.length-1;
    else return;
    event.preventDefault();
    activateTab(tabs[next],true);
  });
});
document.querySelector("#observationForm").addEventListener("submit",event=>{event.preventDefault();submitEvent(event.target,"observation");});
document.querySelector("#paForm").addEventListener("submit",event=>{event.preventDefault();submitEvent(event.target,"punto_albedrio");});
document.querySelector("#agentForm").addEventListener("submit",event=>{event.preventDefault();submitEvent(event.target,"agent_trial");});
document.querySelector("#orderForm").addEventListener("submit",async event=>{
  event.preventDefault();
  try{
    const record=await addEvent("oneclick_test_request",Object.fromEntries(new FormData(event.target)));
    const box=document.querySelector("#orderStatus");
    box.classList.remove("hidden");
    box.textContent="Solicitud de prueba guardada localmente. ID: "+record.id+" · No se envió a ningún comercio ni se realizó un pago.";
    event.target.reset();
  }catch(error){showSaveError(error);}
});
function download(name,content,type){
  const anchor=document.createElement("a");
  const url=URL.createObjectURL(new Blob([content],{type}));
  anchor.href=url;
  anchor.download=name;
  anchor.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
document.querySelector("#exportBtn").addEventListener("click",()=>{
  download("ceunia-studio-events.json",JSON.stringify({schema:"ceunia.cer.v1",exported_at:new Date().toISOString(),event_count:events.length,events},null,2),"application/json");
});
document.querySelector("#auditReportBtn").addEventListener("click",()=>{
  const summary=window.CEUNIAAudit.summarize(events);
  download("ceunia-evolution-audit-summary.json",JSON.stringify({
    schema:summary.schema,
    generated_at:new Date().toISOString(),
    scope:summary.scope,
    summary,
    source_event_count:events.length
  },null,2),"application/json");
});
document.querySelector("#downloadCer").addEventListener("click",()=>{
  download("ceunia-cer-package.json",JSON.stringify({schema:"ceunia.cer.v1",generated_at:new Date().toISOString(),algorithm:"SHA-256",limitations:"Local hash chain; not a trusted timestamp or proof of authorship.",event_count:events.length,events},null,2),"application/json");
});
async function verifyChain(records){
  let previousHash="GENESIS";
  for(const record of records){
    if(!record||typeof record!=="object"||!record.data||typeof record.data!=="object")return false;
    const {hash,...unsignedRecord}=record;
    const expected=await digest(JSON.stringify(unsignedRecord));
    if(record.previous_hash!==previousHash||hash!==expected)return false;
    previousHash=hash;
  }
  return true;
}
document.querySelector("#verifyBtn").addEventListener("click",async()=>{
  const status=document.querySelector("#verifyStatus");
  status.textContent="Verificando…";
  try{
    const valid=await verifyChain(events);
    status.textContent=valid?"Cadena íntegra: "+events.length+" evento(s) verificados localmente.":"ALERTA: se detectó una alteración, un evento inválido o una ruptura de la cadena.";
  }catch(error){
    console.error("CER verification failed.",error);
    status.textContent="No se pudo completar la verificación en este dispositivo.";
  }
});
function parseCsv(text){
  const rows=[];
  let row=[],field="",quoted=false;
  for(let index=0;index<text.length;index++){
    const char=text[index];
    if(char==='"'){
      if(quoted&&text[index+1]==='"'){field+='"';index++;}
      else quoted=!quoted;
    }else if(char===","&&!quoted){
      row.push(field);field="";
    }else if((char==="\n"||char==="\r")&&!quoted){
      if(char==="\r"&&text[index+1]==="\n")index++;
      row.push(field);
      if(row.some(value=>value.trim()!==""))rows.push(row);
      row=[];field="";
    }else{
      field+=char;
    }
  }
  if(quoted)throw new Error("El CSV contiene comillas sin cerrar.");
  row.push(field);
  if(row.some(value=>value.trim()!==""))rows.push(row);
  return rows;
}
document.querySelector("#csvFile").addEventListener("change",async event=>{
  const file=event.target.files[0];
  if(!file)return;
  const status=document.querySelector("#csvStatus");
  status.textContent="Leyendo y validando CSV…";
  try{
    const rows=parseCsv((await file.text()).replace(/^\uFEFF/,""));
    if(rows.length<2)throw new Error("El archivo no contiene filas de datos.");
    const headers=rows[0].map(value=>value.trim().toLowerCase());
    if(!headers.includes("subject")&&!headers.includes("detail"))throw new Error("Se requiere una columna subject o detail.");
    const imports=[];
    for(const values of rows.slice(1)){
      const data=Object.fromEntries(headers.map((header,index)=>[header,values[index]??""]));
      if(!data.subject?.trim()&&!data.detail?.trim())continue;
      imports.push({type:"observation",data:{
        subject:data.subject||"Importación CSV",
        domain:data.domain||"Importado",
        detail:data.detail||"",
        confidence:data.confidence||"no declarada",
        evidence:data.evidence||"Dato importado",
        source_file:file.name
      }});
    }
    if(!imports.length)throw new Error("No se encontraron observaciones para importar.");
    await addEvents(imports);
    status.textContent=imports.length+" registro(s) importado(s) en una sola operación. Revisá la calidad de los datos.";
  }catch(error){
    showSaveError(error);
    status.textContent="No se completó la importación: "+error.message;
  }finally{
    event.target.value="";
  }
});
window.addEventListener("online",()=>{
  const status=document.querySelector("#networkStatus");
  if(status)status.textContent="Conexión disponible. Los registros siguen siendo locales.";
});
window.addEventListener("offline",()=>{
  const status=document.querySelector("#networkStatus");
  if(status)status.textContent="Sin conexión. Podés seguir trabajando con el almacenamiento local de este dispositivo.";
});
render();
const networkStatus=document.querySelector("#networkStatus");
if(networkStatus)networkStatus.textContent=navigator.onLine?"Conexión disponible. Los registros siguen siendo locales.":"Sin conexión. Podés seguir trabajando con el almacenamiento local de este dispositivo.";
