// Evidence-led materials, not surveyed quarry coordinates or reconstructed supply routes.
const materialsMap=new Map(MATERIALS.records.map(record=>[record.id,record]));
const originLabels={documented:'Documented source locality or region',likely:'Likely source locality or region',unknown:'Origin not established','not-applicable':'Quarry origin not applicable'};
const kindLabels={stone:'Stone','non-stone':'Non-stone','natural-in-situ':'Natural / in place',mixed:'Mixed materials',unclassified:'Material type not resolved'};
const transportLabels={documented:'Documented transport context',proposed:'Proposed or inferred movement (not a verified route)','modern-relocation':'Documented modern relocation','in-situ':'In-place material context','natural-process':'Natural geological process (not hauling)'};
const materialLabels={documented:'Documented material',interpretive:'Interpretive identification',unknown:'Material not established'};
function materialLinks(items){return items.filter((x,i)=>items.findIndex(y=>y.url===x.url)===i).map(x=>`<a href="${escapeHtml(x.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(x.label)} ↗</a>`).join('')}
function materialBody(id){
 const record=materialsMap.get(id);
 if(!record)return '<p class="material-muted">No reviewed material record in this release. Material or provenance may be known elsewhere; absence here is not evidence of absence.</p>';
 const intro=`<p class="material-context">${escapeHtml(record.context)}</p><p class="material-muted">Scope: ${escapeHtml(record.scope)}. Source-linked context, not a measured quarry map or inferred transport route.</p>`;
 if(!record.claims.length)return intro+'<p class="material-muted">The reviewed references do not establish a supported material claim.</p><div class="material-sources">'+materialLinks(record.reviewSources)+'</div>';
 const claims=record.claims.map(c=>`<article class="material-claim"><h4>${escapeHtml(c.material)}</h4><p>${escapeHtml(c.use)}</p><span class="material-badge">${escapeHtml(kindLabels[c.kind])} · ${escapeHtml(materialLabels[c.evidence])}</span><dl><dt>${escapeHtml(originLabels[c.origin.status])}</dt><dd>${c.origin.locality?'<strong>'+escapeHtml(c.origin.locality)+'</strong> · ':''}${escapeHtml(c.origin.note)}</dd></dl><div class="material-sources">${materialLinks([...c.sources,...(c.origin.sources||[])])}</div></article>`) .join('');
 const t=record.transport;
 const movement=t?`<aside class="material-movement"><h4>${escapeHtml(transportLabels[t.status])}</h4><p>${escapeHtml(t.description)}</p><div class="material-sources">${materialLinks(t.sources)}</div></aside>`:'<p class="material-muted">No transport route or method is claimed in this record.</p>';
 return intro+claims+movement;
}
function materialDetails(id){
 const record=materialsMap.get(id),summary=record?(record.claims.length?record.claims.length+' sourced material claims':'Reviewed · not established'):'Not yet reviewed';
 return `<details class="materials-panel"><summary><span>Materials &amp; origins</span><small>${escapeHtml(summary)}</small></summary><div class="materials-body">${materialBody(id)}</div></details>`;
}
