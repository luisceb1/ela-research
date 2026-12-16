#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <errno.h>
#include <zlib.h>
#include <inttypes.h>
#define BUFSIZE (16*1024*1024)
static void fail(const char *s){fprintf(stderr,"ERROR: %s\n",s);exit(1);}
static uint64_t parse(const char **pp,const char *end){
 const char *p=*pp; while(p<end&&(*p==' '||*p=='\t'||*p=='\r'))p++;
 if(p>=end||*p<'0'||*p>'9')fail("non-numeric field");
 uint64_t u=0;while(p<end&&*p>='0'&&*p<='9'){if(u>UINT64_MAX/10)fail("integer overflow");u=u*10+(*p-'0');p++;} *pp=p;return u;
}
int main(int argc,char **argv){
 if(argc<4)fail("usage: scan_mm MM.gz output.tsv row1 row2 ...");
 int k=argc-3; if(k>250)fail("too many targets");
 gzFile f=gzopen(argv[1],"rb");if(!f)fail("gzopen");gzbuffer(f,4*1024*1024);
 char hdr[4096]; if(!gzgets(f,hdr,sizeof hdr)||!strstr(hdr,"MatrixMarket matrix coordinate integer general"))fail("invalid MM header");
 do{if(!gzgets(f,hdr,sizeof hdr))fail("missing dimensions");}while(hdr[0]=='%');
 long long nr,nc,nnz;if(sscanf(hdr,"%lld %lld %lld",&nr,&nc,&nnz)!=3||nr<1||nc<1||nnz<0)fail("invalid dimensions");
 fprintf(stderr,"dimensions rows=%lld columns=%lld nnz=%lld\n",nr,nc,nnz);
 unsigned char *map=calloc(nr+1,1);uint64_t *sums=calloc((size_t)k*nc,sizeof(uint64_t));if(!map||!sums)fail("alloc");
 for(int i=0;i<k;i++){long x=strtol(argv[i+3],NULL,10);if(x<1||x>nr||map[x])fail("bad target row");map[x]=i+1;}
 char *buf=malloc(BUFSIZE+4096);if(!buf)fail("buffer");
 size_t carry=0;uint64_t seen=0,selected=0;
 for(;;){
  int n=gzread(f,buf+carry,BUFSIZE);if(n<0){int err;fprintf(stderr,"%s\n",gzerror(f,&err));fail("gzip read");} if(!n){if(carry)fail("unterminated final line");break;}
  char *p=buf,*end=buf+carry+n,*nl;
  while((nl=memchr(p,'\n',end-p))){
   const char *s=p;uint64_t r=parse(&s,nl),c=parse(&s,nl),v=parse(&s,nl);
   while(s<nl&&(*s==' '||*s=='\t'||*s=='\r'))s++;
   if(s!=nl||r<1||r>(uint64_t)nr||c<1||c>(uint64_t)nc)fail("invalid entry");
   if(map[r]){sums[(map[r]-1)*(size_t)nc+c-1]+=v;selected++;}
   seen++;p=nl+1;
   if(seen%50000000==0)fprintf(stderr,"entries=%"PRIu64"/%lld selected=%"PRIu64"\n",seen,nnz,selected);
  }
  carry=end-p;if(carry>4095)fail("line too long");memmove(buf,p,carry);
 }
 if(gzclose(f)!=Z_OK)fail("gzip CRC/close");
 if(seen!=(uint64_t)nnz)fail("nnz mismatch");
 FILE *out=fopen(argv[2],"wx");if(!out)fail("cannot create output");
 fprintf(out,"matrix_column");for(int i=0;i<k;i++)fprintf(out,"\t%s",argv[i+3]);fputc('\n',out);
 for(long long c=0;c<nc;c++){fprintf(out,"%lld",c+1);for(int i=0;i<k;i++)fprintf(out,"\t%"PRIu64,sums[i*(size_t)nc+c]);fputc('\n',out);}
 if(fclose(out))fail("close output");fprintf(stderr,"COMPLETE entries=%"PRIu64" selected=%"PRIu64"\n",seen,selected);return 0;
}
