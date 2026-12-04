'use strict';
const c=require('./common.cjs');
function validateSeed(ctx,data){
  c.references(ctx,data);
  if(data.filer.person_id!==data.owner_person_id)c.fail('invalid_seed','Filer must be the account owner.');
  const seen=new Set();
  for(const coll of c.COLLECTIONS)for(const item of data[coll]){
    if(seen.has(item.id)||item.account_id!==data.account_id)c.fail('invalid_seed','Duplicate ID or wrong record account.');
    seen.add(item.id);
    if(!item.history.length||Date.parse(item.created_at)>Date.parse(item.updated_at))c.fail('invalid_seed','Invalid record timeline.');
  }
  const docIds=new Set(data.documents.map(d=>d.id));
  for(const r of data.returns)for(const id of r.document_ids)if(!docIds.has(id))c.fail('invalid_seed','Return references a missing document.');
}
function assetReferences(data){
  return data.documents.filter(d=>d.asset_id).map(d=>({asset_id:d.asset_id,object_id:d.id,object_type:'document'}));
}
module.exports={validateSeed,records:data=>c.COLLECTIONS.flatMap(k=>data[k]),objects:data=>c.COLLECTIONS.flatMap(k=>data[k].map(r=>r.id)),references:()=>[],assetReferences};
