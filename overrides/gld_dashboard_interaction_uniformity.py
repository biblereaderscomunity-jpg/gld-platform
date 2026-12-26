from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
if not view.is_file():
    raise SystemExit("GLD dashboard interaction layer: dashboard source is missing.")
source = view.read_text(encoding="utf-8")
marker = "GLD_DASHBOARD_INTERACTIONS_V1"
if marker in source:
    print("GLD dashboard interaction layer already installed.")
    raise SystemExit(0)

style = r"""
<style id="gld-dashboard-interactions">
/* GLD_DASHBOARD_INTERACTIONS_V1 */
#gldInteractionToast{position:fixed;z-index:100000;right:18px;bottom:18px;width:min(420px,calc(100vw - 32px));padding:14px 16px;border-radius:12px;background:#102b55;color:#fff;box-shadow:0 12px 32px rgba(16,43,85,.24);font-size:14px;line-height:1.5;opacity:0;transform:translateY(10px);pointer-events:none;transition:opacity .18s,transform .18s}
#gldInteractionToast.is-visible{opacity:1;transform:translateY(0)}
#gldInteractionToast[data-kind="success"]{border-left:5px solid #16845b}
#gldInteractionToast[data-kind="error"]{border-left:5px solid #c73535}
#gldInteractionToast[data-kind="info"]{border-left:5px solid #e9b949}
#gldDashboardRequestLine{position:fixed;z-index:100001;top:0;left:0;height:3px;width:0;background:#e9b949;box-shadow:0 0 8px rgba(233,185,73,.45);transition:width .2s}
#gldDashboardRequestLine.is-active{width:72%}
#gldDashboardRequestLine.is-done{width:100%;opacity:0;transition:width .15s,opacity .25s .15s}
#moduleView [aria-busy="true"]{cursor:progress}
#moduleView button:disabled{opacity:.62;cursor:wait}
#moduleView [role="status"],#moduleView [aria-live]{overflow-wrap:anywhere}
#moduleView .gld-action-feedback{margin:12px 0;padding:11px 13px;border-radius:9px;background:#f2f4f7;color:#344054;border:1px solid #e4e7ec}
#moduleView .gld-action-feedback[data-kind="success"]{background:#eaf7f0;color:#067647;border-color:#abefc6}
#moduleView .gld-action-feedback[data-kind="error"]{background:#fff0f0;color:#b42318;border-color:#fecdca}
#moduleView button:focus-visible,#moduleView a:focus-visible,#moduleView input:focus-visible,#moduleView select:focus-visible,#moduleView textarea:focus-visible{outline:3px solid rgba(233,185,73,.75);outline-offset:2px}
</style>
"""
script = r"""
/* GLD dashboard interaction feedback */
(function(){
 'use strict';
 if(window.__gldDashboardInteractionsV1) return;
 window.__gldDashboardInteractionsV1=true;
 function ready(){
  if(!document.body) return;
  // Keep file selection local to its field and preserve the mobile scroll.
  if(!window.__gldFilePickerIsolationV1){
   window.__gldFilePickerIsolationV1=true;
   var pickerScroll={x:0,y:0};
   function rememberPickerScroll(){pickerScroll={x:window.scrollX||0,y:window.scrollY||0};}
   function restorePickerScroll(){requestAnimationFrame(function(){window.scrollTo({left:pickerScroll.x,top:pickerScroll.y,behavior:'auto'});});}
   // Intercept before document-level capture handlers can reset the active module/form.
   // stopPropagation does not cancel the browser's native file-picker action.
   window.addEventListener('click',function(event){
    var target=event.target;
    if(!target||!target.matches||!target.matches('#moduleView input[type="file"]'))return;
    rememberPickerScroll();
    event.stopPropagation();
   },true);
   function bindFilePicker(input){
    if(input.dataset.gldPickerIsolated==='1')return;
    input.dataset.gldPickerIsolated='1';
    input.addEventListener('pointerdown',rememberPickerScroll,{passive:true});
    // Keep change handlers on the input (they perform the actual upload/preview).
    input.addEventListener('change',function(event){event.stopPropagation();restorePickerScroll();},true);
    input.addEventListener('cancel',restorePickerScroll);
   }
   function scanFilePickers(scope){
    if(scope.matches&&scope.matches('#moduleView input[type="file"]'))bindFilePicker(scope);
    if(scope.querySelectorAll)scope.querySelectorAll('#moduleView input[type="file"]').forEach(bindFilePicker);
   }
   scanFilePickers(document);
   if(window.MutationObserver){
    var pickerObserver=new MutationObserver(function(records){
     records.forEach(function(record){record.addedNodes.forEach(function(node){if(node.nodeType===1)scanFilePickers(node);});});
    });
    pickerObserver.observe(document.documentElement,{childList:true,subtree:true});
   }
  }
  var toast=document.createElement('div');
  toast.id='gldInteractionToast';toast.setAttribute('role','status');toast.setAttribute('aria-live','polite');
  document.body.appendChild(toast);
  var line=document.createElement('div');line.id='gldDashboardRequestLine';line.setAttribute('aria-hidden','true');document.body.appendChild(line);
  var toastTimer=null,active=0;
  function notify(message,kind){
   toast.textContent=String(message||'Action terminée.');
   toast.dataset.kind=kind||'info';toast.classList.add('is-visible');
   if(toastTimer) clearTimeout(toastTimer);
   toastTimer=setTimeout(function(){toast.classList.remove('is-visible');},3600);
  }
  window.gldDashboardNotify=notify;
  function start(){active++;line.classList.remove('is-done');line.classList.add('is-active');}
  function stop(){active=Math.max(0,active-1);if(!active){line.classList.remove('is-active');line.classList.add('is-done');}}
  function restoreSubmittingForms(){
   document.querySelectorAll('#moduleView form[data-gld-submitting="1"]').forEach(function(form){
    form.removeAttribute('data-gld-submitting');
    form.removeAttribute('aria-busy');
    form.querySelectorAll('button[data-gld-original-text]').forEach(function(button){
     button.disabled=false;button.textContent=button.dataset.gldOriginalText;delete button.dataset.gldOriginalText;
    });
   });
  }
  document.addEventListener('submit',function(event){
   var form=event.target;
   if(!form||!form.matches||!form.matches('#moduleView form')) return;
   var button=event.submitter||form.querySelector('button[type="submit"],input[type="submit"]');
   if(button&&!button.disabled){
    if(!button.dataset.gldOriginalText) button.dataset.gldOriginalText=button.textContent||button.value||'Enregistrer';
    button.disabled=true;
    if(button.tagName==='INPUT') button.value='Traitement…'; else button.textContent='Traitement…';
   }
   form.dataset.gldSubmitting='1';form.setAttribute('aria-busy','true');
  },true);
  document.addEventListener('click',function(event){
   var button=event.target.closest&&event.target.closest('#gldModuleTabs button,#gldOrgTabs button');
   if(!button) return;
   var nav=button.parentElement;
   if(nav) Array.prototype.forEach.call(nav.querySelectorAll('button'),function(item){
    item.setAttribute('aria-pressed',item===button?'true':'false');
   });
   var host=document.getElementById('moduleLists')||document.getElementById('gldOrgContent');
   if(host){host.setAttribute('aria-live','polite');host.setAttribute('aria-busy','true');}
   setTimeout(function(){if(host)host.removeAttribute('aria-busy');},1200);
  },true);
  if(typeof window.api==='function'&&!window.api.__gldWrapped){
   var original=window.api;
   var wrapped=async function(url,options){
    options=options||{};
    var method=String(options.method||'GET').toUpperCase();
    var isAdminWrite=/^\/(api\/v\d+\/)?admin\//i.test(String(url||''))&&['POST','PUT','PATCH','DELETE'].includes(method);
    start();
    try{
     var response=await original.apply(this,arguments);
     if(isAdminWrite){
      var body=null;
      try{body=await response.clone().json();}catch(_){}
      var rejected=body&&(body.success===false||body.ok===false||body.status==='error');
      if(!response.ok||rejected){
       var message=body&&(body.message||body.error);
       notify(message||'L’opération n’a pas abouti. Vérifiez les informations et réessayez.','error');
      }else{
       var message=body&&(body.message||body.notice);
       notify(message||'Modification enregistrée.','success');
      }
      restoreSubmittingForms();
     }
     return response;
    }catch(error){
     if(isAdminWrite){notify(error&&error.message?error.message:'Connexion impossible. Réessayez.','error');restoreSubmittingForms();}
     throw error;
    }finally{stop();}
   };
   wrapped.__gldWrapped=true;window.api=wrapped;
  }
  // Fallback for module forms that call fetch() directly instead of window.api().
  if(typeof window.fetch==='function'&&!window.fetch.__gldFormRestore){
   var nativeFetch=window.fetch;
   var safeFetch=function(input,init){
    init=init||{};
    var url=typeof input==='string'?input:(input&&input.url)||'';
    var method=String(init.method||(input&&input.method)||'GET').toUpperCase();
    var isAdminWrite=/^\/(api\/v\d+\/)?admin\//i.test(String(url))&&['POST','PUT','PATCH','DELETE'].includes(method);
    var request=nativeFetch.apply(this,arguments);
    if(!isAdminWrite)return request;
    return Promise.resolve(request).then(function(response){restoreSubmittingForms();return response;},function(error){restoreSubmittingForms();throw error;});
   };
   safeFetch.__gldFormRestore=true;window.fetch=safeFetch;
  }
  document.addEventListener('visibilitychange',function(){if(document.hidden)toast.classList.remove('is-visible');});
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',ready,{once:true});else ready();
})();
"""
head = re.search(r"</head\s*>", source, flags=re.I)
if head:
    source = source[:head.start()] + style + source[head.start():]
else:
    source = style + source
script_close = list(re.finditer(r"</script\s*>", source, flags=re.I))
if not script_close:
    raise SystemExit("GLD dashboard interaction layer: no script insertion point found.")
pos = script_close[-1].start()
source = source[:pos] + script + "\n" + source[pos:]
view.write_text(source, encoding="utf-8")
print("GLD dashboard interaction feedback, request progress, tab state and submit protection installed.")
