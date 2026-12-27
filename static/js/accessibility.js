// Accessibility toggles + UI labels + text-to-speech + voice input.
// Scheme *content* language is server-side (?lang= / ss-lang cookie);
// this file keeps the top-bar labels and all voice behaviour.
(function(){
  const root=document.documentElement;
  if(localStorage.getItem('ss-large')==='1') root.classList.add('large-text');
  if(localStorage.getItem('ss-contrast')==='1') root.classList.add('high-contrast');
  const lang=localStorage.getItem('ss-lang')||document.cookie.match(/ss-lang=(\w+)/)?.[1]||'en';
  document.querySelectorAll('[data-lang-select]').forEach(s=>s.value=lang);

  const I18N={
    welcome:{en:"Government Benefits, Made Simple for Everyone",hi:"सरकारी लाभ, हर किसी के लिए आसान",mr:"शासकीय लाभ, प्रत्येकासाठी सोपे",kok:"सरकारी फायदे, सगळ्यांक खातीर सोपें"},
    find:{en:"Find Government Schemes",hi:"सरकारी योजनाएँ खोजें",mr:"शासकीय योजना शोधा",kok:"सरकारी येवजणो सोदात"},
    check:{en:"Check My Eligibility",hi:"मेरी पात्रता जाँचें",mr:"माझी पात्रता तपासा",kok:"म्हजी पात्रता तपासात"},
    browse:{en:"Browse All Schemes",hi:"सभी योजनाएँ देखें",mr:"सर्व योजना पहा",kok:"सगळयो येवजणो पळयात"},
  };
  function applyLangLabels(l){
    document.querySelectorAll('[data-i18n]').forEach(el=>{
      const k=el.dataset.i18n; if(I18N[k]&&I18N[k][l]) el.textContent=I18N[k][l];
    });
    document.querySelectorAll('[data-lang-select]').forEach(s=>s.value=l);
  }
  applyLangLabels(lang);

  function bind(id,key,cls){
    const b=document.getElementById(id); if(!b) return;
    const sync=()=>b.setAttribute('aria-pressed', root.classList.contains(cls)?'true':'false');
    sync();
    b.addEventListener('click',()=>{
      root.classList.toggle(cls);
      localStorage.setItem(key, root.classList.contains(cls)?'1':'0'); sync();
    });
  }
  bind('btn-large-text','ss-large','large-text');
  bind('btn-contrast','ss-contrast','high-contrast');

  // Language select: persist (localStorage + cookie) and reload with ?lang=
  // so scheme explanations render in that language server-side.
  document.querySelectorAll('[data-lang-select]').forEach(s=>s.addEventListener('change',e=>{
    const l=e.target.value;
    localStorage.setItem('ss-lang',l);
    document.cookie=`ss-lang=${l}; path=/; max-age=31536000; samesite=lax`;
    const u=new URL(location.href); u.searchParams.set('lang',l);
    location.href=u.toString();
  }));

  const statusEl=document.getElementById('voice-status');
  function announce(msg){ if(statusEl) statusEl.textContent=msg; }

  // --- Read Aloud (Web Speech API; works per-section via data-read-aloud="elementId") ---
  const langMap={en:'en-IN',hi:'hi-IN',mr:'mr-IN',kok:'en-IN'};
  function speak(text){
    if(!('speechSynthesis' in window)){
      announce('Sorry, reading aloud is not supported in this browser. Please read the text, or try Chrome/Edge.');
      alert('Sorry, your browser does not support reading aloud. Please try Chrome or Edge.'); return;
    }
    window.speechSynthesis.cancel();
    const u=new SpeechSynthesisUtterance(text);
    u.lang=langMap[localStorage.getItem('ss-lang')||lang]||'en-IN';
    u.rate=0.92;
    u.onstart=()=>announce('Reading aloud… press Stop to stop.');
    u.onend=()=>announce('');
    window.speechSynthesis.speak(u);
  }
  document.querySelectorAll('[data-read-aloud]').forEach(btn=>{
    btn.addEventListener('click',()=>{
      const target=document.getElementById(btn.dataset.readAloud);
      speak(target ? target.innerText : document.body.innerText);
    });
  });
  document.getElementById('btn-stop')?.addEventListener('click',()=>{
    window.speechSynthesis&&speechSynthesis.cancel(); announce('Stopped.');
  });

  // --- Voice input (speech recognition where supported; text fallback always shown) ---
  const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SR){ document.querySelectorAll('.voice-unsupported').forEach(e=>e.classList.remove('d-none')); }
  document.querySelectorAll('[data-voice-input]').forEach(btn=>{
    btn.addEventListener('click',()=>{
      if(!SR){
        announce('Voice is not supported in this browser. Please type instead.');
        alert('Sorry, voice input is not supported in this browser. Please type your answer, or try Chrome/Edge.'); return;
      }
      const r=new SR();
      r.lang=langMap[localStorage.getItem('ss-lang')||lang]||'en-IN';
      r.interimResults=false;
      const original=btn.innerHTML;
      btn.innerHTML='<i class="bi bi-mic-fill"></i> Listening… speak now'; btn.disabled=true;
      announce('Listening… speak now, for example your age or the scheme you want.');
      const done=()=>{ btn.innerHTML=original; btn.disabled=false; };
      r.onresult=e=>{
        const text=e.results[0][0].transcript.trim();
        const input=document.getElementById(btn.dataset.voiceInput);
        announce('You said: '+text);
        if(input){
          if(input.tagName==='SELECT'){
            const opt=[...input.options].find(o=>o.text.toLowerCase().includes(text.toLowerCase())||text.toLowerCase().includes(o.text.toLowerCase()));
            if(opt) input.value=opt.value||opt.text;
          }
          else if(input.type==='number'){ const m=text.match(/\d+/); input.value=m?m[0]:''; }
          else { input.value=text; if(btn.dataset.voiceSubmit && input.form) input.form.submit(); }
        }
      };
      r.onend=done;
      r.onerror=ev=>{ done(); announce('Could not hear clearly'+(ev.error==='not-allowed'?' (microphone permission denied)':'')+'. Please type your answer, or try again in a quiet place.'); };
      try{ r.start(); }catch(_){ done(); }
    });
  });

  // First-time guide dismiss (remembered on this device only)
  const guide=document.getElementById('first-guide');
  if(guide && localStorage.getItem('ss-guide-dismissed')==='1') guide.classList.add('d-none');
  document.getElementById('guide-dismiss')?.addEventListener('click',()=>{
    guide?.classList.add('d-none'); localStorage.setItem('ss-guide-dismissed','1');
  });

  // Simple / Official language toggle on scheme pages
  document.querySelectorAll('[data-simple-toggle]').forEach(btn=>{
    btn.addEventListener('click',()=>{
      const wrap=document.getElementById(btn.dataset.simpleToggle); if(!wrap) return;
      const simple=wrap.classList.toggle('show-simple');
      btn.textContent=simple?'Show Official Language':'Show Simple Language';
      btn.setAttribute('aria-pressed', simple?'true':'false');
      wrap.querySelectorAll('.official-text').forEach(e=>e.classList.toggle('d-none',simple));
      wrap.querySelectorAll('.simple-text').forEach(e=>e.classList.toggle('d-none',!simple));
    });
  });
})();
