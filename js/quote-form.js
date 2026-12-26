(() => {
  'use strict';
  const form=document.querySelector('form[data-live-quote]');
  if(!form)return;
  const button=form.querySelector('button[type=submit]'),status=form.querySelector('[data-quote-status]'),challenge=form.querySelector('[data-quote-challenge]'),card=form.closest('.form-card'),receipt=card.querySelector('[data-quote-receipt]');
  if(!button||!status||!challenge||!receipt)return;
  const endpoint='https://contact-relay-check.marksheininwork.workers.dev/live-quote',sitekey='0x4AAAAAAG5QMCdHiihB0rko',action='tcl_quote';
  const limits={first:100,last:100,company:120,phone:40,email:254,service:30,origin:120,destination:120,product:1000,quantity:100,specifications:200,notes:1000,consent:3};
  let pending,verification,loader,busy=false;
  const read=()=>{let f=new FormData(form);return Object.fromEntries(Object.keys(limits).map(k=>[k,String(f.get(k)||'').trim()]));};
  function load(){if(window.turnstile)return Promise.resolve(window.turnstile);if(!loader)loader=new Promise(resolve=>{const script=document.createElement('script');const fail=()=>{script.remove();loader=null;resolve(null);};const timer=setTimeout(fail,12000);script.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';script.async=true;script.onload=()=>{clearTimeout(timer);resolve(window.turnstile||null);};script.onerror=()=>{clearTimeout(timer);fail();};document.head.append(script);});return loader;}
  function dispose(e){if(!e)return;clearTimeout(e.timer);if(e.widget!=null)try{e.cf.remove(e.widget)}catch{}if(verification===e)verification=null;}
  function prepare(){if(verification&&!verification.failed&&(!verification.issuedAt||Date.now()-verification.issuedAt<240000))return verification;dispose(verification);let e={cf:null,widget:null,failed:false,issuedAt:0,timer:null};verification=e;e.promise=(async()=>{e.cf=await load();if(!e.cf)throw Error('Verification unavailable');let token=await new Promise((resolve,reject)=>{const fail=()=>{e.failed=true;reject(Error('Verification did not complete'));};e.timer=setTimeout(fail,90000);e.widget=e.cf.render(challenge,{sitekey,action,appearance:'interaction-only',execution:'execute',callback:t=>{e.issuedAt=Date.now();resolve(t)},'error-callback':fail,'expired-callback':fail,'timeout-callback':fail});e.cf.execute(e.widget);});clearTimeout(e.timer);return token;})().catch(()=>{e.failed=true;dispose(e);return null;});return e;}
  // Advance through the existing wizard; send only from the final step.
  function validate(){const steps=[...form.querySelectorAll('.step')];for(let i=0;i<steps.length;i++){const invalid=[...steps[i].querySelectorAll('input,select,textarea')].find(x=>!x.checkValidity());if(invalid){if(steps[i].hidden){for(let j=0;j<steps.length;j++)steps[j].hidden=i!==j;const label=card.querySelector('[data-step-title]');if(label)label.textContent='Step '+(i+1)+' of 3';card.querySelectorAll('.steps li').forEach((l,j)=>l.classList.toggle('on',j<=i));}invalid.reportValidity();return false;}}return true;}
  async function submit(event){if(event.target!==form)return;event.preventDefault();event.stopImmediatePropagation();if(busy)return;
    const steps=form.querySelectorAll('.step');if(steps[2].hidden){let b=[...form.querySelectorAll('[data-go]')].find(x=>!x.closest('.step').hidden&&Number(x.dataset.go)>Array.from(steps).indexOf(x.closest('.step'))+1);if(b)b.click();return;}
    if(form.elements['_honey'].value){status.textContent='Request not sent.';return;}
    if(!validate())return;let quote=read();
    if(!quote.first||quote.consent!=='yes'||!['Wood Products','Metal Products'].includes(quote.service)||!(/^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/).test(quote.email)||quote.phone&&!(/^[+0-9(). x#-]{3,40}$/i).test(quote.phone)||Object.entries(limits).some(([k,v])=>quote[k].length>v)){status.textContent='Check your details and consent before submitting.';return;}
    const data={site:'transcontinental-int.com',kind:'quote',name:quote.first,email:quote.email,company:quote.company,phone:quote.phone,message:'TCL trading quote request',consent:'yes',honeypot:'',quote};
    const snapshot=JSON.stringify(data);if(!pending||pending.snapshot!==snapshot)pending={snapshot,id:crypto.randomUUID()};let id=pending.id,e;
    busy=true;button.disabled=true;button.setAttribute('aria-busy','true');status.textContent='Step 1 of 3: Verifying…';
    try{e=prepare();let token=await e.promise;if(!token||e.failed||Date.now()-e.issuedAt>=240000)throw Error('Verification incomplete');if(verification===e)verification=null;status.textContent='Step 2 of 3: Saving and sending…';
      const r=await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},credentials:'omit',body:JSON.stringify({...data,inquiryId:id,turnstileToken:token}),signal:AbortSignal.timeout(45000)});const result=await r.json().catch(()=>null);if(!r.ok||result?.ok!==true||result.inquiryId!==id)throw Error('Receipt not confirmed');
      status.textContent='';receipt.textContent='Step 3 of 3: Confirmed. Reference: '+id;card.classList.add('sent');card.querySelector('[data-quote-confirm-heading]').focus();pending=null;
    }catch{status.textContent='Delivery wasn’t confirmed. Your request is still here. Try again or contact the company directly. Reference: '+id;}
    finally{dispose(e);busy=false;button.disabled=false;button.removeAttribute('aria-busy');}
  }
  document.addEventListener('submit',submit,true);
  form.addEventListener('focusin',e=>{if(e.target.name!=='_honey')prepare();},{once:true});
  card.querySelector('[data-again]')?.addEventListener('click',()=>{status.textContent='';receipt.textContent='';pending=null;});
  button.disabled=false;
})();
