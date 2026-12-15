// Run with node test_resume.cjs. No printer or browser required.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const source=fs.readFileSync(__dirname+'/app/print.js','utf8');
const parts=source.slice(source.indexOf('  async function api('),source.indexOf('  function setupRollControls('))
  +source.slice(source.indexOf('  function ticket('),source.indexOf('  window.labelsPrint='));
let card;
class Element {
  children=new Map();
  setAttribute(){}
  querySelector(selector){
    if(!this.children.has(selector))this.children.set(selector,new Element());
    return this.children.get(selector);
  }
  remove(){if(card===this)card=null}
}
const document={
  createElement:()=>new Element(),
  body:{append:element=>{card=element}},
  getElementById:()=>card
};
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function until(fn){
  for(let i=0;i<200;i++){
    if(fn())return;
    await wait(5);
  }
  throw Error('Timed out waiting for ticket');
}
let timers=new Set();
function schedule(callback,ms){
  const timer=setTimeout(()=>{timers.delete(timer);callback()},ms);
  timer.unref();
  timers.add(timer);
  return timer;
}
let jobs=[],current,printed=[],renders=[];
const reply=x=>new Response(JSON.stringify(x));
async function fetch(url,options){
  const route=url.split('/').pop(),id=options.headers['X-Print-Id'];
  const body=options.body&&JSON.parse(options.body);
  if(route==='usb-print'){
    assert.ok(!jobs.some(j=>j.id===id),'a continuation needs its own job ID');
    const job=current={...body,id,printed:0};
    jobs.push(job);
    return new Promise(resolve=>{job.resolve=resolve});
  }
  assert.equal(current.id,id);
  if(route==='usb-page'){
    assert.equal(body.index,current.pages.length);
    current.pages.push(body.png);
    return reply({stage:'accepted'});
  }
  if(route==='usb-cancel'){
    current.stopping=true;
    return reply({stage:'usb',usb:true,printed:current.printed});
  }
  if(route==='usb-status'){
    return reply({stage:'usb',usb:true,printed:current.printed});
  }
  throw Error(route);
}
const printRoll=vm.runInNewContext(parts+'\nprintRoll',{document,crypto,DOMException,fetch,
  setTimeout:schedule,clearTimeout,AbortSignal});
const q=s=>card.querySelector(s);
function complete(n,stage='cancelled',sent=n){
  assert.ok(n<=current.remaining);
  for(let i=0;i<n;i++)printed.push(current.pages[i%current.count]);
  current.resolve(reply({stage,printed:n,sent,usb:true}));
}
async function stop(n){
  q('.stop').onclick();
  await until(()=>current.stopping);
  // Acknowledgement of the in-flight label arrives after cancel.
  complete(n);
  await until(()=>q('.resume').onclick);
}
const render=async i=>{renders.push(i);return 'ABC'[i]};
async function main(){
  const running=printRoll('TSC DA220',58,40,2,3,render);
  await until(()=>current?.pages.length===3);
  assert.deepEqual(current.pages,['A','B','C']);
  await stop(2);
  assert.equal(q('b').textContent,'2 из 6');
  assert.equal(q('.resume').hidden,false);
  const resume=q('.resume').onclick;
  resume();resume();
  await until(()=>jobs.length===2&&current.pages.length===3);
  assert.equal(current.remaining,4);
  assert.deepEqual(current.pages,['C','A','B']);
  assert.equal(q('b').textContent,'2 из 6');
  await stop(2);
  assert.equal(q('b').textContent,'4 из 6');
  q('.resume').onclick();
  await until(()=>jobs.length===3&&current.pages.length===2);
  assert.deepEqual(current.pages,['B','C']);
  assert.equal(current.remaining,2);
  complete(2,'done');
  await running;
  assert.equal(q('b').textContent,'6 из 6');
  assert.equal(q('span').textContent,'Напечатано');
  assert.equal(printed.join(''),'ABCABC');
  assert.deepEqual(renders,[0,1,2]);

  const one=printRoll('TSC DA220',58,40,50,1,render);
  await until(()=>jobs.length===4);
  await stop(12);
  q('.resume').onclick();
  await until(()=>jobs.length===5);
  assert.equal(current.copies,38);
  assert.equal(current.remaining,38);
  await stop(0);
  assert.equal(q('b').textContent,'12 из 50');
  q('.stop').onclick();
  await one;
  assert.equal(card,null);
  assert.equal(jobs.length,5);

  const early=printRoll('TSC DA220',58,40,2,1,render);
  q('.stop').onclick();
  await until(()=>q('.resume').onclick);
  assert.equal(jobs.length,5);
  q('.resume').onclick();
  await until(()=>jobs.length===6);
  assert.equal(current.remaining,2);
  complete(2,'done');
  await early;

  const uncertain=printRoll('TSC DA220',58,40,2,1,render);
  await until(()=>jobs.length===7);
  complete(0,'cancelled',1);
  await uncertain;
  assert.ok(!q('.resume').onclick,'cannot safely repeat an unconfirmed label');
  // The user's stopped 2/10 card should stay until one of the two choices.
  const ticket10=printRoll('TSC DA220',58,40,10,1,render);
  await until(()=>jobs.length===8);
  await stop(2);
  assert.equal(q('b').textContent,'2 из 10');
  assert.equal(q('.resume').hidden,false);
  assert.equal(q('.stop').textContent,'Завершить');
  assert.match(q('small').textContent,/Осталось 8.*№ 3/);
  const paused=card;
  await wait(5650);
  assert.equal(card,paused,'a stopped card must not disappear on a timer');
  q('.resume').onclick();
  await until(()=>jobs.length===9);
  assert.equal(current.copies,8);
  assert.equal(current.remaining,8);
  assert.equal(q('b').textContent,'2 из 10');
  complete(8,'done');
  await ticket10;
  assert.equal(q('b').textContent,'10 из 10');
  console.log('OK: 2/10 -> paused after 5.65 s -> 8 remaining -> 10/10');
  console.log('OK: order, copies, counts, double click, finish, early stop, unknown outcome');
}
main().catch(e=>{console.error(e);process.exitCode=1});
