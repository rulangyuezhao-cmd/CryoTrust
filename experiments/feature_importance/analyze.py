"""Run from the directory containing the private caches."""
import csv
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
root=Path(__file__).resolve().parent
d=np.load('development-private.npz')
x=np.concatenate([d['features'],np.load('local-stage.npy')],2)
h=d['identity']==0
z=(x-x.mean(1,keepdims=True))/(1e-7+x.std(1,keepdims=True))
delta=z[h][:,None,:]-z[~h].reshape(len(x),3,-1)
assert x.shape==(169,4,126) and len(set(d['groups']))==67
names=['blend','negative vacuum SD','peer agreement','class 2 outlier flag','class 1 outlier flag','defect area','edge columns','supported columns','exposed columns','samples','local','GIS','vacuum area fraction','within','between','mean absolute vacuum deviation','p90 absolute vacuum deviation','contrast','jump']
names=names+[f'class {c} {m}' for c in range(1,5) for m in ['area','boundary transitions','turn ratio','single pixel runs']]+['unique count','two votes','components','singletons','small components','medium components','largest component']+[f'unique class {c}' for c in range(5)]+[a+' '+b for a in ['unique row','unique column','neighborhood SD','center deviation'] for b in ['mean','SD']]+['vacuum horizontal span','column coverage','mean gaps','thickness SD','top roughness','bottom roughness']+[f'vacuum {a} bin {b}' for a in ['thickness','top','bottom'] for b in range(1,9)]
names += [f'{direction} {kind} {metric}' for direction in ['down','right','up','left'] for kind in ['all','class 1','class 3'] for metric in ['log boundary count','near contrast','wide contrast']]
names += [f'class {i} vertical log transitions' for i in range(5)]
assert len(names)==126
def save(file,header,rows):
    with (root/file).open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(header.split(','))
        writer.writerows(rows)
for k in [10,20]:
    f=d[f'fold{k}']
    assert len(set(f))==k
    correct=np.zeros((127,len(x)),bool)
    losses=np.zeros_like(correct,dtype=float)
    weights=[]
    details=[]
    for fold in np.unique(f):
        t=f==fold
        assert not np.isin(d['groups'][t],d['groups'][~t]).any()
        a=delta[~t].reshape(-1,126)
        b=np.repeat([1,0],len(a))
        a=np.vstack([a,-a])
        for j in range(127):
            cols=np.arange(126)!=j-1
            model=LogisticRegression(C=.03,fit_intercept=False).fit(a[:,cols],b)
            w=model.coef_[0]
            if j==0: weights.append(w)
            pred=(z[t][:,:,cols]@w).argmax(1)
            correct[j,t]=pred==h[t].argmax(1)
            losses[j,t]=np.logaddexp(0,-(delta[t][:,:,cols]@w)).mean(1)
            details.append([fold,j,t.sum(),correct[j,t].sum(),losses[j,t].mean()])
    base=correct[0]
    print(k,base.sum(),flush=True)
    assert base.sum()==156
    loss=base.sum()-correct[1:].sum(1)
    change=losses[1:].mean(1)-losses[0].mean()
    rows=[]
    for i in np.argsort(-loss,kind='stable'):
        v=correct[i+1]
        rows.append([1+(loss>loss[i]).sum(),i+1,names[i],loss[i],round(loss[i]*100/169,4),v.sum(),(base&~v).sum(),(~base&v).sum(),round(np.mean(weights,0)[i],6),1+(change>change[i]).sum(),round(change[i],9)])
    print(rows[:3],flush=True)
    save(f'rank{k}.csv','rank,id,feature,net_loss,loss_pp,correct_without,lost,gained,mean_weight,log_rank,delta_log_loss',rows)
    save(f'folds{k}.csv','fold,removed_id_zero_is_baseline,images,correct,log_loss',details)
