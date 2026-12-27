#include <bits/stdc++.h>
#include <zlib.h>
using namespace std;
using U=uint64_t;
struct Hit {int gene=0,tx=0,version=0,junction=0;};
unordered_map<U,Hit> h;
const int B=1<<22;
unsigned char bloom[B];
int code[256];
template<class F> void keys(const string &s,int start,int length,F func) {
 U a=0,b=0;int valid=0;
 for(int k=0;k<length;k++){
   int u=code[(unsigned char)s[start+k]];
   if(u==4){valid=0;a=b=0;continue;}
   a=((a<<2)|u)&((1ULL<<62)-1);b=(b>>2)|(U(3-u)<<60);
   if(++valid>=31)func(min(a,b),k-30);
 }
}
map<string,int> id={{"BEAN1",1},{"RP5",2},{"ASNS",3}};
const string gn[]={"","BEAN1","RP5","ASNS"};
void indexer(){
 ifstream in("work/target");string ver,g,t,seq,js;int n=3;
 while(in>>ver>>g>>t>>seq>>js){
    if(!id.count(t))id[t]=++n;
    vector<int> j;stringstream z(js);string v;
    while(getline(z,v,','))if(v!="-")j.push_back(stoi(v));
    keys(seq,0,seq.size(),[&](U x,int k){
        auto &m=h[x];bloom[x&(B-1)]=1;
        if(!m.gene){m.gene=id[g];m.tx=id[t];}
        if(m.gene!=id[g])m.gene=-1;
        if(m.tx!=id[t])m.tx=-1;
        int bit=ver=="28"?1:2;m.version|=bit;
        bool bridge=false;
        for(int p:j)if(p-k>=8&&k+31-p>=8)bridge=true;
        if(bridge)m.junction|=bit;else m.junction|=4;
    });
 }
 for(auto filename:{"raw/v28.gz","raw/tx.fa.gz"}){
   gzFile f=gzopen(filename,"rb");assert(f);char line[8192];seq="";
   auto flush=[&](){if(seq.empty())return;keys(seq,0,seq.size(),[&](U x,int k){
        if(!bloom[x&(B-1)])return;
        auto it=h.find(x);if(it!=h.end())it->second.gene=-1;
   });seq.clear();};
   bool other=false;
   while(gzgets(f,line,sizeof(line))){
     if(*line=='>'){
        flush();string l=line;
        other=l.find("|ENSG00000166546.")==string::npos && l.find("|ENSG00000284707.")==string::npos && l.find("|ENSG00000070669.")==string::npos;
     }else if(other)seq.append(line,strcspn(line,"\r\n"));
   }
   flush();assert(gzeof(f));gzclose(f);
 }
 ofstream index("work/index"),labels("work/labels");for(auto &a:id)labels<<a.second<<" "<<a.first<<"\n";
 int q=0;for(auto &v:h){auto &m=v.second;if(m.gene>0&&m.version==3){index<<v.first<<" "<<m.gene<<" "<<m.tx<<" "<<(m.junction==3)<<"\n";q++;}}
 cerr<<q<<" gene-specific keys shared across annotations\n";
}
int main(int argc,char **argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);fill(code,code+256,4);for(int i=0;i<4;i++)code[(int)"ACGT"[i]]=i;
 if(argc==1){indexer();return 0;}
 ifstream index("work/index"),labels("work/labels");map<int,string> lab;int i;string s;while(labels>>i>>s)lab[i]=s;
 Hit a;U key;while(index>>key>>a.gene>>a.tx>>a.junction){h[key]=a;bloom[key&(B-1)]=1;}
 assert(h.size()>500);int count=0;int first[256];assert(lab.size()<240);
 while(getline(cin,s)){
    ++count;if(s.size()!=300){cerr<<"unexpected length "<<s.size()<<"\n";return 1;}
    int mask=0;set<int>details;
    for(int mate:{0,150}){
        fill(first,first+256,-100);
        keys(s,mate,150,[&](U x,int k){
           if(!bloom[x&(B-1)])return;
           auto it=h.find(x);if(it==h.end())return;
           auto &m=it->second;
           for(int ix:{m.gene,m.tx,m.junction?240+m.gene:0}){
             if(ix<=0)continue;
             if(first[ix]<0)first[ix]=k;
             if(k-first[ix]>=10){
                if(ix<=3)mask|=1<<ix;else details.insert(ix);
             }
           }
        });
    }
    if(!mask)continue;
    int g=__builtin_ctz(mask);
    cout<<argv[1]<<"\t"<<count<<"\t"<<(__builtin_popcount(mask)==1?gn[g]:"ambiguous")<<"\t"<<details.count(240+g)<<"\t";
    for(int u:details)if(u<240)cout<<lab[u]<<",";
    cout<<"\t"<<s<<"\n";
 }
 cerr<<argv[1]<<" pairs "<<count<<"\n";return count==stoi(argv[2])?0:1;
}
