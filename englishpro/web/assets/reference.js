'use strict';
// This module follows app.js and uses its escaped rendering and authenticated API.
const REF={data:null,owner:null,category:'regular',query:'',offset:0,recall:false,knownOnly:'all',revealed:new Set(),known:new Set()};
const refStep=25;
function refStoreKey(){return 'englishpro:reference:v1:'+S.user.id+':'+S.user.username;}
function refSave(){try{localStorage.setItem(refStoreKey(),JSON.stringify([...REF.known]));}catch{/* browser storage may be unavailable */}}
function refLoad(){
  const owner=refStoreKey();if(REF.owner===owner)return;
  REF.owner=owner;REF.category='regular';REF.query='';REF.offset=0;REF.recall=false;REF.knownOnly='all';REF.revealed.clear();REF.known=new Set();REF.data=null;
  try{const saved=JSON.parse(localStorage.getItem(owner)||'[]');if(Array.isArray(saved))REF.known=new Set(saved.filter(x=>typeof x==='string'));}catch{/* use session memory */}
}
function refEntries(){
  const q=REF.query.trim().toLocaleLowerCase();
  return REF.data.tables.flatMap(t=>(REF.category==='all'||REF.category===t.id)?t.rows.map((r,i)=>({t,r,key:t.id+':'+i})):[]).filter(({t,r,key})=>(!q||[t.title,...r].join(' ').toLocaleLowerCase().includes(q))&&(REF.knownOnly==='all'||(REF.knownOnly==='known')===REF.known.has(key)));
}
function refCount(){const ids=new Set(REF.data.tables.flatMap(t=>t.rows.map((_,i)=>t.id+':'+i)));return [...REF.known].filter(x=>ids.has(x)).length;}
function refGrid(){
  const results=refEntries();REF.offset=Math.max(0,Math.min(REF.offset,Math.floor(Math.max(results.length-1,0)/refStep)*refStep));
  const page=results.slice(REF.offset,REF.offset+refStep),groups=new Map();
  for(const x of page){if(!groups.has(x.t.id))groups.set(x.t.id,[]);groups.get(x.t.id).push(x);}
  const tables=[...groups.values()].map(entries=>{
    const t=entries[0].t;
    return `<section class="ref-section stack"><div><h2>${esc(t.title)}</h2><p class="muted">${esc(t.description)}</p></div><div class="ref-scroll" tabindex="0" role="region" aria-label="${esc(t.title)}"><table class="ref-table"><thead><tr>${t.columns.map(c=>`<th scope="col">${esc(c)}</th>`).join('')}<th scope="col">Hafalan</th></tr></thead><tbody>${entries.map(({r,key})=>{
      const hidden=REF.recall&&!REF.revealed.has(key);const known=REF.known.has(key);
      return `<tr>${r.map((v,i)=>{const tag=i===0?'th':'td';return `<${tag}${i===0?' scope="row"':''}>${hidden&&t.answers.includes(i)?'<span class="ref-hidden" aria-label="Jawaban disembunyikan">— — —</span>':esc(v)}</${tag}>`}).join('')}<td><div class="ref-actions">${REF.recall?`<button type="button" class="btn secondary" data-ref-reveal="${esc(key)}">${hidden?'Lihat':'Sembunyikan'}</button>`:''}<label class="ref-known"><input type="checkbox" data-ref-known="${esc(key)}" ${known?'checked':''}> Hafal</label></div></td></tr>`;
    }).join('')}</tbody></table></div></section>`;
  }).join('');
  return `<div class="row between"><span class="fine" role="status">${results.length?fmt(REF.offset+1):0}–${fmt(Math.min(REF.offset+refStep,results.length))} dari ${fmt(results.length)} entri</span><span class="badge good">${fmt(refCount())} / ${fmt(REF.data.total)} ditandai hafal</span></div>${tables||empty('Tidak ada entri yang cocok. Ubah pencarian atau filter.')}<div class="pager"><button type="button" class="btn secondary" data-ref-page="prev" ${REF.offset===0?'disabled':''}>Sebelumnya</button><span class="fine">Halaman ${Math.floor(REF.offset/refStep)+1} / ${Math.max(1,Math.ceil(results.length/refStep))}</span><button type="button" class="btn secondary" data-ref-page="next" ${REF.offset+refStep>=results.length?'disabled':''}>Berikutnya</button></div>`;
}
function refRefresh(focusSelector){const target=$('#ref-results');if(!target)return;target.innerHTML=refGrid();if(focusSelector)target.querySelector(focusSelector)?.focus({preventScroll:true});}
async function referencePage(){
  refLoad();const data=await api('/reference');REF.data=data;
  return `<div class="hero"><div class="stack"><div class="eyebrow">Quick reference · English / Indonesia</div><h1>Reference Library</h1><p>Hafalkan kosakata, bentuk kata kerja, pola grammar dan frasa siap pakai melalui tabel ringkas. Gunakan mode hafalan untuk menguji ingatanmu.</p></div><div><div class="big">${fmt(data.total)}</div><div>entri · ${data.tables.length} kategori</div></div></div>${notice()}<section class="panel stack" aria-label="Reference filters"><div class="ref-filters"><label class="field">Kategori<select id="ref-category">${opts([['all','Semua kategori'],...data.tables.map(t=>[t.id,t.title+' ('+t.rows.length+')'])],REF.category)}</select></label><label class="field">Cari kata, arti, atau contoh<input type="search" id="ref-query" placeholder="Contoh: went, pergi, mine" value="${esc(REF.query)}"></label><label class="field">Status hafalan<select id="ref-status">${opts([['all','Semua'],['unknown','Belum hafal'],['known','Sudah hafal']],REF.knownOnly)}</select></label></div><div class="row between"><div class="row"><label class="ref-known"><input type="checkbox" id="ref-recall" ${REF.recall?'checked':''}> Mode hafalan (sembunyikan jawaban)</label><button type="button" class="btn secondary" id="ref-clear">Reset filter</button></div><span class="fine">Tanda hafal tersimpan di browser ini, bukan di akun cloud.</span></div></section><section class="panel stack" id="ref-results" aria-label="Tabel referensi">${refGrid()}</section>`;
}
document.addEventListener('input',e=>{if(S.page!=='reference'||e.target.id!=='ref-query')return;REF.query=e.target.value;REF.offset=0;REF.revealed.clear();refRefresh();});
document.addEventListener('change',e=>{
  if(S.page!=='reference')return;const x=e.target;
  if(x.id==='ref-category'){REF.category=x.value;REF.offset=0;REF.revealed.clear();refRefresh();}
  else if(x.id==='ref-status'){REF.knownOnly=x.value;REF.offset=0;refRefresh();}
  else if(x.id==='ref-recall'){REF.recall=x.checked;REF.revealed.clear();refRefresh();}
  else if(x.dataset.refKnown){const key=x.dataset.refKnown;if(x.checked)REF.known.add(key);else REF.known.delete(key);refSave();refRefresh('[data-ref-known="'+key+'"]');}
});
document.addEventListener('click',e=>{
  if(S.page!=='reference')return;const b=e.target.closest('button');if(!b)return;
  if(b.dataset.refReveal){const key=b.dataset.refReveal;if(REF.revealed.has(key))REF.revealed.delete(key);else REF.revealed.add(key);refRefresh('[data-ref-reveal="'+key+'"]');}
  else if(b.dataset.refPage){REF.offset+=b.dataset.refPage==='next'?refStep:-refStep;REF.revealed.clear();refRefresh('[data-ref-page="'+b.dataset.refPage+'"]');}
  else if(b.id==='ref-clear'){REF.query='';REF.category='regular';REF.knownOnly='all';REF.recall=false;REF.offset=0;REF.revealed.clear();$('#ref-query').value='';$('#ref-category').value='regular';$('#ref-status').value='all';$('#ref-recall').checked=false;refRefresh();}
});
