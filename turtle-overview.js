(() => {
 const buttons=[...document.querySelectorAll('[data-lang]')];
 const items=[...document.querySelectorAll('[data-en][data-it]')];
 function setLang(lang){
  document.documentElement.lang=lang;
  items.forEach(el=>{el.textContent=el.dataset[lang]});
  buttons.forEach(b=>b.classList.toggle('active',b.dataset.lang===lang));
  try{localStorage.setItem('portfolio-language',lang)}catch(e){}
 }
 buttons.forEach(b=>b.addEventListener('click',()=>setLang(b.dataset.lang)));
 let lang='en';try{lang=localStorage.getItem('portfolio-language')||'en'}catch(e){}
 setLang(lang);
})();