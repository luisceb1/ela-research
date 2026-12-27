import subprocess,concurrent.futures as cf
def run(p):
 u=f'https://www.ebi.ac.uk/ena/portal/api/filereport?accession={p}&result=read_run&fields=run_accession,study_accession,sample_accession,sample_title,experiment_title,library_layout,read_count,base_count,library_name&format=tsv'
 subprocess.run(['curl','-fsSL','--max-time','55',u,'-o',p+'.tsv'],check=True)
with cf.ThreadPoolExecutor(4) as e:list(e.map(run,['PRJNA1537506']))
