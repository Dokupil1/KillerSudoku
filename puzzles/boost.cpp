#include<bits/stdc++.h>
using namespace std;
using V=vector<int>;
using Grid=array<int,81>;
int H[27][9];
vector<array<short,5>> opts[6][46];
void init(array<short,5> a={},int n=0,int s=0,int m=0){
 opts[n][s].push_back(a);if(n==5)return;
 for(int d=1;d<=9;d++)if(!(m>>d&1)){a[n]=1<<d;init(a,n+1,s+d,m|1<<d);}
}
thread_local mt19937 rng;
int box(int i){return i/27*3+i%9/3;}
bool fillgrid(Grid& g,int *u,int left){
 if(!left)return true;
 int k=10,p=-1,b=0,start=rng()%81;
 for(int j=0;j<81;j++){int i=(start+j)%81;if(g[i])continue;
 int v=1022&~(u[i/9]|u[9+i%9]|u[18+box(i)]),c=__builtin_popcount(v);
 if(c<k){k=c;p=i;b=v;if(c<=1)break;}}
 while(b){int z=rng()%__builtin_popcount(b),t=b;while(z--)t&=t-1;int bit=t&-t;b-=bit;
 g[p]=__builtin_ctz(bit);
 auto change=[&](){u[p/9]^=bit;u[9+p%9]^=bit;u[18+box(p)]^=bit;};
 change();if(fillgrid(g,u,left-1))return true;change();g[p]=0;}
 return false;
}
struct Cage{V cells;int sum;};
int solve(vector<Cage> const& cs,int mode,int &steps,Grid& x){
 x.fill(1022);steps=0;
 for(int r=1;;r++){
 Grid y=x;
 for(auto &c:cs){
 int a[5]={},n=c.cells.size(),common=1022;
 for(auto &o:opts[n][c.sum]){
 int j=0;while(j<n&&(x[c.cells[j]]&o[j]))j++;
 if(j==n){int bits=0;for(j=0;j<n;j++)a[j]|=o[j],bits|=o[j];common&=bits;}}
 for(int j=0;j<n;j++)y[c.cells[j]]&=a[j];
 if(mode>=2&&common)for(int type=0;type<3;type++){
 auto unit=[&](int i){return type==0?i/9:type==1?9+i%9:18+box(i);};
 int h=unit(c.cells[0]);bool inside=true;for(int i:c.cells)inside&=unit(i)==h;
 if(inside)for(int i:H[h])if(find(c.cells.begin(),c.cells.end(),i)==c.cells.end())y[i]&=~common;
 }}
 for(auto &h:H){
 int fixed=0,seen=0,multi=0;
 for(int i:h){int v=x[i];if(!(v&(v-1)))fixed|=v;multi|=seen&v;seen|=v;}
 for(int i:h){int v=x[i];if(v&(v-1))y[i]&=~fixed;if(v&~multi)y[i]&=v&~multi;}
 if(mode)for(int i:h)if(__builtin_popcount(x[i])==2)for(int j:h)if(i<j&&x[j]==x[i])for(int l:h)if(l!=i&&l!=j)y[l]&=~x[i];
 }
 if(mode>=3)for(auto &h:H)for(int bit=2;bit<=512;bit*=2){
 int first=-1,row=1,col=1,block=1;
 for(int i:h)if(x[i]&bit){if(first<0)first=i;row&=first/9==i/9;col&=first%9==i%9;block&=box(i)==box(first);}
 assert(first>=0);
 auto lock=[&](int k){if(h[0]==H[k][0]&&h[1]==H[k][1])return;
 for(int i:H[k])if(find(h,h+9,i)==h+9)y[i]&=~bit;};
 if(row)lock(first/9);if(col)lock(9+first%9);if(block)lock(18+box(first));
 }
 if(x==y)return 0;
 int left=0;for(int i=0;i<81;i++){assert(y[i]);left+=__builtin_popcount(y[i])-1;steps+=y[i]!=x[i];}
 x=y;if(!left)return r;
 }}
int main(int argc,char**argv){
 init();for(int i=0;i<81;i++)H[i/9][i%9]=H[9+i%9][i/9]=H[18+box(i)][i/9%3*3+i%3]=i;
 vector<pair<int,int>> edges;for(int i=0;i<81;i++){if(i%9<8)edges.emplace_back(i,i+1);if(i<72)edges.emplace_back(i,i+9);}
 int N=stoi(argv[1]);
 #pragma omp parallel for schedule(dynamic,100) num_threads(8)
 for(int id=0;id<N;id++){
 rng.seed(13000000+id);Grid g={};int u[27]={};fillgrid(g,u,81);
 auto e=edges;shuffle(e.begin(),e.end(),rng);
 Grid a,m,n;for(int i=0;i<81;i++)a[i]=i,m[i]=1<<g[i],n[i]=1;
 int target=24+rng()%7;
 int count=81;
 for(int pass=0;pass<4;pass++)for(auto [i,j]:e){
 int p=a[i],q=a[j];if(p==q||(m[p]&m[q])||n[p]+n[q]>min(pass+2,5))continue;
 if(count<=target&&(n[p]>1&&n[q]>1))continue;
 
 for(int& l:a)if(l==q)l=p;m[p]|=m[q];n[p]+=n[q];count--;}
 vector<Cage> cs;int singles=0;
 for(int i=0;i<81;i++)if(a[i]==i){Cage c={{},0};for(int j=0;j<81;j++)if(a[j]==i)c.cells.push_back(j),c.sum+=g[j];singles+=c.cells.size()==1;cs.push_back(c);}
 if(singles||cs.size()>33)continue;int steps;Grid x;int tier=4;
 auto extended=cs;
 for(int type=0;type<3;type++)for(int j=0;j<9;j++){
 int h=type*9+j;
 for(int length=1;length<=3&&j+length<=9;length++){
 if(type==2&&length>1&&j/3!=(j+length-1)/3)continue;
 auto inside=[&](int i){int z=type==0?i/9:type==1?i%9:box(i);return z>=j&&z<j+length;};
 V in,out;int a=45*length,b=-a;
 for(auto &c:cs){int n=0;for(int i:c.cells)n+=inside(i);
 if(n)b+=c.sum;
 if(n==c.cells.size())a-=c.sum;else if(n)for(int i:c.cells)(inside(i)?in:out).push_back(i);}
 auto add=[&](V &v,int sum){if(v.empty()||v.size()>4)return;
 for(int i:v)for(int j:v)if(i/9!=j/9&&i%9!=j%9&&box(i)!=box(j))return;
 extended.push_back({v,sum});};
 add(in,a);add(out,b);
 }}
 int r=solve(extended,3,steps,x);
 if(!r)continue;
 int fullSteps=steps;
 int left=0;
 if(solve(cs,3,steps,x))continue;
 for(int v:x)left+=__builtin_popcount(v)>1;
 if(left<45)continue;
 int slack=0; for(int v:x)slack+=__builtin_popcount(v)-1;
 tier=left;steps=fullSteps;
 if(!solve(extended,3,steps,x))abort();
 if(!r)continue;
 for(int i=0;i<81;i++)assert(x[i]==1<<g[i]);
 ostringstream out;out<<id<<" "<<tier<<" "<<r<<" "<<steps<<" "<<slack<<" ";for(int v:g)out<<v;for(auto&c:cs){out<<" ";for(int i:c.cells)out<<setw(2)<<setfill('0')<<i;}out<<"\n";
 #pragma omp critical
 cout<<out.str();
 }}
