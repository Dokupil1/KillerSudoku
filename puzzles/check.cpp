#include<bits/stdc++.h>
using namespace std;
using V=vector<int>;
struct Group{V cells;int sum;};
int house(int i,int t){return t==0?i/9:t==1?i%9+9:18+i/27*3+i%9/3;}
V units[27];
struct Check{
 int mask[81],support[5],choice[5],must;
 void enumerate(const Group& g,int k,int remain,int taken){
 if(k>5)abort();if(k==int(g.cells.size())){if(!remain){must&=taken;for(int j=0;j<k;j++)support[j]|=choice[j];}return;}
 int options=mask[g.cells[k]]&~taken;
 while(options){int bit=options&-options;options-=bit;int d=__builtin_ctz(bit)+1;if(d>remain)break;
 choice[k]=bit;enumerate(g,k+1,remain-d,taken|bit);}
 }
 void verify(string line){
 istringstream in(line);int id,t,r,w,s;string sol,code;in>>id>>t>>r>>w>>s>>sol;
 assert(sol.size()==81);
 vector<Group> gs;int used[81]={};
 while(in>>code){Group g={{},0};int seen=0;
 for(int k=0;k<int(code.size());k+=2){int i=stoi(code.substr(k,2));assert(i>=0&&i<81&&!used[i]++);g.cells.push_back(i);int d=sol[i]-48;assert(d>=1&&d<=9&&!(seen>>d&1));seen|=1<<d;g.sum+=d;}
 assert(g.cells.size()>=2&&g.cells.size()<=5);
 set<int> connected{g.cells.front()};for(int pass=0;pass<5;pass++)for(int i:g.cells)for(int j:connected)if(abs(i/9-j/9)+abs(i%9-j%9)==1)connected.insert(i);
 assert(connected.size()==g.cells.size());gs.push_back(g);}
 for(int i=0;i<81;i++){assert(used[i]);mask[i]=511;}
 int original=gs.size();vector<int> cost(original,0);
 for(auto &u:units){int bits=0;for(int i:u)bits|=1<<(sol[i]-49);assert(bits==511);}
 for(int h=0;h<27;h++)for(int len=1;len<=3 && (h%9)+len<=9;len++){
 bool member[81]={};for(int j=0;j<len;j++)for(int i:units[h+j])member[i]=true;
 int inside=45*len,outside=-inside; V a,b;
 for(int j=0;j<original;j++){auto &g=gs[j];V x,y;
 for(int i:g.cells)(member[i]?x:y).push_back(i);
 if(x.empty())continue;outside+=g.sum;
 if(y.empty())inside-=g.sum;else{a.insert(a.end(),x.begin(),x.end());b.insert(b.end(),y.begin(),y.end());}}
 auto add=[&](V v,int sum){
 if(v.empty()||v.size()>4)return;
 for(int i:v)for(int j:v)if(house(i,0)!=house(j,0)&&house(i,1)!=house(j,1)&&house(i,2)!=house(j,2))return;
 assert(sum>0);gs.push_back({v,sum});cost.push_back(len==1?v.size():5);};
 add(a,inside);add(b,outside);}
 int stage=0,cycles=0;V stalled;
 for(int pass=0;pass<650;pass++){
 bool done=true;for(int m:mask){assert(m);if(m&(m-1))done=false;}
 if(done){for(int i=0;i<81;i++)assert(mask[i]==1<<(sol[i]-49));ostringstream out;out<<id<<" "<<stage<<" "<<cycles;
 for(int k=0;k<5;k++)out<<" "<<(k<stalled.size()?stalled[k]:0);
 #pragma omp critical
 cout<<out.str()<<"\n";
 return;}
 int before=0;for(int m:mask)before+=__builtin_popcount(m);
 for(int k=0;k<gs.size();k++){if(cost[k]>stage)continue;auto &g=gs[k];must=511;fill_n(support,5,0);enumerate(g,0,g.sum,0);
 for(int j=0;j<int(g.cells.size());j++)mask[g.cells[j]]=support[j];
 if(must)for(int type=0;type<3;type++){int h=house(g.cells[0],type);bool ok=true;for(int i:g.cells)ok&=house(i,type)==h;
 if(ok)for(int i:units[h])if(!count(g.cells.begin(),g.cells.end(),i))mask[i]&=~must;}}
 for(auto &u:units){
 for(int i:u){int m=mask[i];int size=__builtin_popcount(m);if(size>2)continue;
 int hits=0;for(int j:u)hits+=!(mask[j]&~m);if(hits==size)for(int j:u)if(mask[j]&~m)mask[j]&=~m;}
 for(int d=1;d<=256;d*=2){int pos=-1;for(int i:u)if(mask[i]&d){if(pos!=-1){pos=-2;break;}pos=i;}if(pos>=0)mask[pos]=d;}
 for(int d=1;d<=256;d*=2)for(int t=0;t<3;t++){
 int h=-1;for(int i:u)if(mask[i]&d){if(h==-1)h=house(i,t);else if(h!=house(i,t)){h=-2;break;}}
 if(h>=0)for(int j:units[h])if(!count(u.begin(),u.end(),j))mask[j]&=~d;
 }
 }
 int after=0;for(int m:mask)after+=__builtin_popcount(m);
 if(after==before){stalled.push_back(after-81);stage++;if(stage>5)break;}else cycles++;
 }
 cerr<<"stalled "<<id<<endl;abort();}
};
int main(){for(int i=0;i<81;i++)for(int t=0;t<3;t++)units[house(i,t)].push_back(i);
 vector<string> rows;string l;while(getline(cin,l))rows.push_back(l);
 #pragma omp parallel for num_threads(8) schedule(dynamic,100)
 for(int i=0;i<int(rows.size());i++){Check c;c.verify(rows[i]);}
 cerr<<rows.size()<<" puzzles independently reduced to exactly one valid grid each.\n";}
