
const v=document.getElementById('player'), yt=document.getElementById('ytplayer');
document.querySelectorAll('.seek').forEach(b=>b.addEventListener('click',()=>{
  if(v){v.currentTime=+b.dataset.t; v.play();}
  else if(yt){yt.src=yt.dataset.src+'?rel=0&autoplay=1&start='+(+b.dataset.t);}
  window.scrollTo({top:0,behavior:'smooth'});}));
const s=document.getElementById('share');
if(s)s.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(location.href);s.textContent='Copied!'}catch(e){s.textContent=location.href}});
