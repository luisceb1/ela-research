#define main shared_main
#include "complete/full.cpp"
#undef main
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);fill(code,code+256,4);for(int i=0;i<4;i++)code[(int)"ACGT"[i]]=i;
 ifstream old("work/index"),newer("work/key50"),target("work/target");
 U x;Hit a;
 while(old>>x>>a.gene>>a.tx>>a.junction){h[x]=a;bloom[x&(B-1)]=1;}
 int nc=0;while(newer>>x){h.at(x).version=1;nc++;}
 assert(h.size()==11224 && nc==10862);
 string v,g,t,s,js;unordered_set<U> top;
 while(target>>v>>g>>t>>s>>js)if(t=="ENST00000641784"&&v=="44"){
    assert(js.find("851,932,1000")!=string::npos);
    keys(s,909,46,[&](U k,int pos){top.insert(k);});
 }
 assert(top.size()==16);
 int w=stoi(argv[2]),n=0,begin=stoi(argv[4]);
 while(getline(cin,s)){
   n++;if(s.size()!=2*w)return 1;
   int mask=0,mask50=0,maskj=0;bool tj=false,jj=false;
   for(int mate:{0,w}){
    int st[4]={-1,-1,-1,-1},st50[4]={-1,-1,-1,-1},stj[4]={-1,-1,-1,-1},jt=-1;
    keys(s,mate,w,[&](U x,int k){
     if(!bloom[x&(B-1)])return;
     auto it=h.find(x);if(it==h.end())return;
     auto &m=it->second;int g=m.gene;
     if(st[g]<0)st[g]=k;
     if(k-st[g]>=10)mask|=1<<g;
     if(m.version==1){
      if(st50[g]<0)st50[g]=k;
      if(k-st50[g]>=10)mask50|=1<<g;
     }
     if(m.junction){
      if(stj[g]<0)stj[g]=k;
      if(k-stj[g]>=10)maskj|=1<<g;
     }
     if(g==2 && top.count(x)){
       tj=true;if(jt<0)jt=k;
       if(k-jt>=10)jj=true;
     }
    });
   }
   if(!mask)continue;
   int z=__builtin_ctz(mask);
   cout<<argv[1]<<"\t"<<begin+n-1<<"\t"<<(__builtin_popcount(mask)==1?gn[z]:"ambiguous")<<"\t"<<int(mask50!=0)<<"\t"<<int(maskj!=0)<<"\t"<<tj<<"\t"<<jj<<"\n";
 }
 return n==stoi(argv[3])?0:1;
}
