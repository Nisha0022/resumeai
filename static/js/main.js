/* ResumeAI — main.js (complete) */

/* ── SPLASH ──────────────────────────────────────────── */
(function(){
  var splash=document.getElementById('splash');
  if(!splash)return;
  var fill=document.getElementById('spFill');
  var pct=document.getElementById('spPct');
  var p=0;
  var iv=setInterval(function(){
    p+=Math.random()*18+6;
    if(p>=100){p=100;clearInterval(iv);}
    fill.style.width=p+'%';
    pct.textContent=Math.floor(p)+'%';
    if(p>=100)setTimeout(function(){
      splash.classList.add('hide');
      setTimeout(function(){splash.remove();},650);
    },300);
  },70);
})();

/* ── SIDEBAR ─────────────────────────────────────────── */
var _togBtn=document.getElementById('tog');
if(_togBtn)_togBtn.addEventListener('click',function(){
  document.getElementById('sidebar').classList.toggle('open');
});

/* ── API ─────────────────────────────────────────────── */
async function apiFetch(url,method,body){
  method=method||'GET';
  var opts={method:method,headers:{}};
  if(body){opts.headers['Content-Type']='application/json';opts.body=JSON.stringify(body);}
  try{
    var r=await fetch(url,opts);
    var d=await r.json();
    if(!r.ok&&!d.error)d.error='Something went wrong.';
    return d;
  }catch(e){return{success:false,error:'Network error. Is the server running?'};}
}

/* ── TOAST ───────────────────────────────────────────── */
function showToast(msg,type){
  type=type||'info';
  var box=document.getElementById('toastBox');
  if(!box)return;
  var icons={success:'fa-circle-check',error:'fa-circle-xmark',info:'fa-circle-info'};
  var clsm={success:'ts',error:'te',info:'ti2'};
  var t=document.createElement('div');
  t.className='toast '+(clsm[type]||'ti2');
  t.innerHTML='<i class="fa-solid '+(icons[type]||'fa-circle-info')+' ti"></i>'+
    '<span class="tm">'+escHtml(msg)+'</span>'+
    '<button class="tc2" onclick="rmToast(this.parentElement)"><i class="fa-solid fa-xmark"></i></button>';
  box.appendChild(t);
  setTimeout(function(){rmToast(t);},4500);
}
function rmToast(el){
  if(!el||!el.parentElement)return;
  el.classList.add('out');
  setTimeout(function(){if(el.parentElement)el.remove();},220);
}

/* ── LOADER ──────────────────────────────────────────── */
function showLoad(txt){
  var el=document.getElementById('loaderTxt');
  var ov=document.getElementById('loader');
  if(el)el.textContent=txt||'Processing…';
  if(ov)ov.style.display='flex';
}
function hideLoad(){
  var ov=document.getElementById('loader');
  if(ov)ov.style.display='none';
}

/* ── MODAL ───────────────────────────────────────────── */
function openModal(title,bodyHTML,footHTML){
  document.getElementById('moTitle').textContent=title;
  document.getElementById('moBody').innerHTML=bodyHTML;
  document.getElementById('moFoot').innerHTML=footHTML||
    '<button class="btn btn-g" onclick="closeModal()">Close</button>';
  document.getElementById('modal').style.display='flex';
  document.body.style.overflow='hidden';
}
function closeModal(){
  document.getElementById('modal').style.display='none';
  document.body.style.overflow='';
}
var _modal=document.getElementById('modal');
if(_modal)_modal.addEventListener('click',function(e){if(e.target===this)closeModal();});
document.addEventListener('keydown',function(e){if(e.key==='Escape')closeModal();});

/* ── COLLAPSE ────────────────────────────────────────── */
function toggleClp(btn){
  var body=btn.nextElementSibling;
  var chv=btn.querySelector('.chv');
  var open=body.style.display!=='none';
  body.style.display=open?'none':'block';
  if(chv)chv.classList.toggle('op',!open);
}

/* ── HELPERS ─────────────────────────────────────────── */
function escHtml(s){
  if(s===null||s===undefined)return'';
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function escAttr(s){
  return String(s||'').replace(/&/g,'&amp;').replace(/'/g,'&#39;').replace(/"/g,'&quot;');
}
function initials(n){
  if(!n)return'?';
  return n.trim().split(/\s+/).map(function(w){return w[0]||'';}).join('').substring(0,2).toUpperCase()||'?';
}
function badgeCls(s){
  return s>=70?'badge bg':s>=50?'badge ba':'badge br';
}
function recCls(r){
  if(!r)return'rp';
  if(r.indexOf('Strong')>=0)return'rp rps';
  if(r.indexOf('Moderate')>=0)return'rp rpm';
  return'rp rpw';
}
function scoreCls(s){
  return s>=70?'gn':s>=50?'am':'rd';
}