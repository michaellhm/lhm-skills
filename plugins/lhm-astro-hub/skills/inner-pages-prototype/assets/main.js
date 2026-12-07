/* inner-pages-prototype behaviour: mobile menu, planned-link notice, prototype-only contact form. No inline scripts. */
(function(){
  var toggle=document.querySelector('.menu-toggle');
  var nav=document.getElementById('site-nav');
  if(toggle&&nav){
    toggle.addEventListener('click',function(){
      var open=toggle.getAttribute('aria-expanded')==='true';
      toggle.setAttribute('aria-expanded',String(!open));
      nav.classList.toggle('open',!open);
    });
    document.addEventListener('keydown',function(e){
      if(e.key==='Escape'&&nav.classList.contains('open')){nav.classList.remove('open');toggle.setAttribute('aria-expanded','false');toggle.focus();}
    });
  }
  /* Same behaviour as the homepage: links to pages not yet built start with "/" and show a notice instead of a 404. */
  document.querySelectorAll('a[href^="/"]').forEach(function(a){
    a.addEventListener('click',function(e){e.preventDefault();alert('Prototype link. Planned page: '+a.getAttribute('href'));});
  });
  /* Contact form: prototype only. Nothing is sent anywhere. */
  var form=document.getElementById('contact-form');
  if(form){
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var st=document.getElementById('cf-status');
      if(st){st.textContent='Prototype form: your message has not been sent. On the live site this will go to the clinic.';}
    });
  }
})();
