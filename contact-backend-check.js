(() => {
  'use strict';
  if (new URL(location.href).searchParams.get('delivery-check') !== '1') return;
  let form=document.querySelector('#contact-form');
  if(!form){
    form=document.createElement('form');
    const target=document.querySelector('main')||document.body;
    const label=document.createElement('label');
    label.textContent='Delivery check: sample enquiry only';
    const send=document.createElement('button');
    send.type='submit'; send.textContent='Send test enquiry';
    form.append(label,send);
    target.append(form);
  }
  const button=form.querySelector('button[type=submit], input[type=submit], button:not([type])');
  if(!button)return;
  const status=document.createElement('p');
  status.setAttribute('role','status');
  status.className='form-status';
  form.prepend(status);

  const ref='17fd27f7-5138-4806-94bf-1ccd2e746c31';
  const payload = {
    site:'transcontinental-int.com', kind:'contact', inquiryId:ref,
    name:'Wholewren QA', email:'fixture@example.test',
    message:'Synthetic website contact test. No reply needed.'
  };
  form.removeAttribute('data-ops-form');
  form.removeAttribute('action');
  form.addEventListener('submit',sendCheck,true);
  form.noValidate=true;
  const values={name:payload.name,first:'Wholewren',last:'QA',email:payload.email,phone:'',subject:'Website delivery test',message:payload.message,comments:payload.message,client:''};
  for (const control of Array.from(form.elements)) {
    if(control===button)continue;
    if(control.matches('textarea,input:not([type=hidden]):not([type=checkbox])')) {
      control.value=Object.hasOwn(values,control.name||control.id)?values[control.name||control.id]:'';
      control.readOnly=true;
    } else { control.disabled=true; }
  }
  const banner=document.createElement('p');
  banner.className='note';banner.textContent='Delivery check: fictional fields only. This does not send a customer enquiry.';
  form.prepend(banner);
  const challenge=document.createElement('div');status.before(challenge);
  button.textContent='Send test enquiry';
  const turnstileReady=new Promise(resolve=>{
    const script=document.createElement('script');
    script.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
    script.onload=()=>resolve(window.turnstile||null);
    script.onerror=()=>resolve(null);
    document.head.append(script);
  });

  async function sendCheck(event){
    event.preventDefault();
    event.stopImmediatePropagation();
    if(button.disabled)return;
    let widget=null,timer;
    button.disabled=true;
    button.setAttribute('aria-busy','true');
    status.textContent='Checking this test…';
    try {
      const cf=await Promise.race([turnstileReady,new Promise(resolve=>{timer=setTimeout(()=>resolve(null),12000);})]);
      clearTimeout(timer);
      if(!cf)throw Error('Verification did not load.');
      const turnstileToken=await new Promise((resolve,reject)=>{
        const failure=()=>reject(Error('Verification did not finish.'));
        timer=setTimeout(failure,90000);
        widget=cf.render(challenge,{
          sitekey:'0x4AAAAAAG5QMCdHiihB0rko',action:'tcl_contact',appearance:'interaction-only',execution:'execute',
          callback:resolve,'error-callback':failure,'expired-callback':failure,'timeout-callback':failure
        });
        cf.execute(widget);
      });
      clearTimeout(timer);
      status.textContent='Sending the fictional enquiry…';
      const response=await fetch('https://contact-relay-check.marksheininwork.workers.dev/contact',{
        method:'POST',headers:{'Content-Type':'application/json'},credentials:'omit',
        body:JSON.stringify({...payload,turnstileToken}),signal:AbortSignal.timeout(42000)
      });
      const receipt=await response.json().catch(()=>({code:'gateway_'+response.status}));
      if(!response.ok||receipt.ok!==true||receipt.inquiryId!==ref)throw Error('No confirmed receipt'+(receipt.code?' ('+receipt.code+')':'')+'.');
      status.textContent='Test enquiry accepted. Reference: '+ref;
    } catch (error) {
      status.textContent=(error instanceof Error?error.message:'No confirmed receipt.')+' This was only a test.';
    } finally {
      clearTimeout(timer);
      if(widget!==null)try{window.turnstile?.remove(widget);}catch{}
      button.disabled=false;
      button.removeAttribute('aria-busy');
    }
  }
})();
