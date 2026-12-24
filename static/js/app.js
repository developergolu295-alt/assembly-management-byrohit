const $=id=>document.getElementById(id);
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function showImage(src,title){$('modalImg').src=src;$('modalCaption').textContent=title;$('imageModal').classList.add('open')}
document.addEventListener('keydown',e=>{if(e.key==='Escape')$('imageModal')?.classList.remove('open')});
let agenda=[];
async function loadAgenda(){try{agenda=(await(await fetch('/api/program')).json()).items||[];renderAgenda()}catch{}}
function renderAgenda(){let box=$('agendaList');if(!box)return;box.innerHTML='';let total=0;agenda.forEach((x,i)=>{total+=Number(x.duration)||0;let row=document.createElement('div');row.className='agenda-item';row.innerHTML=`<span class="num">${String(i+1).padStart(2,'0')}</span><div class="details"><b>${esc(x.title)}</b><small>${esc(x.person||'Presenter not assigned')} · ${x.duration} min</small></div><button title="Move up" onclick="moveAgenda(${i},-1)">↑</button><button title="Move down" onclick="moveAgenda(${i},1)">↓</button><button title="Delete" onclick="removeAgenda(${i})">×</button>`;box.appendChild(row)});if(!agenda.length)box.innerHTML='<div class="empty-state"><b>No program items yet</b><p>Add your prayer, thought, news, pledge and performances.</p></div>';$('agendaTotal').textContent=`Estimated total: ${total} minutes`}
function addAgenda(){let title=$('newTitle').value.trim();if(!title)return alert('Please enter a program item.');agenda.push({id:String(Date.now()),title,person:$('newPerson').value.trim(),duration:Math.max(1,Math.min(180,Number($('newDuration').value)||3))});$('newTitle').value='';$('newPerson').value='';renderAgenda()}
function moveAgenda(i,d){let j=i+d;if(j<0||j>=agenda.length)return;[agenda[i],agenda[j]]=[agenda[j],agenda[i]];renderAgenda()}
function removeAgenda(i){agenda.splice(i,1);renderAgenda()}
async function saveAgenda(){let r=await fetch('/api/program',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items:agenda})});if(r.ok){$('agendaTotal').textContent+=' · Saved';setTimeout(renderAgenda,1200)}}
if($('agendaList'))loadAgenda();
let timer=180,interval=null;
function updateTimer(){if($('timerDisplay'))$('timerDisplay').textContent=String(Math.floor(timer/60)).padStart(2,'0')+':'+String(timer%60).padStart(2,'0')}
function resetTimer(){clearInterval(interval);interval=null;timer=Math.max(1,Math.min(10800,Number($('timerMinutes')?.value)||3))*60;updateTimer();if($('timerButton'))$('timerButton').textContent='▶ Start'}
function toggleTimer(){if(interval){clearInterval(interval);interval=null;$('timerButton').textContent='▶ Resume'}else{if(timer<=0)resetTimer();$('timerButton').textContent='Ⅱ Pause';interval=setInterval(()=>{timer--;updateTimer();if(timer<=0){clearInterval(interval);interval=null;$('timerButton').textContent='▶ Start';alert('Time is up!')}},1000)}}
$('timerMinutes')?.addEventListener('change',resetTimer);if($('timerDisplay'))resetTimer();
let scriptSave;
async function saveScript(){if(!$('scriptArea'))return;let r=await fetch('/api/script',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({script:$('scriptArea').value})});if(r.ok){let j=await r.json();$('scriptStatus').textContent='Saved at '+j.saved;$('scriptStatus').style.color='#65ad88'}}
$('scriptArea')?.addEventListener('input',()=>{$('scriptStatus').textContent='Saving…';clearTimeout(scriptSave);scriptSave=setTimeout(saveScript,1200)});
function insertScript(t){let a=$('scriptArea'),s=a.selectionStart,e=a.selectionEnd;a.value=a.value.slice(0,s)+t+a.value.slice(e);a.focus();a.selectionStart=a.selectionEnd=s+t.length;a.dispatchEvent(new Event('input'))}
let announcements=[];
if($('announcementList')){announcements=[...$('announcementList').querySelectorAll('.announcement p')].map(x=>x.textContent);renderAnnouncements()}
function renderAnnouncements(){let box=$('announcementList');if(!box)return;box.innerHTML='';announcements.forEach((t,i)=>{let row=document.createElement('div');row.className='announcement';row.innerHTML=`<span>◉</span><p>${esc(t)}</p><button onclick="removeAnnouncement(${i})">×</button>`;box.appendChild(row)});if(!announcements.length)box.innerHTML='<div class="empty-state"><b>No announcements prepared</b><p>Add your first school bulletin note above.</p></div>'}
async function saveAnnouncements(){await fetch('/api/announcements',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items:announcements})})}
function addAnnouncement(){let t=$('announcementInput').value.trim();if(!t)return;announcements.push(t);$('announcementInput').value='';renderAnnouncements();saveAnnouncements()}
function removeAnnouncement(i){announcements.splice(i,1);renderAnnouncements();saveAnnouncements()}
function updateChecks(){let boxes=[...document.querySelectorAll('#checkList input[type=checkbox]')],done=boxes.filter(x=>x.checked).length,total=boxes.length;if($('checkCount'))$('checkCount').textContent=`${done} / ${total} COMPLETE`;if($('checkProgress'))$('checkProgress').style.width=(total?done/total*100:0)+'%';if($('checkMessage'))$('checkMessage').textContent=done===total?'All set—your assembly is ready!':'A calm, prepared start makes all the difference.';fetch('/api/checklist',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items:boxes.map(x=>({id:x.dataset.id,title:x.nextElementSibling.nextElementSibling.querySelector('b').textContent,done:x.checked}))})}
document.querySelectorAll('#checkList input[type=checkbox]').forEach(x=>x.addEventListener('change',updateChecks));if($('checkList'))updateChecks();
function resetChecks(){document.querySelectorAll('#checkList input[type=checkbox]').forEach(x=>x.checked=false);updateChecks()}
async function saveSchool(){let r=await fetch('/api/school',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:$('schoolName').value})});if(r.ok){alert('School name saved!');location.reload()}}
