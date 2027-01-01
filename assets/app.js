// Copy buttons for code blocks
document.querySelectorAll('pre').forEach(pre=>{
  const b=document.createElement('button');b.className='copy';b.textContent='Copy';
  b.onclick=()=>{navigator.clipboard.writeText(pre.innerText.replace(/^Copy\n?/,'')).then(()=>{b.textContent='Copied';setTimeout(()=>b.textContent='Copy',1200)})};
  pre.appendChild(b);
});

function syncHeaderHeight(){
  const header=document.querySelector('header.top');
  if(!header) return;
  document.documentElement.style.setProperty('--header-h', header.getBoundingClientRect().height+'px');
  const nav=document.getElementById('site-nav');
  if(nav && nav.classList.contains('open')){
    document.documentElement.style.setProperty('--menu-top', Math.ceil(nav.offsetTop)+'px');
  }
}
syncHeaderHeight();
window.addEventListener('resize', syncHeaderHeight);

// Compact phone menu
(function(){
  const btn=document.querySelector('.menu-btn');
  const nav=document.getElementById('site-nav');
  const bar=document.querySelector('.bar');
  if(!btn||!nav) return;
  function setOpen(open){
    btn.setAttribute('aria-expanded', open?'true':'false');
    nav.classList.toggle('open', open);
    if(bar) bar.classList.toggle('menu-open', open);
    const header=document.querySelector('header.top');
    if(header) header.classList.toggle('menu-open', open);
    document.body.classList.toggle('menu-open', open);
    syncHeaderHeight();
  }
  btn.addEventListener('click',()=>setOpen(btn.getAttribute('aria-expanded')!=='true'));
  nav.addEventListener('click',e=>{if(e.target.closest('a')) setOpen(false)});
  document.addEventListener('keydown',e=>{
    if(e.key!=='Escape') return;
    if(btn.getAttribute('aria-expanded')!=='true') return;
    setOpen(false);
    btn.focus();
  });
  window.addEventListener('resize',()=>{
    if(window.matchMedia('(min-width:901px)').matches) setOpen(false);
  });
})();

// Desktop nav groups: close others when one opens, and close on Escape.
// Phone groups stay open so every page link is reachable from the Menu.
(function(){
  const groups=[...document.querySelectorAll('.nav-group')];
  if(!groups.length) return;
  const phone=window.matchMedia('(max-width:900px)');
  function syncGroups(){
    groups.forEach(g=>{ g.open=phone.matches; });
    syncHeaderHeight();
  }
  groups.forEach(g=>{
    g.addEventListener('toggle',()=>{
      if(phone.matches){
        if(!g.open) g.open=true;
        return;
      }
      if(!g.open) return;
      groups.forEach(other=>{if(other!==g) other.open=false});
      syncHeaderHeight();
    });
  });
  document.addEventListener('click',e=>{
    if(phone.matches) return;
    if(e.target.closest('.nav-group')) return;
    groups.forEach(g=>{g.open=false});
  });
  document.addEventListener('keydown',e=>{
    if(e.key!=='Escape' || phone.matches) return;
    const open=groups.find(g=>g.open);
    groups.forEach(g=>{g.open=false});
    const trigger=open?open.querySelector('summary'):null;
    if(trigger) trigger.focus();
  });
  syncGroups();
  phone.addEventListener('change', syncGroups);
})();

// Keep the desktop table of contents open; collapse it on phones
(function(){
  const panel=document.querySelector('.toc-panel');
  if(!panel) return;
  const mq=window.matchMedia('(min-width:901px)');
  function sync(){ panel.open=mq.matches; }
  sync();
  mq.addEventListener('change', sync);
})();

// Table of contents highlight
const links=[...document.querySelectorAll('aside.toc a')];
if(links.length){
  const map=new Map();
  links.forEach(a=>{
    const id=a.getAttribute('href').slice(1);
    if(!map.has(id)) map.set(id,[]);
    map.get(id).push(a);
  });
  const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){links.forEach(l=>l.classList.remove('on'));(map.get(e.target.id)||[]).forEach(a=>a.classList.add('on'))}})},{rootMargin:'-20% 0px -70% 0px'});
  document.querySelectorAll('main h2[id]').forEach(h=>io.observe(h));
}
// Site search (index built by build.py)
const input=document.getElementById('q'),box=document.getElementById('results');
if(input&&window.SEARCH_INDEX){
  input.addEventListener('input',()=>{
    const t=input.value.trim().toLowerCase();
    if(t.length<2){box.style.display='none';return}
    const words=t.split(/\s+/);
    const hits=window.SEARCH_INDEX.filter(e=>words.every(w=>(e.t+' '+e.x).toLowerCase().includes(w))).slice(0,12);
    box.innerHTML=hits.length?hits.map(h=>`<a href="${h.u}"><b>${h.t}</b><small>${h.p}</small></a>`).join(''):'<a>No matches</a>';
    box.style.display='block';
  });
  document.addEventListener('click',e=>{if(!e.target.closest('.search'))box.style.display='none'});
  document.addEventListener('keydown',e=>{
    if(e.key==='/'&&document.activeElement!==input){
      e.preventDefault();
      const header=document.querySelector('header.top');
      if(header) header.classList.add('search-open');
      const sbtn=document.querySelector('.search-btn');
      if(sbtn) sbtn.setAttribute('aria-expanded','true');
      input.focus();
      syncHeaderHeight();
    }
  });
}
(function(){
  const sbtn=document.querySelector('.search-btn');
  const header=document.querySelector('header.top');
  const input=document.getElementById('q');
  if(!sbtn||!header||!input) return;
  function setSearch(open){
    header.classList.toggle('search-open', open);
    sbtn.setAttribute('aria-expanded', open?'true':'false');
    if(open) input.focus();
    syncHeaderHeight();
  }
  sbtn.addEventListener('click',()=>setSearch(!header.classList.contains('search-open')));
  document.addEventListener('keydown',e=>{
    if(e.key!=='Escape' || !header.classList.contains('search-open')) return;
    if(document.querySelector('.menu-btn') && document.querySelector('.menu-btn').getAttribute('aria-expanded')==='true') return;
    setSearch(false);
    sbtn.focus();
  });
})();
// Glossary filter
const gf=document.getElementById('gfilter');
if(gf){gf.addEventListener('input',()=>{const t=gf.value.toLowerCase();document.querySelectorAll('.gloss dt').forEach(dt=>{const dd=dt.nextElementSibling;const m=(dt.textContent+dd.textContent).toLowerCase().includes(t);dt.classList.toggle('hide',!m);dd.classList.toggle('hide',!m)})})}

// Loops page: expand / collapse all
(function(){
  var o=document.getElementById('loops-open'), c=document.getElementById('loops-close');
  if(!o||!c) return;
  function set(v){ document.querySelectorAll('details.loop').forEach(function(d){ d.open=v; }); }
  o.addEventListener('click',function(){set(true)}); c.addEventListener('click',function(){set(false)});
  if(location.hash){ var t=document.querySelector(location.hash); if(t&&t.tagName==='DETAILS') t.open=true; }
})();
