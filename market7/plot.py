import pandas as pd
import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,2,figsize=(12,7.5),layout='constrained')
for m,color in [('A','#bd5c35'),('B','#237c8f')]:
 d=pd.read_csv(m+'.csv')
 label={'A':'A: inventory','B':'B: order flow'}[m]
 p=d.groupby('year').food_price.agg(['mean','min','max'])
 ax[0,0].plot(p.index,p['mean'],label=label,color=color);ax[0,0].fill_between(p.index,p['min'],p['max'],color=color,alpha=.15)
 t=d.groupby('year')[['food_stock','industry_stock','food_unmet','industry_unmet']].sum()
 ax[0,1].plot(t.index,t.food_stock+t.industry_stock,color=color,label=label)
 ax[1,0].plot(t.index,t.food_unmet+t.industry_unmet,color=color,label=label)
 mine=d[d.market.isin(['F','G'])].groupby('year')[['city_gold','merchant_gold']].sum()
 ax[1,1].plot(mine.index,mine.city_gold+mine.merchant_gold,color=color,label=label)
for a,title,ylabel in zip(ax.flat,['Price: seven-market mean and range','Merchant stock (both goods)','Annual unmet demand (both goods)','Gold held by two mining cities'],['Gold/unit','Goods units','Goods units/year','Gold units']):
 a.set(title=title,xlabel='Year',ylabel=ylabel);a.grid(alpha=.2);a.legend()
fig.suptitle('Civitas | Seven-market comparison',fontsize=16)
fig.savefig('comparison.png',dpi=150)
