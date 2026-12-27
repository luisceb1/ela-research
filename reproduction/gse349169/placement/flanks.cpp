#include <bits/stdc++.h>
#include <zlib.h>
using namespace std;
using K = uint64_t;
struct Motif {string name; int width, strand; long start; long long hits=0, chr16=0, locus=0;};
int main(){
    ifstream in("junctions.tsv");
    unordered_map<unsigned,vector<pair<K,int>>> lut;
    vector<Motif> motifs;
    vector<int> code(256,4);
    for(int i=0;i<4;i++)code[(unsigned)"ACGT"[i]]=i;
    bool test[65536]={};
    auto add=[&](string name,string s,long p,int w){
        for(int rev=0;rev<=1;rev++){
            K n=0;
            for(char ch:s){int q=code[(unsigned char)ch];assert(q<4); n=(n<<2)|q;}
            test[n&65535]=true;
            lut[unsigned(n)].emplace_back(n,motifs.size());
            motifs.push_back({name,w,rev,p});
            reverse(s.begin(),s.end());
            for(auto &ch:s)ch="TGCA"[code[(unsigned char)ch]];
        }
    };
    string key,a,b,sp;
    while(in>>key>>a>>b>>sp){
        for(int w : {16,20,24,31}){
            if(key=="AL" || key=="AR"){
                long x=key=="AL"?70271972:70272882;
                long y=key=="AL"?70272796:70276486;
                add(key+"_left",a.substr(32-w),x-w+1,w);
                add(key+"_right",b.substr(0,w),y,w);
            }
            if((key=="AL" || key=="AR" || key=="AB") && w==16)
                add(key+"_joined",a.substr(16)+b.substr(0,16),0,32);
        }
    }
    assert(motifs.size()==38);
    gzFile f=gzopen("hg38.fa.gz","rb");assert(f);
    string chrom;char line[65536];int n=0,len=0;
    K pos=0, bases=0, acc=0;
    while(gzgets(f,line,sizeof(line))){
        if(line[0]=='>'){chrom=string(line+1,strcspn(line+1," \r\n"));n++;pos=acc=len=0;continue;}
        for(char* p=line;*p && *p!='\n' && *p!='\r';p++){
            pos++;bases++;
            int v=code[(unsigned char)*p & 223];
            if(v==4){len=0;acc=0;continue;}
            acc=(acc<<2)|v;len++;
            if(len<16 || !test[acc&65535])continue;
            auto it=lut.find(unsigned(acc)); if(it==lut.end())continue;
            for(auto [bits,i]:it->second){
                auto &m=motifs[i];
                if(len>=m.width && (acc & (~K(0)>>(64-2*m.width)))==bits){
                    m.hits++;
                    if(chrom=="chr16"){
                        m.chr16++;
                        if(pos-m.width+1==K(m.start)&&!m.strand)m.locus++;
                    }
                }
            }
        }
    }
    assert(gzeof(f)&&n==455&&bases==3209286105ULL);
    gzclose(f);
    cout<<"signature\tlength\thg38_hits\tchr16_hits\tintended_hits\n";
    for(size_t i=0;i<motifs.size();i+=2){
        auto &m=motifs[i],&r=motifs[i+1];
        assert(m.locus==(m.start>0));
        cout<<m.name<<'\t'<<m.width<<'\t'<<m.hits+r.hits<<'\t'<<m.chr16+r.chr16<<'\t'<<m.locus<<'\n';
    }
}
