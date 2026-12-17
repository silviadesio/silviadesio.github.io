import numpy as np, pandas as pd, json
from sklearn.tree import DecisionTreeRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split, GroupShuffleSplit, GroupKFold, KFold, cross_val_score, cross_val_predict
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.base import clone
d=pd.read_csv('turtle_reviews.csv').rename(columns={'remuneration (k£)':'remuneration','spending_score (1-100)':'spending_score'})
X=d[['remuneration','spending_score']]; y=d['loyalty_points']
R={}
def met(yt,yp): return dict(r2=r2_score(yt,yp)*100, mae=mean_absolute_error(yt,yp), rmse=mean_squared_error(yt,yp)**0.5)
grp=d['remuneration'].astype(str)+'_'+d['spending_score'].astype(str)
R['n_rows']=len(d); R['unique_pairs']=int(grp.nunique())
R['rows_per_pair']=grp.value_counts().describe().round(2).to_dict()
full=d[['gender','age','remuneration','spending_score','loyalty_points','education']]
R['exact_dup_rows_numeric']=int(d.duplicated(subset=['age','remuneration','spending_score','loyalty_points']).sum())
# within-pair spread of loyalty
R['within_pair_std_mean']=float(d.groupby(grp)['loyalty_points'].std().mean())
R['share_var_between_pairs']=float(1 - (d.groupby(grp)['loyalty_points'].transform('mean').sub(y)**2).sum()/((y-y.mean())**2).sum())*100

tree=DecisionTreeRegressor(random_state=0,max_depth=6,max_leaf_nodes=50,min_samples_leaf=2,min_samples_split=10,ccp_alpha=0.001)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.2,random_state=5)
m=clone(tree).fit(Xtr,ytr)
R['orig_test']=met(yte,m.predict(Xte)); R['orig_train']=met(ytr,m.predict(Xtr))
R['test_mean_y']=float(yte.mean()); R['test_mean_pred']=float(m.predict(Xte).mean())
# share of test rows whose pair appears in train
trk=set(grp.loc[Xtr.index]); R['test_rows_pair_seen_in_train_pct']=float(grp.loc[Xte.index].isin(trk).mean()*100)
# lookup baseline
lk=ytr.groupby(grp.loc[Xtr.index]).mean()
base=grp.loc[Xte.index].map(lk).fillna(ytr.mean()); R['lookup_baseline']=met(yte,base)
# unpruned
mu=DecisionTreeRegressor(random_state=0).fit(Xtr,ytr); R['unpruned_test']=met(yte,mu.predict(Xte)); R['unpruned_train']=met(ytr,mu.predict(Xtr))
# linear models on the same split
for name,cols in [('lin_age',['age']),('lin_rem',['remuneration']),('lin_spend',['spending_score']),('mlr',['remuneration','spending_score'])]:
    lm=LinearRegression().fit(d.loc[Xtr.index,cols],ytr)
    R[name+'_test']=met(yte,lm.predict(d.loc[Xte.index,cols])); R[name+'_insample_all']=met(y,LinearRegression().fit(d[cols],y).predict(d[cols]))
# random CV
cv=cross_val_score(clone(tree),X,y,cv=KFold(5,shuffle=True,random_state=0),scoring='r2'); R['cv_random']=[float(cv.mean()*100),float(cv.std()*100)]
# grouped
gs=[]
for seed in range(20):
    tr,te=next(GroupShuffleSplit(1,test_size=0.2,random_state=seed).split(X,y,grp))
    mm=clone(tree).fit(X.iloc[tr],y.iloc[tr]); gs.append(met(y.iloc[te],mm.predict(X.iloc[te])))
R['grouped_split_20seeds']={k:[float(np.mean([g[k] for g in gs])),float(np.min([g[k] for g in gs])),float(np.max([g[k] for g in gs]))] for k in ['r2','mae','rmse']}
gcv=cross_val_score(clone(tree),X,y,groups=grp,cv=GroupKFold(5),scoring='r2'); R['cv_grouped']=[float(gcv.mean()*100),float(gcv.std()*100)]
gp=cross_val_predict(clone(tree),X,y,groups=grp,cv=GroupKFold(5)); R['cv_grouped_pred']=met(y,gp)
# MLR grouped too
gm=cross_val_predict(LinearRegression(),X,y,groups=grp,cv=GroupKFold(5)); R['mlr_cv_grouped']=met(y,gm)
# random split variation
rs=[r2_score(*(lambda a: (a[3], clone(tree).fit(a[0],a[2]).predict(a[1])))(train_test_split(X,y,test_size=0.2,random_state=s)))*100 for s in range(30)]
R['random_split_30seeds_r2']=[float(np.mean(rs)),float(np.min(rs)),float(np.max(rs))]
# shuffled target
ys=pd.Series(np.random.default_rng(0).permutation(y.values),index=y.index)
R['shuffled_target_r2']=float(r2_score(ys.loc[Xte.index],clone(tree).fit(Xtr,ys.loc[Xtr.index]).predict(Xte))*100)
# errors by points band on original test
pred=pd.Series(m.predict(Xte),index=Xte.index)
band=pd.cut(yte,[0,1000,2000,3000,7000],labels=['<1k','1–2k','2–3k','>3k'])
R['err_by_band']=pd.DataFrame({'n':yte.groupby(band).size(),'mae':(pred-yte).abs().groupby(band).mean(),'mape_pct':((pred-yte).abs()/yte*100).groupby(band).median()}).round(1).reset_index().astype(str).values.tolist()
# age adds?
X3=d[['age','remuneration','spending_score']]
mm=clone(tree).fit(X3.loc[Xtr.index],ytr); R['tree_with_age_test']=met(yte,mm.predict(X3.loc[Xte.index]))
gp3=cross_val_predict(clone(tree),X3,y,groups=grp,cv=GroupKFold(5)); R['tree_with_age_cv_grouped']=met(y,gp3)
json.dump(R,open('results.json','w'),indent=1,default=str)
for k,v in R.items(): print(k,':',v)
