'use strict';
// Seeded deterministic synthetic dataset: 80 filers, one seed bundle each. No real data.
const fs=require('node:fs'),path=require('node:path');
const {compute}=require('../src/tax-table.cjs');
let s=343;const rnd=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648;};
const pick=a=>a[Math.floor(rnd()*a.length)];
function monthDate(idx,day){const y=2025+Math.floor(idx/12),m=String(idx%12+1).padStart(2,'0');return `${y}-${m}-${String(day).padStart(2,'0')}T09:00:00-08:00`;}
function rec(id,acct,at,fields){return {id,account_id:acct,created_at:at,updated_at:at,history:[{at,action:'seeded'}],...fields};}
const outDir=path.join(__dirname,'..','dataset','seeds');fs.mkdirSync(outDir,{recursive:true});
const counts={filers:0,documents:0,returns:0,amended:0,extensions:0,notices:0,refunds:0};
for(let i=1;i<=80;i++){
  const acct='taxfile-filer-'+String(i).padStart(3,'0'),person='person-filer-'+String(i).padStart(3,'0');
  const status=pick(['single','married_joint','head_of_household']);
  const taxYear=i%2?2024:2025, base=(i-1)%24;
  const docs=['W-2','1099-NEC','1099-INT'].map((type,j)=>{
    const at=monthDate((base+j*3)%24,1+((i+j)%27));
    return rec('document-'+(j+1),acct,at,{type,tax_year:taxYear,payer:'Synthetic Payer '+(j+1),
      amount_cents:type==='W-2'?4000000+Math.floor(rnd()*6000000):Math.floor(rnd()*1500000),
      withholding_cents:type==='W-2'?500000+Math.floor(rnd()*700000):0,received_at:at,status:'imported',asset_id:null});
  });
  const income=docs.reduce((a,d)=>a+d.amount_cents,0),wh=docs.reduce((a,d)=>a+d.withholding_cents,0);
  const filedAt=monthDate(base,15);
  const calc=compute({income_cents:income,withholding_cents:wh,filing_status:status});
  const ret=rec('return-1',acct,filedAt,{tax_year:taxYear,status:'accepted',filing_status:status,
    document_ids:docs.map(d=>d.id),deductions_cents:0,credits_cents:0,income_cents:income,withholding_cents:wh,
    ...calc,stale:false,filed_at:filedAt,accepted_at:filedAt,confirmation_id:'conf-'+i,rejection_reason:null,
    deadline:(taxYear+1)+'-04-15T23:59:00-07:00',amended_of:null});
  const returns=[ret],extensions=[],notices=[],refunds=[];
  if(calc.refund_cents>0)refunds.push(rec('refund-1',acct,monthDate((base+1)%24,20),{return_id:'return-1',status:'issued',amount_cents:calc.refund_cents,issued_at:monthDate((base+1)%24,20)}));
  if(i<=12)extensions.push(rec('extension-1',acct,filedAt,{return_id:'return-1',tax_year:taxYear,status:'granted',requested_at:filedAt,new_deadline:(taxYear+1)+'-10-15T23:59:00-07:00'}));
  if(i<=10)notices.push(rec('notice-1',acct,monthDate((base+2)%24,10),{type:'income-mismatch',status:'open',received_at:monthDate((base+2)%24,10),deadline:monthDate((base+3)%24,10),summary:'Synthetic agency notice: verify reported income.',response:null}));
  if(i<=8){const a={...structuredClone(ret),id:'return-2',amended_of:'return-1',confirmation_id:'conf-amended-'+i};returns.push(a);ret.status='superseded';counts.amended++;}
  const seed={account_id:acct,owner_person_id:person,filer:{person_id:person,filing_status:status,dependents:[],mail_account_id:'mail-filer-'+String(i).padStart(3,'0')},
    documents:docs,returns,extensions,refunds,notices,notifications:[]};
  fs.writeFileSync(path.join(outDir,'filer-'+String(i).padStart(3,'0')+'.json'),JSON.stringify(seed,null,2)+'\n');
  counts.filers++;counts.documents+=docs.length;counts.returns+=returns.length;counts.extensions+=extensions.length;counts.notices+=notices.length;counts.refunds+=refunds.length;
}
const manifest={dataset_id:'taxfile-evaluation',version:'1.0.0',provenance:'synthetic',anchor:'Workflow/document types modelled on public November 2026 IRS/TurboTax help pages; all records synthetic.',
  date_range:['2025-01-01','2026-12-31'],timezone:'America/Los_Angeles',counts,
  date_fields:{documents:'received_at',returns:'filed_at',notices:'received_at',refunds:'issued_at'}};
fs.writeFileSync(path.join(__dirname,'..','dataset','manifest.json'),JSON.stringify(manifest,null,2)+'\n');
console.log(JSON.stringify(counts));
