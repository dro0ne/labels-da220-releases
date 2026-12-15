(() => {
  let active = false;
  const css = document.createElement('style');
  css.textContent = `
  img[width="1"][height="1"]{display:inline-block!important}
  #lp{margin:auto;padding:0;width:min(820px,94vw);max-height:92vh;border:none;border-radius:18px;background:#fff;color:#172135;box-shadow:0 20px 85px #0005;font:14px/1.45 "Segoe UI",sans-serif;color-scheme:light}
  #lp::backdrop{background:#081322aa}
  #lp>div{display:grid;grid-template-columns:1fr minmax(265px,36%)}
  #lp section{min-width:0;padding:24px;display:flex;flex-direction:column;gap:14px}
  #lp section:first-child{background:#ebeff5;justify-content:center;align-items:center}
  #lp img{width:auto;max-width:100%;max-height:58vh;object-fit:contain;box-shadow:0 6px 22px #0f203322}
  #lp nav{display:flex;gap:14px;align-items:center}
  #lp b{font-size:23px}
  #lp label{font-weight:600}
  #lp :is(select,input,button){border:1px solid #cdd6e2;background:white;color:#162338;font:inherit;border-radius:9px;padding:9px 12px}
  #lp :is(select,input){display:block;width:100%;margin-top:5px;font-weight:400}
  #lp button{cursor:pointer;font-weight:600}
  #lp button:hover{background:#edf3ff}
  #lp button:disabled{opacity:.5;cursor:default}
  #lp .dest{display:flex;align-items:center;justify-content:space-between;font-weight:600}
  #lp .refresh{border:none;font-size:13px;color:var(--lc-brand-dark,#065f61);padding:4px}
  #lp .devices{display:grid;gap:5px;max-height:24vh;overflow-y:auto;padding:2px;margin-top:-10px}
  #lp .devices button{white-space:normal;text-align:left;overflow-wrap:anywhere;line-height:1.35;font-size:13px;padding:8px 10px}
  #lp .devices button[aria-pressed=true]{border-color:#078b8f;background:#e8f8f6;color:#08696c}
  #lp .devices button[aria-pressed=true]::before{content:'✓  '}
  #lp .send{background:var(--lc-brand,#087f82);color:white;border:0;padding:12px;font-weight:700}
  html:not([data-theme=dark]) #lp .send:enabled:hover{filter:brightness(.94)}
  #lp output{font-size:13px;color:#51627a;min-height:38px;overflow-wrap:anywhere}
  #lp output.error{color:#ae2424}
  #lp .warning{font-size:12px;color:#865410;background:#fff5da;border-radius:8px;padding:8px 10px}
  html[data-theme=dark] #lp{color-scheme:dark;background:var(--x5-surface,#1b2734);color:var(--x5-text,#edf4ff)}
  html[data-theme=dark] #lp section:first-child{background:#191d20}
  html[data-theme=dark] #lp img{background:white;box-shadow:0 6px 22px #0005}
  html[data-theme=dark] #lp :is(select,input,button){border-color:#37414b;background:#23282e;color:inherit}
  html[data-theme=dark] #lp input{background:#1b1f23;border-color:#3c4553}
  html[data-theme=dark] #lp button:hover:enabled{background:#2c3239;border-color:#596a7b}
  html[data-theme=dark] #lp .refresh{background:transparent;color:#9ac0e4}
  html[data-theme=dark] #lp .devices button[aria-pressed=true]{border-color:var(--x5-accent,#71a0d9);background:#23282e;color:#83b0de;box-shadow:inset 0 0 0 1px #71a0d947}
  html[data-theme=dark] #lp output{color:#b4c3d5}
  html[data-theme=dark] #lp output.error{color:#ffa3a3}
  html[data-theme=dark] #lp .warning{color:#ffda92;background:#44341f}
  #print-ticket{position:fixed;right:18px;bottom:18px;z-index:2147483646;width:min(340px,90vw);border:1px solid #8a9ab74d;background:#fff;color:#152338;box-shadow:0 6px 26px #0e233329;border-radius:14px;overflow:hidden;font:14px/1.35 "Segoe UI",sans-serif}
  html[data-theme=dark] #print-ticket{background:#1b2734;color:#edf4ff}
  #print-ticket .summary{padding:14px 16px 12px}
  #print-ticket button:disabled{cursor:wait;opacity:.7}
  #print-ticket .close{text-align:center;border-top:1px solid #8797aa50}
  #print-ticket button{cursor:pointer;color:inherit;width:100%;padding:13px 15px;text-align:left;background:transparent;font:inherit;border:0}
  #print-ticket button:hover{background:#8294a71c}
  #print-ticket strong{display:flex;justify-content:space-between;font-size:14px;gap:8px;font-weight:600}
  #print-ticket b{font-variant-numeric:tabular-nums;white-space:nowrap}
  #print-ticket progress{width:100%;display:block;height:6px;appearance:none;margin:9px 0 6px;accent-color:#13a398}
  #print-ticket progress::-webkit-progress-bar{background:#8391a53b;border-radius:4px}
  #print-ticket progress::-webkit-progress-value{background:#13a398;border-radius:4px}
  #print-ticket small{display:block;font-size:12px;opacity:.8;overflow-wrap:anywhere}
  #print-ticket .stop{border-top:1px solid #8797aa50;text-align:center;color:#c8393f;background:#e8424212;font-weight:600}
  html[data-theme=dark] #print-ticket .stop{color:#ffa3a3}
  #print-ticket .choices{display:flex;border-top:1px solid #8797aa50}
  #print-ticket .choices button{text-align:center;padding:12px 8px;border-top:0}
  #print-ticket .choices .resume{background:#087976;color:white;font-weight:600}
  #print-ticket .choices .resume:hover{background:#066664}
  #print-ticket .choices button:focus-visible{outline:2px solid currentColor;outline-offset:-4px}
  #print-ticket [hidden]{display:none!important}
  @media print{#print-ticket{display:none!important}}
  @media(max-width:640px){#lp>div{grid-template-columns:1fr}#lp img{max-height:28vh}#lp section{padding:14px;gap:9px}}
  `;
  document.head.append(css);
  async function api(route,job,id='') {
    const signal=/-(status|cancel|page)$/.test(route)?AbortSignal.timeout(route==='usb-page'?12000:3000):undefined;
    const res=await fetch('/_tsc/'+route,{method:'POST',signal,headers:{'X-Label-Key':'__LOCAL_KEY__','X-Print-Id':id,'Content-Type':'application/json'},body:job?JSON.stringify(job):''});
    if(res.ok && res.headers?.get('content-type')==='application/pdf'){
      const url=URL.createObjectURL(await res.blob());
      const a=document.createElement('a');a.href=url;a.download='А4.pdf';a.click();
      setTimeout(()=>URL.revokeObjectURL(url),60000);
      return;
    }
    const result=await res.json();
    if(!res.ok) throw Error(result.message);
    return result;
  }
  function setupRollControls(){
    const row=document.createElement('div');
    row.id='da220-usb';
    row.innerHTML=`
      <style>
      #da220-usb{border-top:1px solid #67949755;padding-top:9px;margin-top:10px}
      #da220-usb select,#da220-usb input{box-sizing:border-box;font:inherit;color:inherit;background:transparent;border:1px solid #67949788;border-radius:7px;padding:6px 8px;height:auto}
      #da220-usb select{width:100%;margin:5px 0}
      #da220-usb option{color:#172135;background:#fff}
      #da220-usb input{width:84px;text-align:right}
      #da220-usb label{justify-content:space-between;margin:6px 0}
      #da220-usb [hidden]{display:none!important}
      #da220-usb summary{cursor:pointer;padding:7px 0}
      #da220-usb output{margin-bottom:0}
      #da220-usb .actions{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
      #da220-usb .actions button:first-child{background:#087976;color:white}
      </style>
      <strong>После печати · USB</strong>
      <select aria-label="После печати" data-field="mode">
        <option value="cut_each">Резак · после каждой этикетки</option>
        <option value="cutter">Резак · в конце тиража</option>
        <option value="native">К кромке для отрыва рукой</option>
        <option value="manual">Подача на заданное расстояние</option>
        <option value="none">Не выдвигать ленту</option>
      </select>
      <label data-cut>Поправка реза, мм<input data-field="offset" type="number" min="-5" max="5" step="0.125" value="3"></label>
      <label data-distance>До кромки, мм<input data-field="distance" type="number" min="0" max="100" step="0.125" value="43"></label>
      <small data-hint></small>
      <details>
        <summary>Параметры DA220 <span data-size></span></summary>
        <label>Поднять рисунок, мм<input data-field="up" type="number" min="-5" max="5" step="0.125" value="0"></label>
        <label>Скорость, дюйм/с<input data-field="speed" type="number" min="2" max="6" step="1"></label>
        <label>Плотность, 0–15<input data-field="density" type="number" min="0" max="15" step="1"></label>
        <select data-field="rotate180" aria-label="Ориентация"><option value="false">Обычная ориентация</option><option value="true">Повернуть на 180°</option></select>
        <select data-field="media" aria-label="Тип ленты"><option value="gap">Лента с зазором</option><option value="bline">Чёрная метка</option><option value="continuous">Сплошная лента</option></select>
        <label data-gap>Зазор датчика, мм<input data-field="gap" type="number" min="0" max="25" step="0.125"></label>
        <small>Зазор датчика — расстояние между наклейками на рулоне. Для сдвига ножа меняйте только поправку реза.</small>
        <div class="actions"><button type="button" data-test>Тест · 1 этикетка</button>
        <button type="button" data-check>Проверить DA220</button>
        <button type="button" data-legacy>Другие функции TSC</button></div>
      </details>
      <output role="status"></output>`;
    const q=s=>row.querySelector(s), fields=Object.fromEntries([...row.querySelectorAll('[data-field]')].map(e=>[e.dataset.field,e]));
    const msg=q('output'),check=q('[data-check]'),test=q('[data-test]'),detail=q('details');
    let busy=false,current=null;
    function setBusy(value){
      busy=value;
      check.disabled=value;
      test.disabled=value||!current;
      for(const field of Object.values(fields))field.disabled=value||!current;
    }
    function display(result){
      current=result;
      for(const [key,field] of Object.entries(fields))field.value=String(result[key]);
      q('[data-size]').textContent='· '+result.size.join(' × ')+' мм';
      q('[data-distance]').hidden=result.mode!=='manual';
      q('[data-cut]').hidden=!['cutter','cut_each'].includes(result.mode);
      q('[data-gap]').hidden=result.media==='continuous';
      const extra=result.media==='continuous'?0:result.gap/2;
      q('[data-hint]').textContent=({
        native:'В конце тиража оторвите ленту рукой по кромке.',
        manual:'Выдвинуть на '+(result.distance+extra)+' мм с учётом зазора. Перед следующим тиражом лента вернётся.',
        none:'Остановить ленту у печатающей головки.',
        cutter:'Один разрез в конце тиража. Плюс увеличивает подачу до реза.',
        cut_each:'Плюс увеличивает подачу до реза. Один шаг — 0,125 мм.'
      })[result.mode];
    }
    async function sync(data=null,diagnose=false){
      if(busy)return;
      setBusy(true);
      msg.textContent=data?'Сохраняю…':diagnose?'Проверяю принтер…':'';
      msg.removeAttribute('data-error');
      try{
        const result=await api(diagnose?'usb-check':'usb-options',data,crypto.randomUUID());
        display(result);
        msg.textContent=result.status||(data?'Сохранено для следующей печати.':'');
        return result;
      }catch(error){
        if(current)display(current);
        msg.setAttribute('data-error','');
        msg.textContent=error.message;
      }finally{setBusy(false)}
    }
    for(const [name,field] of Object.entries(fields))field.onchange=()=>{
      if(!current||busy)return;
      if(!field.reportValidity()||(field.type==='number'&&!Number.isFinite(field.valueAsNumber))){
        display(current);
        msg.textContent='Укажите допустимое число.';
        return;
      }
      const data={mode:fields.mode.value,offset:fields.offset.valueAsNumber,distance:fields.distance.valueAsNumber,up:fields.up.valueAsNumber};
      if(['speed','density','media','gap','rotate180'].includes(name)){
        data.print={size:current.size,speed:fields.speed.valueAsNumber,density:fields.density.valueAsNumber,
          media:fields.media.value,gap:fields.gap.valueAsNumber,rotate180:fields.rotate180.value==='true'};
      }
      sync(data);
    };
    check.onclick=()=>sync(null,true);
    test.onclick=async()=>{
      if(active||busy||!current)return;
      active=true;
      let work;
      try{
        const cfg=await sync(null,true);
        if(!cfg)return;
        setBusy(true);
        const [w,h]=cfg.size,canvas=document.createElement('canvas');
        canvas.width=w*8;canvas.height=h*8;
        const g=canvas.getContext('2d');
        g.fillStyle='white';g.fillRect(0,0,canvas.width,canvas.height);
        g.strokeStyle='black';g.lineWidth=2;g.strokeRect(20,20,canvas.width-42,canvas.height-42);
        g.fillStyle='black';g.font='bold 22px Arial';g.textAlign='center';
        g.fillText('DA220  ·  '+w+' × '+h+' мм',w*4,h*4-4,canvas.width-54);
        if(['cutter','cut_each'].includes(cfg.mode))g.fillText('Рез  '+cfg.offset+' мм',w*4,h*4+28,canvas.width-54);
        work=ticket(1,cfg.printer);
        const result=await work.send({printer:cfg.printer,w,h,copies:1,pages:[canvas.toDataURL('image/png').split(',')[1]]});
        work.finish(result);
      }catch(error){if(work)work.finish(null,error);else msg.textContent=error.message}
      finally{active=false;setBusy(false)}
    };
    function mount(){
      const panel=document.getElementById('tsc-panel');
      if(!panel||panel.contains(row))return;
      const footer=panel.querySelector('[data-do="update"]')?.parentElement;
      if(footer)footer.before(row);else panel.append(row);
      const settings=panel.querySelector('[data-do="settings"]');
      if(settings){
        const legacy=settings.onclick;
        q('[data-legacy]').onclick=()=>legacy?.call(settings);
        settings.onclick=()=>{detail.open=true;sync();row.scrollIntoView({block:'nearest'})};
      }
      sync();
    }
    window.addEventListener('focus',()=>{if(row.isConnected&&!active&&!row.contains(document.activeElement))sync()});
    new MutationObserver(mount).observe(document.body,{childList:true,subtree:true});
    mount();
  }
  setupRollControls();
  function ticket(total,printer,base=0){
    document.getElementById('print-ticket')?.remove();
    const card=document.createElement('aside');
    card.id='print-ticket';
    card.setAttribute('data-html2canvas-ignore','');
    card.setAttribute('aria-label','Состояние печати');
    card.innerHTML=`<div class="summary" role="status">
      <strong><span></span><b></b></strong>
      <progress aria-label="Ход печати"></progress>
      <small></small></div>
      <div class="choices">
        <button type="button" class="resume" hidden>Продолжить</button>
        <button type="button" class="stop">Остановить печать</button>
      </div>`;
    document.body.append(card);
    const q=s=>card.querySelector(s),stop=q('.stop'),resume=q('.resume'),bar=q('progress');
    bar.max=total;
    const id=crypto.randomUUID();
    let usb=/DA[\s_-]*220(?!\d)/i.test(printer);
    const command=action=>api((usb?'usb-':'print-')+action,null,id);
    let finished=false,cancelled=false,timer,remote=false,processed=base;
    function show(title,hint,count=processed+' из '+total){
      const update=(el,text)=>{if(el.textContent!==text)el.textContent=text};
      update(q('span'),title);
      update(q('b'),count);
      bar.value=processed;
      update(q('small'),hint||printer);
    }
    function record(state){
      const confirmed=usb?(state?.printed||0):Math.max(state?.processed||0,state?.printed||0);
      processed=Math.min(total,Math.max(processed,base+confirmed));
    }
    let recovery,misses=0;
    function disconnected(){
      if(finished)return;
      show(cancelled?'Остановка…':'Печать',usb?'Нет связи с приложением.':'Нет связи. Проверьте очередь Windows.');
      if(recovery && ++misses>=5)recovery({stage:'unknown'});
    }
    async function poll(){
      try{
        const state=await command(cancelled?'cancel':'status');
        if(finished)return;
        if(!state.stage||state.stage==='waiting'){
          if(recovery)disconnected();
          return;
        }
        misses=0;
        record(state);
        if(recovery && ['done','gone','cancelled','unknown','error'].includes(state.stage)){
          recovery(state);
          return;
        }
        if(state.usb){
          const title=cancelled?'Остановка…':state.stage==='prepare'?'Подготовка':'Напечатано';
          show(title,state.message||'DA220 · Осталось '+(total-processed));
          return;
        }
        if(cancelled)return;
        if(state.stage==='prepare')show('Подготовка',printer);
        else if(state.stage==='queue' || processed>0)
          show('Печать',state.message||printer+' · По данным очереди Windows');
        else show('Отправка',printer+' · Передано в очередь '+(state.sent||0)+' из '+total);
      }catch{disconnected()}
      finally{if(!finished)timer=setTimeout(poll,usb?125:200)}
    }
    stop.onclick=()=>{
      if(finished){card.remove();return}
      if(cancelled)return;
      cancelled=true;
      stop.disabled=true;
      stop.textContent='Останавливаю…';
      show('Остановка…',usb?'Завершаю начатую этикетку':'Уже переданные страницы могут выйти из принтера.');
      if(remote)command('cancel').catch(()=>{});
    };
    show('Подготовка',printer);
    return {
      check(){if(cancelled)throw new DOMException('Печать отменена','AbortError')},
      prepared(n){if(!cancelled)show('Подготовка','Подготовлено '+n+' из '+total+' · '+printer)},
      async send(job,pageAt){
        this.check();remote=true;show('Отправка',printer);
        const recover=error=>{
          if(!(error instanceof TypeError))throw error;
          // Recover by job ID, never by repeating PRINT.
          return new Promise(resolve=>{recovery=resolve});
        };
        let ended=false,driver=false;
        const response=api(usb?'usb-print':'print',job,id).catch(recover);
        response.then(result=>{driver=result?.stage==='driver';ended=true},()=>{ended=true});
        timer=setTimeout(poll,80);
        if(pageAt){
          // First page is already on its way. Render and upload the rest
          // independently of the progress display and printer replies.
          try{
            let size=job.pages[0].length;
            for(let i=1;i<job.count&&!cancelled;i++){
              if(ended&&!driver)break;
              const png=await pageAt(i);
              if(cancelled||(ended&&!driver))break;
              size+=png.length;
              if(size>63000000)throw Error('Разделите задание на несколько частей.');
              job.pages.push(png);
              if(driver)continue;
              for(let retry=0;!cancelled&&!ended;retry++){
                const ack=await api('usb-page',{index:i,png},id);
                if(ack.stage!=='waiting')break;
                if(retry>=60)throw Error('Принтер не принял продолжение задания.');
                await new Promise(resolve=>setTimeout(resolve,35));
              }
            }
          }catch(error){
            if(!ended){
              cancelled=true;
              await command('cancel').catch(()=>{});
              record(await response.catch(()=>null));
            }
            throw error;
          }
        }
        const state=await response;
        if(state?.stage!=='driver')return state;
        if(base)throw Error('Для продолжения тиража нужен тот же DA220 по USB.');
        this.check();
        usb=false;
        return api('print',job,id).catch(recover);
      },
      finish(state,error,allowResume=false){
        finished=true;clearTimeout(timer);record(state);
        stop.disabled=false;stop.className='close';stop.textContent='Закрыть';
        const aborted=state?.stage==='cancelled'||error?.name==='AbortError';
        const unknown=state?.stage==='unknown';
        if(state?.stage==='error')error=Error(state.message);
        const failed=error&&!aborted;
        // The last label may have finished after Stop was clicked. Resume
        // only after the final response accounts for every committed PRINT.
        const safeStop=state?.stage==='cancelled' && state.usb===true &&
          Number.isInteger(state.printed) && state.printed===state.sent &&
          state.printed>=0 && base+state.printed===processed;
        if(allowResume && usb && processed<total && (safeStop||(!remote&&aborted))){
          show('Печать остановлена','Осталось '+(total-processed)+' · Следующая этикетка № '+(processed+1));
          resume.hidden=false;
          stop.textContent='Завершить';
          return new Promise(resolve=>{
            const choose=next=>{
              if(resume.disabled)return;
              resume.disabled=stop.disabled=true;
              resume.onclick=stop.onclick=null;
              card.remove();
              resolve(next);
            };
            resume.onclick=()=>choose(processed);
            stop.onclick=()=>choose(null);
          });
        }
        if(aborted&&usb)show('Печать остановлена',processed?'Остальные этикетки не отправлены.':'Задание не отправлено.');
        else if(aborted)show('Печать остановлена',remote?'Уже переданные страницы могут выйти из принтера.':'Задание не отправлено.','');
        else if(failed)show('Ошибка печати',error.message,usb?processed+' из '+total:'');
        else if(unknown)show('Нет подтверждения',usb?'Проверьте ленту перед повтором.':'Windows не подтвердила состояние задания.');
        else{
          processed=total;
          show(base+(state?.printed||0)>=total?'Напечатано':'Отправлено',
            cancelled?'Тираж уже завершён.':printer,total+' из '+total);
        }
        if(!failed&&!unknown)setTimeout(()=>card.remove(),5500);
      }
    };
  }

  async function printRoll(printer,w,h,copies,count,renderPage){
    const total=count*copies,cache=new Map();
    let base=0;
    while(base!==null){
      const work=ticket(total,printer,base);
      const remaining=total-base,cycle=Math.min(count,remaining);
      // A, B, C repeated twice and stopped after B resumes as C, A, B, C.
      const pageAt=async i=>{
        const index=(base+i)%count;
        if(!cache.has(index))cache.set(index,await renderPage(index));
        return cache.get(index);
      };
      let state,error;
      try{
        const first=await pageAt(0);
        state=await work.send({printer,w,h,count:cycle,copies:Math.ceil(remaining/cycle),
                               remaining,pages:[first]},pageAt);
      }catch(e){error=e}
      const choice=work.finish(state,error,true);
      if(!choice)return;
      base=await choice;
    }
  }

  window.labelsPrint=async (root,a4=false)=>{
    if(active) return;
    active=true;
    const d=document.createElement('dialog');
    let staging;
    try {
      const pages=a4?(root.matches('.a4-page')?[root]:Array.from(root.querySelectorAll('.a4-page'))):Array.from(root.querySelectorAll('.lc-print-sheet'));
      if(!pages.length) throw Error('Нет страниц для печати');
      const first=pages[0];
      const [w,h]=a4?(first.classList.contains('is-landscape')?[297,210]:[210,297]):['w','h'].map(k=>Math.round(parseFloat(first.style.getPropertyValue('--sheet-'+k))));
      if(!(w>0 && h>0 && w<=297 && h<=297)) throw Error('Проверьте размер бумаги');
      if(!a4) {
        root.classList.add('lc-measure');
        root.style.setProperty('visibility','visible','important');
      } else {
        staging=document.createElement('div');
        staging.style.cssText='position:fixed;left:-10000px;top:0;pointer-events:none';
        document.querySelector('#lc-a4').append(staging);
      }
      d.id='lp'; d.setAttribute('aria-label','Печать'); d.setAttribute('data-html2canvas-ignore','');
      d.innerHTML=`<div><section><img alt="Предпросмотр" hidden><nav><button aria-label="Назад">←</button><span></span><button aria-label="Вперёд">→</button></nav></section>
        <section><b>Печать</b><div>`+(a4?'A4 · ':'')+w+' × '+h+` мм · 100%</div>
        <div class="dest">Принтер<button class="refresh" type="button">Обновить</button></div>
        <div class="devices" role="group" aria-label="Принтер"></div>
        <label>Копии<input type="number" min="1" max="99" step="1" value="1"></label>
        <output role="status">Подготовка…</output>
        <button class="send" disabled>Сохранить PDF</button><button class="cancel">Отмена</button></section></div>`;
      document.body.append(d);
      const q=s=>d.querySelector(s), devices=q('.devices'), refresh=q('.refresh'), copies=q('input'), send=q('.send'), cancel=q('.cancel'), info=q('output'), img=q('img');
      let selected='';
      const preference=a4?'labels.a4Printer':'labels.rollPrinter';
      if(root.printWarnings?.length){
        const note=document.createElement('div');
        note.className='warning';
        note.textContent='Код может не считаться — '+root.printWarnings[0]+(root.printWarnings.length>1?' (всего '+root.printWarnings.length+')':'');
        info.before(note);
      }
      const [prev,next]=d.querySelectorAll('nav button');
      let pos=0, busy=false, loading=true, connected=false, warning='', current;
      let dismiss;
      const done=new Promise(resolve=>{dismiss=resolve;d.onclose=()=>{if(!busy)dismiss()}});
      d.oncancel=e=>{if(busy)e.preventDefault()};
      cancel.onclick=()=>d.close();
      d.showModal();
      function controls(){
        prev.disabled=busy||loading||!pos;
        next.disabled=busy||loading||pos===pages.length-1;
        refresh.disabled=busy||!connected;
        copies.disabled=cancel.disabled=busy;
        for(const button of devices.children){
          button.disabled=busy||!connected;
          button.setAttribute('aria-pressed',String(button.dataset.name===selected));
        }
        send.disabled=busy||loading||!current||!connected;
        send.textContent=selected?'Печатать':'Сохранить PDF';
        q('span').textContent=(pos+1)+' из '+pages.length;
      }
      function status(msg,error=false){info.textContent=msg;info.classList.toggle('error',error)}
      function update(){
        controls();
        if(w>108 && /DA[\s_-]*220/i.test(selected)){
          send.disabled=true;
          return status('Для A4 нужен листовой принтер. DA220 печатает узкие этикетки.',true);
        }
        status(selected?'Страниц к печати — '+pages.length*Number(copies.value):warning||'Файл сохранится без открытия окна браузера.');
      }
      copies.oninput=update;
      // Keep only recent previews for this dialog. A full export must not
      // retain a second, unbounded set of page images.
      const previews=new Map();
      let previewSize=0;
      function remember(i,png){
        if(previews.has(i)||png.length>4000000)return;
        while(previews.size>=8||previewSize+png.length>4000000){
          const oldest=previews.keys().next().value;
          previewSize-=previews.get(oldest).length;
          previews.delete(oldest);
        }
        previews.set(i,png);
        previewSize+=png.length;
      }
      async function render(i){
        if(previews.has(i))return previews.get(i);
        let el=pages[i];
        if(a4){
          el=el.cloneNode(true);
          staging.replaceChildren(el);
          el.style.cssText+=';box-shadow:none!important;background-image:none!important;min-height:0!important;height:'+h+'mm!important;width:'+w+'mm!important;overflow:hidden!important';
          el.querySelectorAll('.is-selected').forEach(node=>node.classList.remove('is-selected'));
          await Promise.all([...el.querySelectorAll('img')].map(im=>im.decode()));
          if(el.scrollHeight>el.clientHeight+2)throw Error('Содержимое выходит за границы A4. Уменьшите его перед печатью.');
        }
        await document.fonts.ready;
        const canvas=document.createElement('canvas');
        canvas.width=w*8; canvas.height=h*8;
        const offset=axis=>a4?0:-(parseFloat(el.style.getPropertyValue('--print-offset-'+axis))||0);
        // html2canvas clones the entire document by default. Keep shared
        // styles and SVG filters, but skip the editor and other sheets.
        const top=a4?0:el.getBoundingClientRect().top-root.getBoundingClientRect().top;
        await window.html2canvas(el,{
          canvas,x:offset('x'),y:offset('y'),scale:8*25.4/96,
          backgroundColor:'#fff',logging:false,useCORS:true,removeContainer:true,
          ignoreElements(node){
            if(node.id==='root')return true;
            if(a4)return node===root;
            return node.id==='lc-a4'||(node.parentElement===root&&node!==el);
          },
          onclone(doc,sheet){
            // Preserve fractional CSS pixels from preceding labels. Without
            // this offset the rasterizer can round text and bars differently.
            if(top)sheet.parentElement.style.paddingTop=top+'px';
          }
        });
        return canvas.toDataURL('image/png');
      }
      async function preview(i){
        loading=true;pos=i;current=null;controls();status('Подготовка…');
        try{current=await render(pos);remember(pos,current);img.src=current;img.hidden=false}
        catch(e){img.hidden=true;status(e.message,true)}
        finally{loading=false;if(current)update();else controls()}
      }
      prev.onclick=()=>preview(pos-1);next.onclick=()=>preview(pos+1);
      send.onclick=async ()=>{
        if(send.disabled)return;
        const n=Number(copies.value);
        if(!Number.isInteger(n)||n<1||n>99||n*pages.length>1000)return status('Укажите от 1 до 99 копий, максимум 1000 страниц.',true);
        busy=true;controls();
        if(selected)d.close();
        if(!a4 && /DA[\s_-]*220(?!\d)/i.test(selected)){
          // Keep the original batch mounted while paused so even pages
          // not rendered yet still belong to this exact list.
          try{
            await printRoll(selected,w,h,n,pages.length,
              async i=>(i===pos?current:await render(i)).split(',')[1]);
          }finally{dismiss()}
          return;
        }
        const work=selected?ticket(n*pages.length,selected):null;
        try{
          const data=[];let size=0;
          for(let i=0;i<pages.length;i++){
            work?.check();
            if(i && work)await new Promise(r=>setTimeout(r,0));
            work?.check();
            status('Подготовка страницы '+(i+1)+' из '+pages.length);
            const png=i===pos?current:await render(i);
            size+=png.length;
            if(size>63000000)throw Error('Разделите задание на несколько частей.');
            data.push(png);
            work?.prepared((i+1)*n);
          }
          if(selected){
            const result=await work.send({printer:selected,w,h,copies:n,pages:data.map(s=>s.split(',')[1])});
            work.finish(result);
          }else{
            const orientation=w>h?'landscape':'portrait';
            const pdf=new window.jspdf.jsPDF({orientation,unit:'mm',format:[w,h],compress:true});
            for(let i=0;i<n*pages.length;i++){
              if(i)pdf.addPage([w,h],orientation);
              pdf.addImage(data[i%pages.length],'PNG',0,0,w,h,'p'+(i%pages.length),'FAST');
            }
            pdf.save(a4?'A4.pdf':'Этикетки.pdf');
          }
          if(!work)d.close();
          dismiss();
        }catch(e){
          if(work){work.finish(null,e);dismiss();return}
          status(e.message,true);busy=false;controls()
        }
      };
      preview(0);
      async function reload(){
        connected=false;controls();warning='';
        let names=[];
        try {names=(await api('printers')).printers}
        catch {warning='Не удалось получить список принтеров. Доступен PDF.'}
        if(!names.length&&!warning)warning='Windows не нашла принтеры. Можно сохранить PDF.';
        const saved=localStorage.getItem(preference);
        const choices=[...names,''];
        selected=choices.includes(saved)?saved:
          names.find(name=>!/pdf/i.test(name)&&(w<=108||!/DA[\s_-]*220/i.test(name)))||'';
        if(saved && !names.includes(saved)){
          selected='';warning='Выбранный принтер недоступен. Выберите другой или сохраните PDF.';
        }
        devices.replaceChildren();
        for(const name of choices){
          const button=document.createElement('button');
          button.type='button';button.dataset.name=name;button.textContent=name||'Сохранить в PDF';
          button.onclick=()=>{
            selected=name;localStorage.setItem(preference,name);update();
          };
          devices.append(button);
        }
        connected=true;
        if(current||loading)update();else controls();
        devices.querySelector('[aria-pressed=true]')?.scrollIntoView?.({block:'nearest'});
      }
      refresh.onclick=reload;reload();
      await done;
    } catch(e){alert(e.message)}
    finally{staging?.remove();d.remove();active=false}
  };
  window.print=()=>{
    if(active)return;
    if(document.body.classList.contains('lc-a4-open'))document.querySelector('#lc-a4 [data-act="print"]')?.click();
    else if(window.printCurrentLabel && document.querySelector('#print-root'))window.printCurrentLabel().catch(e=>alert(e.message));
    else alert('Дождитесь загрузки редактора.');
  };
  window.addEventListener('keydown',e=>{
    if((e.ctrlKey||e.metaKey)&&e.code==='KeyP'){e.preventDefault();e.stopImmediatePropagation();window.print()}
    if(active&&e.key==='Escape')e.stopImmediatePropagation();
  },true);
})();
