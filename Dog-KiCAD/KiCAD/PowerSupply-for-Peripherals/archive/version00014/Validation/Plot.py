from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, base64,csv,zipfile
p=Path(__file__).parent
fig,axs=plt.subplots(1,3,figsize=(13,3.9),layout='constrained')
for ax,h,title in zip(axs,['10_0_0','10_1.5_1000','10_5_250'],['Bare PCB','Specified chassis cooling','Poor interface and sink']):
 t=np.load(p/f'map{h}.npy')
 im=ax.imshow(t.max(axis=0),extent=(10,160,110,10),vmin=40,vmax=120,cmap='inferno')
 ax.set_title(f'{title}\nPeak {t.max():.1f} °C',fontsize=11)
 ax.set_xticks([]);ax.set_yticks([])
 for x,y,r in [(52,15.5,'U4'),(46,61.5,'U1'),(92,61.5,'U2'),(138,61.5,'U3'),(15,75,'RT1'),(66,75,'RT2'),(129,75,'RT3'),(85,91.5,'U12'),(134,44,'U13'),(107,82,'U14'),(28,92.8,'U15'),(142,91.5,'U17')]:
  ax.text(x,y,r,color='white',ha='center',va='center',fontsize=8,bbox=dict(boxstyle='round,pad=.18',fc='#131624',alpha=.8,ec='none'))
fig.colorbar(im,ax=axs,label='Board °C',shrink=.78)
fig.suptitle('B1.13   /   All rails loaded at 40 °C ambient   /   Before shutdown, h = 10 W/m²K',fontsize=14)
fig.savefig(p/'Heat.png',dpi=150)



