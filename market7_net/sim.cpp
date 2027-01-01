#include <array>
#include <cmath>
#include <algorithm>
#include <fstream>
#include <iomanip>
#include <iostream>
using namespace std;
using Mat=array<array<double,2>,7>;
using Vec=array<double,7>;
const Mat rate={{{100,100},{200,50},{200,50},{50,200},{50,200},{50,50},{50,50}}};
const Vec mining={15,10,20,10,20,100,100};
const double dt=1./1460, tau=30./365, rel=1-exp(-dt/tau), eps=1;
struct Order{int s,b,g;double q;};
int main(int argc,char** argv){
const double seed=argc>1?stod(argv[1]):0;
for(int mode=0;mode<2;mode++){
Mat S{},U{},T{},p{},D{},Q{},cons{},unmet{},out{},cum{},trade{},initial{},surplus{},deficit{};
for(int i=0;i<7;i++)for(int g=0;g<2;g++){S[i][g]=initial[i][g]=surplus[i][g]=max(0.,rate[i][g]-100);deficit[i][g]=max(0.,100-rate[i][g]);}
Vec H{},M{},capital{};H[5]=H[6]=50;M[5]=M[6]=50;
for(auto &a:p)a.fill(1);
ofstream f(mode==0?"A.csv":"B.csv"); f<<setprecision(15);
f<<"year,market,food_price,industry_price,food_stock,industry_stock,food_producer_stock,industry_producer_stock,food_transit,industry_transit,city_gold,merchant_gold,food_unmet,industry_unmet,food_consumed,industry_consumed,food_import,industry_import,merchant_seed\n";
double maxg=0,maxs=0,minstock=1e9,maxprice=0,mingold=1e9;
auto record=[&](int y){for(int i=0;i<7;i++)f<<y<<","<<char('A'+i)<<","<<p[i][0]<<","<<p[i][1]<<","<<S[i][0]<<","<<S[i][1]<<","<<U[i][0]<<","<<U[i][1]<<","<<T[i][0]<<","<<T[i][1]<<","<<H[i]<<","<<M[i]<<","<<unmet[i][0]<<","<<unmet[i][1]<<","<<cons[i][0]<<","<<cons[i][1]<<","<<trade[i][0]<<","<<trade[i][1]<<","<<capital[i]<<"\n"; unmet={};cons={};trade={};};
record(0);
auto reprice=[&](){if(mode==0)for(int i=0;i<7;i++)for(int g=0;g<2;g++)p[i][g]=(initial[i][g]+eps)/(S[i][g]+eps);};
for(int t=1;t<=146000;t++){
D={};Q={};
for(int i=0;i<7;i++)for(int g=0;g<2;g++){
S[i][g]+=T[i][g]; Q[i][g]+=T[i][g];T[i][g]=0;
U[i][g]+=surplus[i][g]*dt;out[i][g]+=rate[i][g]*dt;double self=min(rate[i][g],100.)*dt;cum[i][g]+=self;cons[i][g]+=self;
}
for(int i=0;i<7;i++){H[i]+=mining[i]*dt;
if(i<5){double grant=min({max(0.,seed-capital[i]),mining[i]*dt,H[i]}); H[i]-=grant;M[i]+=grant;capital[i]+=grant;}
}
reprice();
// Local producers offer new production plus gradual release of backlog.
for(int i=0;i<7;i++){
double cost=0; double offer[2];
for(int g=0;g<2;g++){offer[g]=min(U[i][g],surplus[i][g]*dt+max(0.,U[i][g]-surplus[i][g]*dt)*dt);Q[i][g]+=offer[g];cost+=offer[g]*p[i][g];}
double a=cost>0?min(1.,M[i]/cost):0;
for(int g=0;g<2;g++){double q=offer[g]*a,v=q*p[i][g];U[i][g]-=q;S[i][g]+=q;M[i]-=v;H[i]+=v;}
}
reprice();
// Local household purchases, proportional rationing across the two goods.
for(int i=0;i<7;i++){
double cost=dt*(deficit[i][0]*p[i][0]+deficit[i][1]*p[i][1]);double a=cost>0?min(1.,max(0.,H[i])/cost):0;
for(int g=0;g<2;g++){double desired=deficit[i][g]*dt*a;D[i][g]+=desired;double q=min(desired,S[i][g]*rel);double v=q*p[i][g];S[i][g]-=q;H[i]-=v;M[i]+=v;cum[i][g]+=q;cons[i][g]+=q;unmet[i][g]+=deficit[i][g]*dt-q;}
}
reprice();
// Simultaneous star-network arbitrage: all orders quote the same pretrade prices.
array<Order,12> orders{};int n=0;Vec cost{};Mat offered{};
for(int i=1;i<7;i++)for(int g=0;g<2;g++){
int s=p[0][g]<p[i][g]?0:i,b=s==0?i:0;
double low=p[s][g],high=p[b][g],a=S[s][g]+eps,z=S[b][g]+eps;
if(high<=low*(1+1e-8))continue;
double eq=(high-low)*a*z/(low*a+high*z);
double q=min({.5*eq,S[s][g]*rel,max(0.,M[b])/low});
if(q<=0)continue;orders[n++]={s,b,g,q};cost[b]+=q*low;offered[s][g]+=q;
}
// Freeze budgets and stock before execution to prevent ordering effects.
Vec cash=M;Mat stock=S;
for(int j=0;j<n;j++){auto [s,b,g,q]=orders[j];q*=min({1.,max(0.,cash[b])/cost[b],stock[s][g]*rel/offered[s][g]});double v=q*p[s][g];M[b]-=v;M[s]+=v;S[s][g]-=q;T[b][g]+=q;D[s][g]+=q;trade[b][g]+=q;}
reprice();
if(mode==1)for(int i=0;i<7;i++)for(int g=0;g<2;g++)p[i][g]*=1+4*dt*(D[i][g]-Q[i][g])/(D[i][g]+Q[i][g]+1e-12);
double gold=0;for(int i=0;i<7;i++){gold+=H[i]+M[i];mingold=min({mingold,H[i],M[i]});for(int g=0;g<2;g++){minstock=min({minstock,S[i][g],U[i][g],T[i][g]});maxprice=max(maxprice,p[i][g]);}}
maxg=max(maxg,abs(gold-(200+275*t*dt)));
for(int g=0;g<2;g++){double balance=0,expected=0;for(int i=0;i<7;i++){balance+=S[i][g]+U[i][g]+T[i][g]+cum[i][g];expected+=initial[i][g]+out[i][g];}maxs=max(maxs,abs(balance-expected));}
if(t%1460==0)record(t/1460);
}
cout<<char('A'+mode)<<" gold_error "<<maxg<<" goods_error "<<maxs<<" minimum_stock "<<minstock<<" minimum_cash "<<mingold<<" max_price "<<maxprice<<endl;
}
}
