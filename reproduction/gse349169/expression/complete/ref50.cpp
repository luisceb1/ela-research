#define main screen_main
#include "full.cpp"
#undef main
int main(){
 fill(code,code+256,4);for(int i=0;i<4;i++)code[(int)"ACGT"[i]]=i;
 ifstream old("work/index");U x;Hit a;
 while(old>>x>>a.gene>>a.tx>>a.junction){h[x]=a;bloom[x&(B-1)]=1;}
 gzFile f=gzopen("raw/v50.transcripts.fa.gz","rb");assert(f);
 char line[16384];int gene=0;string s;long records=0;
 auto check=[&](){if(s.empty())return;
   keys(s,0,s.size(),[&](U k,int pos){
      if(!bloom[k&(B-1)])return;
      auto it=h.find(k);if(it==h.end())return;
      auto &b=it->second;
      b.version|=b.gene==gene?1:2;
   });
   s.clear();
 };
 while(gzgets(f,line,sizeof(line))){
    if(*line=='>'){
      check();string l=line;records++;
      if(l.find("|ENSG00000166546.")!=string::npos)gene=1;
      else if(l.find("|ENSG00000284707.")!=string::npos)gene=2;
      else if(l.find("|ENSG00000070669.")!=string::npos)gene=3;
      else gene=0;
    }else s.append(line,strcspn(line,"\r\n"));
 }
 check();assert(gzeof(f)&&records>200000);gzclose(f);
 ofstream out("work/key50");map<pair<int,int>,int> counts;
 for(auto &kv:h){auto &v=kv.second;
   if(v.version==1)out<<kv.first<<"\n";
   counts[{v.gene,v.version}]++;
 }
 cout<<"gene\tstatus\tkeys\ttotal_transcripts_scanned\n";
 for(auto &p:counts)cout<<gn[p.first.first]<<"\t"<<p.first.second<<"\t"<<p.second<<"\t"<<records<<"\n";
}
