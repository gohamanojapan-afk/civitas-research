import pandas as pd, matplotlib.pyplot as plt
import numpy as np
fig,axes=plt.subplots(2,3,figsize=(15,8),layout='constrained')
for m,c in [('A','#bd5c35'),('B','#237c8f')]:
 d=pd.read_csv('seed/'+m+'.csv'); base=pd.read_csv('no_seed/'+m+'.csv')
 p=d.groupby('year').food_price.agg(['mean','min','max'])
 ax=axes[0,0];ax.plot(p.index,p['mean'],color=c,label=m);ax.fill_between(p.index,p['min'],p['max'],color=c,alpha=.12)
 for i,market in enumerate('ABCDEFG'):
  if m=='B':
   v=d[d.market==market];axes[0,1].plot(v.year,v.food_price,label=market)
 t=d.groupby('year').sum(numeric_only=True);z=base.groupby('year').sum(numeric_only=True)
 axes[0,2].plot(t.index,t.food_stock+t.industry_stock,c=c,label=m)
 axes[1,0].plot(t.index,t.food_unmet+t.industry_unmet,c=c,label=m+' with seed')
 axes[1,0].plot(z.index,z.food_unmet+z.industry_unmet,c=c,ls=':',alpha=.6,label=m+' no seed')
 center=d[d.market=='A'];axes[1,1].plot(center.year,center.merchant_gold,c=c,label=m)
 mine=d[d.market.isin(['F','G'])].groupby('year').sum(numeric_only=True)
 axes[1,2].plot(mine.index,mine.city_gold+mine.merchant_gold,c=c,label=m)
titles=['Mean food price, range (seed)','Food prices by market (B, seed)','Total merchant inventory (seed)','Annual unmet demand','Central merchant cash (seed)','Mining-country gold (seed)']
for a,t in zip(axes.flat,titles):
 a.set_title(t);a.set_xlabel('Year');a.grid(alpha=.25);a.legend(fontsize=8)
fig.suptitle('Civitas | Net-demand market comparison')
fig.savefig('comparison.png',dpi=150)
