#include <bits/stdc++.h>
#include <zlib.h>
using namespace std;
using K=uint64_t;
struct Marker {string name;int anchor;};
unordered_map<K,Marker> h[2];
int code[256];bool bloom[2][1<<20];
int main(){
 fill(code,code+256,4);for(int i=0;i<4;i++){code[(int)"ACGT"[i]]=i;code[(int)"acgt"[i]]=i;}
 ifstream in("junctions.tsv");string name,a,b,m;
 while(in>>name>>a>>b>>m)for(int j:{0,1}){
  int w=12+4*j;string q=a.substr(32-w)+b.substr(0,w);
  for(int rev=0;rev<2;rev++){
   K key=0;for(char x:q)key=(key<<2)+code[(int)x];
   assert(!h[j].count(key));h[j][key]={name,w};bloom[j][key&1048575]=1;
   reverse(q.begin(),q.end());for(char& x:q)x="TGCA"[code[(int)x]];
  }
 }
 assert(h[0].size()==18 && h[1].size()==18);
 gzFile f=gzopen("hg38.fa.gz","rb");assert(f);
 string chrom;K x=0,pos=0,total=0;int len=0,n=0;char line[32768];
 cout<<"name\tanchor\tchrom\tstart1\tend1\n";
 while(gzgets(f,line,sizeof(line))){
  if(line[0]=='>'){chrom=string(line+1,strcspn(line+1," \r\n"));n++;pos=x=len=0;continue;}
  for(char* p=line;*p && *p!='\n' && *p!='\r';p++){
   pos++;total++;int u=code[(int)*p];if(u==4){x=len=0;continue;}
   x=(x<<2)+u;len++;
   if(len>=24 && bloom[0][x&1048575]){auto it=h[0].find(x&0xffffffffffffULL);if(it!=h[0].end())cout<<it->second.name<<"\t12\t"<<chrom<<"\t"<<pos-23<<"\t"<<pos<<"\n";}
   if(len>=32 && bloom[1][x&1048575]){auto it=h[1].find(x);if(it!=h[1].end())cout<<it->second.name<<"\t16\t"<<chrom<<"\t"<<pos-31<<"\t"<<pos<<"\n";}
  }
 }
 assert(gzeof(f)&&n==455&&total==3209286105ULL);
 cerr<<"OK "<<n<<" "<<total<<"\n";gzclose(f);
}
