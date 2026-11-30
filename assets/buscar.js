(function(){
  var q=document.getElementById('q'), ul=document.getElementById('resultados'); if(!q||!ul) return;
  function norm(s){ return (s||'').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,''); }
  var idx=(window.INDICE||[]).map(function(a){ return Object.assign({n: norm(a.t+' '+a.k+' '+a.c)}, a); });
  function esc(s){ return s.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }
  function pintar(){
    var t=norm(q.value).trim(); if(!t){ ul.hidden=true; ul.innerHTML=''; return; }
    var pal=t.split(/\s+/), r=idx.filter(function(a){ return pal.every(function(p){ return a.n.indexOf(p)>-1; }); });
    ul.innerHTML = r.length ? r.map(function(a){ return '<li><a href="'+a.u+'">'+esc(a.t)+'<small>'+esc(a.c)+' · '+esc(a.r)+'</small></a></li>'; }).join('')
                            : '<li class="vacio">No encontramos artículos sobre «'+esc(q.value)+'». Escribinos y te ayudamos.</li>';
    ul.hidden=false;
  }
  q.addEventListener('input', pintar);
  q.addEventListener('keydown', function(e){ if(e.key==='Enter'){ var a=ul.querySelector('a'); if(a) location.href=a.getAttribute('href'); } if(e.key==='Escape'){ q.value=''; pintar(); } });
  document.addEventListener('click', function(e){ if(!e.target.closest('.buscar')) ul.hidden=true; });
  document.addEventListener('keydown', function(e){ if(e.key==='/' && document.activeElement!==q){ e.preventDefault(); q.focus(); } });
})();
