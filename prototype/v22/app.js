/* Offline interaction study. No system timers, operating-system input or background recording. */
(()=>{
'use strict'
const $=s=>document.querySelector(s)
const icons={
  "updown": "<path d=\"m7 9 5-5 5 5m-10 6 5 5 5-5\"/>",
  "down": "<path d=\"m6 9 6 6 6-6\"/>",
  "right": "<path d=\"m9 6 6 6-6 6\"/>",
  "help": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M9.1 9a3 3 0 1 1 4.7 2.5Q12 12.4 12 14m0 3v.15\"/>",
  "timer": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M12 7v5l3.7 2\"/>",
  "moon": "<path d=\"M21 14A9 9 0 0 1 10 3a9 9 0 1 0 11 11Z\"/>",
  "record": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><circle cx=\"12\" cy=\"12\" r=\"4\" fill=\"currentColor\"/>",
  "plus": "<path d=\"M5 12h14M12 5v14\"/>",
  "minus": "<circle cx=\"12\" cy=\"12\" r=\"8.5\"/><path d=\"M8.5 12h7\"/>",
  "more": "<path d=\"M5 12h.1M12 12h.1M19 12h.1\" stroke-width=\"3.4\"/>",
  "play": "<path d=\"M7 5a1 1 0 0 1 1.5-.88l12 7a1 1 0 0 1 0 1.76l-12 7A1 1 0 0 1 7 19Z\" fill=\"currentColor\"/>",
  "stop": "<rect x=\"5\" y=\"5\" width=\"14\" height=\"14\" rx=\"3\" fill=\"currentColor\"/>",
  "check": "<path d=\"m5 12 4.5 4.5L19 7\" stroke-width=\"2.5\"/>",
  "folder": "<path d=\"M3 7V5a1.5 1.5 0 0 1 1.5-1.5h5L12 6h7.5A1.5 1.5 0 0 1 21 7.5V18a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18V7zm0 2h18\"/>",
  "link": "<path d=\"m9 15 6-6m-4.5-3L12 4.5a5.3 5.3 0 0 1 7.5 7.5L18 13.5M13.5 18 12 19.5a5.3 5.3 0 0 1-7.5-7.5L6 10.5\"/>",
  "min": "<path d=\"M5 12h14\"/>",
  "max": "<rect x=\"5\" y=\"5\" width=\"14\" height=\"14\" rx=\"2\"/>",
  "close": "<path d=\"m5 5 14 14m0-14L5 19\"/>",
  "grip": "<path stroke-width=\"3\" d=\"M8 5h.1M16 5h.1M8 12h.1M16 12h.1M8 19h.1M16 19h.1\"/>",
  "mouse": "<rect x=\"5\" y=\"2\" width=\"14\" height=\"20\" rx=\"7\"/><path d=\"M12 6v4\"/>",
  "keyboard": "<rect x=\"2\" y=\"5\" width=\"20\" height=\"14\" rx=\"3\"/><path d=\"M6 9h.1M10 9h.1M14 9h.1M18 9h.1M6 12h.1M10 12h.1M14 12h.1M18 12h.1M9 15h6\"/>"
}
const guide=[
  [
    "单键连点",
    "鼠标左键 · 每 150 ms",
    "点“添加动作”录入按键，选择间隔。适合单机放置、重复确认。"
  ],
  [
    "持续按住",
    "W 持续按下",
    "选择“按住”，总开关停止时松开。适合模拟驾驶或长距离移动。"
  ],
  [
    "替换按键",
    "A → B",
    "点“绑定”，触发键填 A，输出填 B，选跟随按住。适合单机动作游戏改键。"
  ],
  [
    "按住连发",
    "X → X",
    "触发和输出都填 X，选按住连发。按住时重复，松开即停。"
  ],
  [
    "短连发",
    "X → X ×3",
    "选择短连发并设为 3 次。点一次完成三次点按。"
  ],
  [
    "组合动作",
    "侧键 → C + 右键",
    "在输出框依次录入 C、鼠标右键。用组合间隔控制先后。"
  ],
  [
    "录制回放",
    "3 秒准备 · F9 停止",
    "点“录制动作”，切到目标窗口。结束后点录制名称编辑或试放。"
  ]
]
const svg=name=>'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.75">'+icons[name]+'</svg>'
const safe=s=>String(s??'').replace(/[&<>"']/g,v=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[v]))
const disabled=v=>v?' disabled':''
const win=$('.window'), dialog=$('dialog'), area=$('#groups'), pop=$('#popup'), file=$('#file'),timer=$('#timer')
document.querySelectorAll('[data-icon]').forEach(b=>b.insertAdjacentHTML('afterbegin',svg(b.dataset.icon)))
function example(output='',interval=150,extra={}){
  return {output,interval,press:50,trigger:'',mode:'repeat',enabled:true,...extra}
}
const defaults=()=>({key:'F8',active:0,groups:[
  {name:'日常连点',rows:[example('鼠标左键'),example('Enter',2000)]},
  {name:'游戏按键',rows:[example('C + 鼠标右键',120,{trigger:'鼠标侧键 1',mode:'hold'})]},
  {name:'录制回放',folded:true,rows:[example('采集路线',1000,{recording:true,mode:'once',press:2453})]}
]})
let state=defaults(), running=false,recordAt=0,blank=false,deadline=0,toastTimer,undo=null,source=null,capture=null,before=null
const current=()=>state.groups[state.active],locked=()=>running||!!recordAt
const validRows=()=>current().rows.filter(r=>r.enabled&&r.output)
const storage='qingyun-web-preview-22'
function validate(d){
  if(!d||typeof d.key!=='string'||!d.key.trim()||!Array.isArray(d.groups)||!d.groups.length||!Number.isInteger(d.active)||!d.groups[d.active])throw Error('请选择 Web 原型导出的配置文件。')
  for(const g of d.groups){
    if(!g||typeof g.name!=='string'||!g.name.trim()||!Array.isArray(g.rows))throw Error('分组数据不完整。')
    for(const r of g.rows){
      if(!r||typeof r.output!=='string'||typeof r.trigger!=='string'||typeof r.enabled!=='boolean'||!['hold','repeat','once','burst'].includes(r.mode)||![r.interval,r.press].every(n=>Number.isInteger(n)&&n>=0&&n<=99999)||r.count!=null&&(!Number.isInteger(r.count)||r.count<1||r.count>999))throw Error('动作数据不完整。')
    }
  }
  return d
}
try{
  if(localStorage.getItem(storage))state=validate(JSON.parse(localStorage.getItem(storage)))
  if(localStorage.getItem(storage+'-backup'))before=validate(JSON.parse(localStorage.getItem(storage+'-backup')))
}catch{}
function save(){try{localStorage.setItem(storage,JSON.stringify(state))}catch{}}
function toast(msg,restore){
  const t=$('.toast')
  clearTimeout(toastTimer)
  undo=restore
  t.innerHTML=safe(msg)+(restore?'<button data-op="undo">撤销</button>':'')
  t.hidden=false
  toastTimer=setTimeout(()=>{t.hidden=true;undo=null},restore?10000:3000)
}
function mode(r){return ({repeat:'按住连发',hold:'跟随按住',burst:'短连发 ×'+(r.count||3),once:'单次触发'})[r.mode]}
function number(r,field,label,off){
  return '<label class="number'+(off?' disabled':'')+'">'+label+
   '<input type="number" aria-label="'+label+'（毫秒）" data-field="'+field+'" min="'+(field==='interval'&&!r.recording?1:0)+'" max="99999" value="'+r[field]+'"'+disabled(off)+'>ms</label>'
}
function row(r,i){
  const off=locked()||!r.enabled,held=r.mode==='hold',rep=['repeat','burst'].includes(r.mode)
  const bound=!!r.trigger
  let segment=bound?'<span>'+mode(r)+'</span>':
   (r.recording?[['once','单次'],['repeat','循环']]:[['repeat','间隔'],['hold','按住']]).map(([v,label])=>'<button data-op="'+v+'" class="'+(r.mode===v?'selected':'')+'" aria-pressed="'+(r.mode===v)+'"'+disabled(off)+'>'+label+'</button>').join('')
  const label=(bound?safe(r.trigger)+' <b>→</b> ':'')+safe(r.output||'未设置按键')
  return '<div class="row" data-i="'+i+'">'+
    '<span class="grip" draggable="'+!locked()+'" title="上下拖动排序">'+svg('grip')+'</span>'+
    '<button role="switch" class="switch" data-op="enable" aria-label="启用第 '+(i+1)+' 条动作" aria-checked="'+r.enabled+'"'+disabled(locked())+'></button>'+
    '<div class="segment">'+segment+'</div>'+
    '<button class="binding border" data-op="output" title="'+safe((bound?r.trigger+' → ':'')+r.output)+'"'+disabled(off)+'>'+svg(r.recording?'record':(r.trigger||r.output).includes('鼠标')?'mouse':'keyboard')+'<span>'+label+'</span></button>'+
    '<button data-op="bind" class="border bind '+(bound?'bound':'')+'"'+disabled(locked())+'>'+svg('link')+'绑定</button>'+
    number(r,'interval',r.recording?'等待':'间隔',off||!rep)+number(r,'press',r.recording?'时长':'持续',off||held||r.recording)+
    '<button data-op="remove" class="remove" aria-label="删除第 '+(i+1)+' 条动作" title="删除动作"'+disabled(locked())+'>'+svg('minus')+'</button></div>'
}
function group(g,index){
  const active=state.active===index
  return '<section class="group '+(active?'active':'')+'" data-g="'+index+'"><div class="head">'+
   '<button data-op="fold" aria-expanded="'+!g.folded+'" aria-label="折叠或展开'+safe(g.name)+'">'+svg(g.folded?'right':'down')+'</button>'+
   '<button class="name" data-op="select"'+disabled(!!recordAt)+'>'+safe(g.name)+'</button>'+
   (active?'<span class="checked">'+svg('check')+'当前组</span>':'')+
   '<span class="num">'+g.rows.length+' 项</span><button data-op="menu" title="管理动作组" aria-label="管理'+safe(g.name)+'"'+disabled(locked())+'>'+svg('more')+'</button></div>'+
   (g.folded?'':g.rows.length?g.rows.map(row).join(''):'<div class="empty"><button data-op="first"'+disabled(locked())+'>'+svg('plus')+'添加第一个动作</button></div>')+'</section>'
}
function summary(){
  const rows=validRows(), wait=rows.filter(r=>r.trigger).length
  $('#current').innerHTML=svg('folder')+'<small>当前组</small><span>'+safe(current().name)+'</span>'
  $('#counts').textContent='自动 '+(rows.length-wait)+'　绑定 '+wait
  let short=''
  area.querySelectorAll('.row').forEach(el=>{
    const g=Number(el.closest('[data-g]').dataset.g),r=state.groups[g].rows[el.dataset.i]
    const limited=r.enabled&&!!r.output&&!r.recording&&['repeat','burst'].includes(r.mode)&&r.interval<r.press+1
    const field=el.querySelector('.number')
    field.classList.toggle('limited',limited)
    field.title=limited?'持续时间限制了速度，最短周期 '+(r.press+1)+' ms':''
    if(limited&&g===state.active&&!short)short='第 '+(Number(el.dataset.i)+1)+' 行最短 '+(r.press+1)+' ms'
  })
  $('#status').textContent=recordAt?(Date.now()<recordAt?'准备录制':'模拟录制中'):running?(wait===rows.length?'等待触发':'模拟运行中'):short||'待机'
  $('#status').className=locked()?'run':short?'warn':''
}
function render(){
  const y=area.scrollTop
  area.innerHTML=state.groups.map(group).join('')
  area.scrollTop=y
  $('#key').textContent=state.key
  $('#start').innerHTML=svg(running?'stop':'play')+(running?'停止':'启动')
  $('#start').classList.toggle('stop',running)
  $('#start').disabled=!!recordAt
  $('#rec').disabled=running
  for(const op of ['add','new','file','hotkey','help'])$('[data-op="'+op+'"]').disabled=locked()
  summary();updateButtons();save()
}
function reveal(last=false){
  const g=$('.group.active')
  const target=last?g.querySelector('.row:last-child')||g:g.querySelector('.head')
  target.scrollIntoView({block:'nearest',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'})
}
function activate(g){
  if(g!==state.active){running=false;state.active=g}
  render()
}
function popup(b,entries){
  pop.innerHTML=entries.map(([op,text,off])=>'<button data-op="'+op+'" class="'+(op==='delete'?'danger':'')+'"'+disabled(off)+'>'+text+'</button>').join('')
  pop.dataset.g=b.closest('[data-g]')?.dataset.g??state.active
  pop.hidden=false
  const box=b.getBoundingClientRect(),size=pop.getBoundingClientRect()
  pop.style.left=Math.max(5,Math.min(innerWidth-size.width-6,box.left))+'px'
  pop.style.top=(box.bottom+size.height+10>innerHeight?box.top-size.height-4:box.bottom+4)+'px'
  pop.querySelector('button').focus()
}
function modal(title,body,ok,submit,wide=false){
  dialog.className=wide?'guide':''
  dialog.innerHTML='<div class="line"><h2 id="dlgtitle">'+safe(title)+'</h2><button type="button" data-op="cancel" aria-label="关闭对话框">'+svg('close')+'</button></div><form>'+body+
    '<div role="alert" class="error"></div><div class="ends">'+(submit?'<button type="button" data-op="cancel">取消</button>':'')+
    '<button class="primary" type="submit">'+safe(ok)+'</button></div></form>'
  const form=dialog.querySelector('form')
  form.onsubmit=e=>{
    e.preventDefault()
    try{if(submit&&submit(new FormData(form))===false)return}
    catch(err){dialog.querySelector('.error').textContent=err.message;return}
    dialog.close();render()
  }
  if(!dialog.open)dialog.showModal()
  const input=form.querySelector('input')
  if(input){input.focus();input.select()}
}
function help(){
  modal('你想怎么操作？','<p>桌面版用 '+safe(state.key)+' 启停当前组。自动动作立即运行，绑定动作等待触发。</p>'+
    guide.map(([n,x,t])=>'<div class="step"><div><b>'+n+'</b><small>'+x+'</small></div><p>'+t+'</p></div>').join('')+
    '<p><b>定时关机与黑屏</b>　在定时按钮上滚动、上下滑动或点击悬停时出现的箭头切换。也可以用 ↑ ↓ 切换。点击文字设置时间，再点倒计时取消。黑屏会停止连点，移动鼠标即可返回。</p>'+
    '<p>示例适用于允许自动化的单机游戏和日常操作。切换窗口前先停止。此网页只演示界面，不会向其他应用发送输入。</p>','知道了',null,true)
}
function naming(g,add){
  modal(add?'新建动作组':'重命名','<label>动作组名称<input id="name" name="name" maxlength="60" required value="'+safe(add?'':g.name)+'" placeholder="例如，日常采集"></label>',add?'新建':'保存',f=>{
    const name=f.get('name').trim()
    if(!name||state.groups.some(o=>(add||o!==g)&&o.name.toLowerCase()===name.toLowerCase()))throw Error('请填写不重复的名称。')
    if(add){state.groups.push({name,rows:[]});state.active=state.groups.length-1;requestAnimationFrame(()=>reveal())}
    else g.name=name
  })
}
function bind(r){
  const values=r.recording?[['once','单次触发'],['burst','指定次数'],['repeat','按住循环']]:[['hold','跟随按住'],['repeat','按住连发'],['burst','短连发'],['once','单次触发']]
  modal('绑定按键','<label>触发键<input name="trigger" value="'+safe(r.trigger)+'" required placeholder="例如 A 或鼠标侧键 1"></label>'+
   '<label>输出<input name="output" value="'+safe(r.output)+'" required placeholder="例如 B 或 C + 鼠标右键"'+(r.recording?' readonly':'')+'></label>'+
   '<label>执行方式<select name="mode">'+values.map(([v,t])=>'<option value="'+v+'"'+(v===r.mode&&r.trigger?' selected':'')+'>'+t+'</option>').join('')+'</select></label>'+
   '<label id="times">次数<input name="count" type="number" min="1" max="999" value="'+(r.count||3)+'"></label>'+
   '<p>网页中可直接填写按键名称，桌面版可直接按下键鼠录入。</p>'+
   (r.trigger?'<button type="button" class="danger" id="unbind">解除绑定</button>':''),'保存',f=>{
    const trigger=f.get('trigger').trim(),out=f.get('output').trim()
    if(!trigger||!out)throw Error('请填写触发键和输出。')
    if(trigger.toUpperCase()===state.key.toUpperCase()||state.groups.find(g=>g.rows.includes(r)).rows.some(o=>o!==r&&o.trigger.toUpperCase()===trigger.toUpperCase()))throw Error('触发键重复或占用了总启停键。')
    if(!r.trigger)r.previous=r.mode
    Object.assign(r,{trigger,output:out,mode:f.get('mode'),count:Number(f.get('count')||r.count||3)})
  })
  const select=dialog.querySelector('select')
  select.onchange=()=>{$('#times').hidden=select.value!=='burst';$('#times input').disabled=$('#times').hidden}
  select.onchange()
  if($('#unbind'))$('#unbind').onclick=()=>{r.trigger='';r.mode=r.previous||'repeat';dialog.close();render()}
}
function keyname(e){
  const k=e.key===' '?'Space':e.key.length===1?e.key.toUpperCase():e.key
  return [e.ctrlKey&&'Ctrl',e.altKey&&'Alt',e.shiftKey&&'Shift',e.metaKey&&'Win',k].filter(Boolean).join('+')
}
function captureKey(r){
  const hot=!r
  let val='',keys=[]
  modal(hot?'总启停快捷键':'录入动作','<div class="keybox">请按下键盘按键</div><p>'+(hot?'仅在网页获得焦点时响应，请避开系统快捷键。':'可连续输入组合，也可直接选择鼠标按键。')+'</p><div class="options">'+(hot?['F6','F7','F8','F10']:['鼠标左键','鼠标右键','鼠标中键','鼠标侧键 1','鼠标侧键 2']).map(s=>'<button type="button">'+s+'</button>').join('')+'</div>', '保存',()=>{
    if(!val)throw Error('请先录入按键。')
    if(hot)state.key=val
    else {r.output=val;r.recording=false}
  })
  const add=key=>{
    if(hot)keys=[key]
    else if(!keys.includes(key))keys.push(key)
    val=keys.join(' + ')
    $('.keybox').textContent=val
  }
  capture=add
  dialog.querySelectorAll('.options button').forEach(b=>b.onclick=()=>{add(b.textContent);dialog.querySelector('button.primary').focus()})
}
dialog.addEventListener('close',()=>capture=null)
function clock(sec){
  const h=Math.floor(sec/3600),m=Math.floor(sec/60)%60
  return (h?h+':':'')+[m,sec%60].map(t=>String(t).padStart(2,'0')).join(':')
}
function text(el,html){if(el.__last!==html){el.innerHTML=html;el.__last=html}}
function updateButtons(){
  const now=Date.now()
  const seq=recordAt?Math.ceil((recordAt-now)/1000):0
  text($('#rec'),svg('record')+(recordAt?(seq>0?seq+'s':'停止录制'):'录制动作'))
  if(recordAt&&seq<=0)$('#status').textContent='模拟录制 '+clock(Math.floor((now-recordAt)/1000))
  if(deadline&&now>=deadline){
    deadline=0;recordAt=0;running=false;render()
    toast('已模拟'+(blank?'黑屏':'关机')+'，电脑状态未改变')
    return
  }
  const action=blank?'黑屏':'关机'
  const title=deadline?action+' '+clock(Math.ceil((deadline-now)/1000)):'定时'+action
  timer.className=deadline?'on':blank?'blue':''
  timer.setAttribute('aria-label',(deadline?'取消':'')+title)
  timer.title=deadline?'点击取消定时'+action:'滚动或上下拖动切换关机与黑屏，点击设置时间'
  text(timer,'<span>'+(deadline?'':svg(blank?'moon':'timer'))+title+'</span>')
  $('#flip').hidden=!!deadline
}
function flip(direction=1){
  if(deadline||dialog.open)return
  blank=!blank
  updateButtons()
  if(!matchMedia('(prefers-reduced-motion:reduce)').matches)timer.firstChild.animate([{transform:'translateY('+direction*20+'px)',opacity:0},{transform:'translateY(0)',opacity:1}],{duration:165,easing:'cubic-bezier(.17,.8,.2,1)'})
}
let wheelTime=-1000,scrollDelta=0,swipe=null,skipClick=false
const wheel=$('.timer')
wheel.addEventListener('pointerleave',()=>scrollDelta=0)
wheel.addEventListener('wheel',e=>{
  if(e.ctrlKey||!e.deltaY)return
  e.preventDefault()
  if(deadline)return
  const now=performance.now()
  if(now-wheelTime>160||scrollDelta*e.deltaY<0)scrollDelta=0
  wheelTime=now
  if(Math.abs(scrollDelta)>=24)return
  scrollDelta+=e.deltaY*(e.deltaMode?24:1)
  if(Math.abs(scrollDelta)>=24)flip(e.deltaY<0?1:-1)
},{passive:false})
wheel.addEventListener('pointerdown',e=>{
  if(e.button!==0||!e.isPrimary)return
  skipClick=false
  const button=e.target.closest('button')
  swipe={y:e.clientY,id:e.pointerId,button,deadline}
  button.setPointerCapture(e.pointerId)
})
wheel.addEventListener('pointercancel',()=>swipe=null)
function checkSwipe(e){
  if(swipe&&!skipClick&&e.pointerId===swipe.id&&Math.abs(swipe.y-e.clientY)>=10){
    skipClick=true
    if(!swipe.deadline)flip(swipe.y>e.clientY?1:-1)
  }
}
wheel.addEventListener('pointermove',checkSwipe)
wheel.addEventListener('pointerup',e=>{
  if(!swipe||e.pointerId!==swipe.id)return
  checkSwipe(e)
  if(swipe.deadline!==deadline||document.elementFromPoint(e.clientX,e.clientY)?.closest('button')!==swipe.button)skipClick=true
  // A touch scroll can suppress the next synthesized click. Commit a clean tap
  // on release, then ignore a duplicate compatibility click for this pointer.
  if(e.pointerType==='touch'&&!skipClick){
    skipClick=true
    swipe.button.click()
  }
  swipe=null
})
function schedule(){
  if(deadline){deadline=0;updateButtons();toast('已取消定时任务');return}
  const name=blank?'黑屏':'关机'
  modal('定时'+name,'<p>在以下时间后'+(blank?'停止动作并进入空白屏保，移动鼠标即可返回。':'停止动作并请求 Windows 关机，请提前保存文件。')+'</p>'+
   '<div class="two"><label>小时<input name="h" type="number" min="0" max="168" required value="0"></label><label>分钟<input name="m" type="number" min="0" max="59" required value="30"></label></div>'+
   '<div class="options">'+[15,30,60,120].map(n=>'<button type="button" data-min="'+n+'">'+(n<60?n+' 分钟':n/60+' 小时')+'</button>').join('')+'</div>'+
   '<p>再次点击倒计时即可取消。网页预览只演示倒计时。</p>','开始'+name+'计时',f=>{
    const minutes=Number(f.get('h'))*60+Number(f.get('m'))
    if(minutes<1||minutes>10080)throw Error('请填写 1 分钟至 168 小时。')
    deadline=Date.now()+minutes*60000
  })
  dialog.querySelectorAll('[data-min]').forEach(b=>b.onclick=()=>{
    dialog.querySelector('[name=h]').value=Math.floor(b.dataset.min/60)
    dialog.querySelector('[name=m]').value=b.dataset.min%60
  })
}
function toggle(){
  if(recordAt)return record()
  if(!running){
    const rows=validRows()
    if(!rows.length)return toast('当前组没有启用且已设置的动作。')
    if(rows.some(r=>[r.output,r.trigger].some(v=>v.toUpperCase()===state.key.toUpperCase())))return toast('当前组占用了总启停键，请先改键。')
  }
  running=!running;render()
}
function record(){
  if(!recordAt){recordAt=Date.now()+3000;render();return}
  const time=Date.now()-recordAt
  recordAt=0
  if(time>0){
    current().folded=false
    current().rows.push(example('录制演示 '+(current().rows.filter(r=>r.recording).length+1),1000,{recording:true,mode:'once',press:Math.min(time,99999)}))
    toast('已添加时长示例，网页不会采集系统输入。')
  }else toast('已取消录制')
  render();reveal(true)
}
function importState(next,title){
  modal(title,'<p>将用 '+next.groups.length+' 组、'+next.groups.reduce((a,g)=>a+g.rows.length,0)+' 项动作替换当前 '+state.groups.length+' 组。可从底部菜单恢复替换前的配置。</p>','确认替换',()=>{
    before=structuredClone(state)
    try{localStorage.setItem(storage+'-backup',JSON.stringify(before))}catch{throw Error('无法备份，已取消替换。')}
    state=next;undo=null;$('.toast').hidden=true
    requestAnimationFrame(()=>reveal())
  })
}
file.onchange=async()=>{
  const item=file.files[0]
  if(!item)return
  try{
    const next=validate(JSON.parse(await item.text()))
    if(!locked())importState(next,'导入原型配置')
  }catch{toast('无法导入，请选择网页原型导出的有效 JSON。')}
  file.value=''
}
function exportState(){
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob([JSON.stringify(state,null,2)],{type:'application/json'}))
  a.download='轻云-Web原型配置.json';a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){pop.hidden=true;return}
  if(dialog.open){
    if(capture&&e.key!=='Tab'&&!e.repeat&&!['Control','Alt','Shift','Meta'].includes(e.key)){e.preventDefault();capture(keyname(e))}
    return
  }
  if(e.target.closest('.timer')&&['ArrowUp','ArrowDown'].includes(e.key)){e.preventDefault();if(!e.repeat)flip(e.key==='ArrowUp'?1:-1);return}
  if(e.target.tagName==='INPUT'||win.hidden||e.repeat)return
  if((recordAt&&e.key==='F9')||keyname(e)===state.key){e.preventDefault();toggle()}
})
document.addEventListener('click',e=>{
  const b=e.target.closest('button')
  if(!b||b.disabled){pop.hidden=true;return}
  const op=b.dataset.op,gi=Number(b.closest('[data-g]')?.dataset.g??state.active),g=state.groups[gi],ri=Number(b.closest('[data-i]')?.dataset.i),r=g?.rows[ri]
  const was=pop.__anchor===b&&!pop.hidden
  pop.hidden=true
  if(!op)return
  if(['timer','flip'].includes(op)&&e.detail&&skipClick)return
  if(op==='cancel')return dialog.close()
  if(op==='help')return help()
  if(op==='reopen'){win.hidden=false;$('.caption').hidden=false;$('.reopen').hidden=true;return}
  if(op==='close'||op==='minimize'){
    if(op==='close'){running=false;recordAt=deadline=0;render()}
    win.hidden=true;$('.caption').hidden=true;$('.reopen').hidden=false;return
  }
  if(op==='maximize'){win.classList.toggle('wide');return}
  if(op==='locate'){current().folded=false;render();return reveal()}
  if(op==='select')return activate(gi)
  if(op==='fold'){g.folded=!g.folded;render();return}
  if(op==='start')return toggle()
  if(op==='record')return record()
  if(op==='flip')return flip()
  if(op==='timer')return schedule()
  if(locked())return toast('请先停止运行。')
  if(op==='hotkey')return captureKey(null)
  if(op==='undo'&&undo){const fn=undo;undo=null;fn();$('.toast').hidden=true;render();return}
  if(op==='menu'||op==='file'){
    if(was)return
    pop.__anchor=b
    return popup(b,op==='menu'?[['rename','重命名'],['copy','复制组'],['delete','删除组',state.groups.length===1]]:[['import','导入原型配置…'],['export','导出原型配置…'],['restore','恢复上次替换前的配置…',!before],['reset','恢复示例…']])
  }
  if(op==='import')return file.click()
  if(op==='export')return exportState()
  if(op==='restore'&&before)return importState(structuredClone(before),'恢复配置')
  if(op==='reset')return importState(defaults(),'恢复示例')
  if(op==='new'||op==='rename')return naming(g,op==='new')
  if(op==='copy'){
    const copy=structuredClone(g)
    let suffix=1
    do{copy.name=g.name+' 副本'+(suffix===1?'':' '+suffix);suffix++}while(state.groups.some(o=>o.name===copy.name))
    state.groups.push(copy)
    activate(state.groups.length-1);reveal();return
  }
  if(op==='delete'&&state.groups.length>1)return modal('删除动作组','<p>确定删除“'+safe(g.name)+'”和其中的 '+g.rows.length+' 项动作吗？</p>','删除',()=>{
    const old=current()
    state.groups.splice(gi,1)
    state.active=Math.max(0,state.groups.indexOf(old))
    toast('已删除动作组',()=>{state.groups.splice(gi,0,g);state.active=gi})
  })
  if(op==='first'||op==='add'){
    if(op==='first')state.active=gi
    current().folded=false;current().rows.push(example())
    render();reveal(true);return
  }
  if(op==='output'&&r.recording)return modal('录制回放','<label>录制名称<input name="name" required maxlength="60" value="'+safe(r.output)+'"></label><p>原型示例时长 '+r.press+' ms。桌面版支持步骤编辑、试放、加速和还原。</p>','保存',f=>{r.output=f.get('name').trim()||r.output})
  if(op==='bind'||op==='output'&&r.trigger)return bind(r)
  if(op==='output')return captureKey(r)
  if(op==='remove'){
    g.rows.splice(ri,1)
    toast('已删除动作',()=>g.rows.splice(ri,0,r))
  }
  if(['enable','hold','repeat','once'].includes(op)){
    if(op==='enable')r.enabled=!r.enabled
    else r.mode=op
    // Preserve focus and keep the switch thumb mounted through its transition.
    const el=b.closest('.row')
    el.querySelector('.switch').setAttribute('aria-checked',r.enabled)
    el.querySelector('.binding').disabled=!r.enabled
    for(const mode of el.querySelectorAll('.segment button')){
      mode.disabled=!r.enabled
      mode.classList.toggle('selected',mode.dataset.op===r.mode)
      mode.setAttribute('aria-pressed',mode.dataset.op===r.mode)
    }
    for(const input of el.querySelectorAll('input')){
      input.disabled=!r.enabled||(input.dataset.field==='press'?r.mode==='hold'||r.recording:!['repeat','burst'].includes(r.mode))
      input.closest('label').classList.toggle('disabled',input.disabled)
    }
    summary();save();return
  }
  render()
})
document.addEventListener('input',e=>{
  const el=e.target
  if(!el.dataset.field||!el.value)return
  const r=state.groups[el.closest('[data-g]').dataset.g].rows[el.closest('[data-i]').dataset.i]
  r[el.dataset.field]=Math.max(+el.min,Math.min(+el.max,Math.round(Number(el.value)||0)))
  summary();save()
})
document.addEventListener('change',e=>{
  const el=e.target
  if(el.dataset.field){
    const r=state.groups[el.closest('[data-g]').dataset.g].rows[el.closest('[data-i]').dataset.i]
    el.value=r[el.dataset.field]
  }
})
area.addEventListener('dragstart',e=>{source=e.target.closest('.row');if(source)e.dataTransfer.setData('text/plain','row')})
area.addEventListener('dragover',e=>{
  const row=e.target.closest('.row')
  if(!locked()&&row&&source&&row.parentNode===source.parentNode){e.preventDefault();area.querySelector('.drop')?.classList.remove('drop');row.classList.add('drop')}
})
area.addEventListener('drop',e=>{
  const row=e.target.closest('.row')
  if(!row||!source||row.parentNode!==source.parentNode||locked())return
  e.preventDefault()
  const rows=state.groups[row.parentNode.dataset.g].rows
  rows.splice(Number(row.dataset.i),0,rows.splice(Number(source.dataset.i),1)[0]);render()
})
area.addEventListener('dragend',()=>{area.querySelector('.drop')?.classList.remove('drop');source=null})
area.addEventListener('scroll',()=>pop.hidden=true)
window.addEventListener('resize',()=>pop.hidden=true)
setInterval(updateButtons,250)
render();reveal()
})()
