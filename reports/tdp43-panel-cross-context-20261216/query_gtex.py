import sys,csv,json,collections,concurrent.futures,urllib.request,urllib.parse,hashlib,statistics, pathlib
csv.field_size_limit(16*1024*1024)
P=pathlib.Path(__file__).parent
panel=P/(sys.argv[1] if len(sys.argv)>1 else 'frozen_panel.tsv')
output=P/(sys.argv[2] if len(sys.argv)>2 else 'gtex_aggregate.json')
rows=list(csv.DictReader(panel.open(),delimiter='\t'))
frozen_hash=hashlib.sha256(panel.read_bytes()).hexdigest()
assert frozen_hash==panel.with_suffix('.sha256').read_text().split()[0]
def query(g):
 gr=[r for r in rows if r['gene']==g];c=gr[0]['chrom'];a=min(int(r['start']) for r in gr);b=max(int(r['end']) for r in gr)
 url='https://snaptron.cs.jhu.edu/gtexv2/snaptron?regions='+c+':'+str(a)+'-'+str(b)
 with urllib.request.urlopen(url,timeout=45) as f: raw=f.read().decode()
 records=list(csv.DictReader(raw.splitlines(),delimiter='\t'))
 assert records and 'samples_count' in records[0],raw[:400]
 result=[]; counts={}
 for r in gr:
  exact=[x for x in records if x['chromosome']==c and x['start']==r['start'] and x['end']==r['end'] and x['strand']==r['strand']]
  assert len(exact)<=1
  o={k:r[k] for k in ['gene','role','chrom','start','end','strand']}
  if not exact:
   if g=='STMN2':
    o['nearby_coordinate_diagnostic']=[{k:x[k] for k in ['start','end','strand','left_motif','right_motif','annotated','samples_count']} for x in records if abs(int(x['start'])-int(r['start']))<=2 and abs(int(x['end'])-int(r['end']))<=2]
   o.update(found=False,library_count=0,read_sum=0);counts[r['role']]={}
  else:
   x=exact[0]
   o.update(found=True,library_count=int(x['samples_count']),read_sum=int(x['coverage_sum']),left_motif=x['left_motif'],right_motif=x['right_motif'],snaptron_id=x['snaptron_id'],annotated=x['annotated'],left_annotated=x['left_annotated'],right_annotated=x['right_annotated'])
   sample={}
   for tok in x['samples'].strip(',').split(','):
    if not tok:continue
    k,v=tok.split(':');sample[k]=int(v)
   assert len(sample)==o['library_count'] and sum(sample.values())==o['read_sum'],(g,r['role'],len(sample),o)
   counts[r['role']]=sample
  result.append(o)
 can=counts['canonical'];eligible={k for k,v in can.items() if v>=30}
 for o in result:
  if o['role']=='canonical':o['canonical_ge30']=len(eligible);continue
  cr=counts[o['role']];o['canonical_ge30']=len(eligible);o['cryptic_ge2_among_covered']=sum(cr.get(k,0)>=2 for k in eligible)
  if eligible:
   o['median_junction_ratio_among_covered']=statistics.median(cr.get(k,0)/(can[k]+cr.get(k,0)) for k in eligible)
  joint=[k for k in eligible if cr.get(k,0)>=2]
  if joint:o['median_junction_ratio_among_double_positive']=statistics.median(cr[k]/(can[k]+cr[k]) for k in joint)
 if g in ('KALRN','SYT7') and 'cryptic_other_predicted' in counts:
  both=sum(counts['cryptic_assay'].get(k,0)>=2 and counts['cryptic_other_predicted'].get(k,0)>=2 for k in eligible)
 else:both=None
 if g=='UNC13A':both=sum(counts['cryptic_common'].get(k,0)>=2 and (counts['cryptic_short'].get(k,0)>=2 or counts['cryptic_long'].get(k,0)>=2) for k in eligible)
 return {'gene':g,'url':url,'raw_sha256':hashlib.sha256(raw.encode()).hexdigest(),'region_record_count':len(records),'results':result,'both_edges_in_covered_libraries':both}
def safe(g):
 try:return query(g)
 except Exception as e:return {'gene':g,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex: results=list(ex.map(safe,dict.fromkeys(r['gene'] for r in rows)))
output.write_text(json.dumps({'panel_sha256':frozen_hash,'source':'GTEx v8 recount3 Snaptron gtexv2','genes':results},indent=2))
for x in results:
 print(x,flush=True)
