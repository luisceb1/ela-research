#include <bits/stdc++.h>
using namespace std;
using K=uint64_t;
struct Sig {string seq;int i;};
unordered_map<K,Sig> keys;
int code[256];bool bloom[1<<20];vector<string> names;
int main(int argc,char **argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);fill(code,code+256,4);
 for(int i=0;i<4;i++)code[(int)"ACGT"[i]]=i;
 ifstream in("junctions.tsv");string id,a,b,m;
 while(in>>id>>a>>b>>m){
  string t=a+b;assert(t.size()==64);
  for(int rev=0;rev<2;rev++){
   K key=0;for(int k=20;k<44;k++){assert(code[(int)t[k]]<4);key=(key<<2)+code[(int)t[k]];}
   assert(!keys.count(key));keys[key]={t,(int)names.size()};bloom[key&1048575]=1;
   reverse(t.begin(),t.end());for(char& x:t)x="TGCA"[code[(int)x]];
  }
  names.push_back(id);
 }
 assert(keys.size()==18 && argc==5);int w=stoi(argv[2]),n=0,first=stoi(argv[4]);string s;
 while(getline(cin,s)){
  if(s.size()!=2*w)return 1;
  int hit[9]={};int strand[9]={};
  for(int start:{0,w}){
   K x=0;int len=0;
   for(int j=0;j<w;j++){
    int u=code[(int)s[start+j]];if(u==4){len=0;x=0;continue;}
    x=((x<<2)+u)&0xffffffffffffULL;
    if(++len<24 || !bloom[x&1048575])continue;
    auto it=keys.find(x);if(it==keys.end())continue;
    auto &z=it->second;int pos=j-11;int h=12;
    while(h<32 && pos>=h+1 && pos+h<w && s[start+pos-1-h]==z.seq[31-h] && s[start+pos+h]==z.seq[32+h])h++;
    hit[z.i]=max(h,hit[z.i]);strand[z.i]|=start?2:1;
   }
  }
  for(int k=0;k<9;k++)if(hit[k])cout<<argv[1]<<"\t"<<first+n<<"\t"<<names[k]<<"\t"<<hit[k]<<"\t"<<strand[k]<<"\n";
  n++;
 }
 return n==stoi(argv[3])?0:1;
}
