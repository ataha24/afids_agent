
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import axes3d, Axes3D
import random
import matplotlib
import seaborn as sns
from matplotlib.font_manager import FontProperties
import matplotlib.gridspec as gridspec

def run_fids_analysis_tool(data_dir: str, data_mni_dir: str, output_dir: str) -> str:
    """
    Run the AFIDS analysis to reproduce paper plots (Fig 1 and Mean AFLE).
    
    Args:
        data_dir: Absolute path to the 'input_fid_native' directory.
        data_mni_dir: Absolute path to the 'input_fid_MNI_linear_combined' directory.
        output_dir: Directory where the output plots will be saved.
        
    Returns:
        A message indicating where the plots have been saved.
    """
    
    # Ensure output directory exists
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    plots_dir = os.path.join(output_dir, 'plots')
    if not os.path.exists(plots_dir):
        os.makedirs(plots_dir)

    plt.rcdefaults()
    plt.rc('xtick.major', size = 0, width=0)
    plt.rc('ytick.major', size = 0, width=0)
    
    sub_ignore = [146]
    
    fid_dic = {1: 'AC', 2: 'PC', 3: 'ICS', 4: 'PMJ', 5: 'SIPF', 6: 'RSLMS', 7: 'LSLMS', 8: 'RILMS', 9: 'LILMS', 10: 'CUL', 11: 'IMS', 12: 'RMB', 13: 'LMB', 14: 'PG', 15: 'RLVAC', 16: 'LLVAC', 17: 'RLVPC', 18: 'LLVPC', 19: 'GENU', 20: 'SPLE', 21: 'RALTH', 22: 'LALTH', 23: 'RSAMTH', 24: 'LSAMTH', 25: 'RIAMTH', 26: 'LIAMTH', 27: 'RIGO', 28: 'LIGO', 29: 'RVOH', 30: 'LVOH', 31: 'ROSF', 32: 'LOSF'}
    
    raters = [x for x in os.listdir(data_dir) if os.path.isdir(os.path.join(data_dir, x)) and 'mean' not in x]
    
    rater_final = pd.DataFrame({})
    for irater in raters:
        patient_files = os.listdir(os.path.join(data_dir, irater))
        for isub in patient_files:
            if not os.path.isdir(os.path.join(data_dir, irater, isub)): continue
            sub_num_digits = ''.join([s for s in isub if s.isdigit()])
            if not sub_num_digits: continue
            sub_num = int(sub_num_digits)
            
            files_in_sub = os.listdir(os.path.join(data_dir, irater, isub))
            if not files_in_sub: continue
            
            fileN = os.path.join(data_dir, irater, isub, files_in_sub[0])
            try:
                # Assuming standard fcsv format with skip header
                data_table = pd.read_csv(fileN, skiprows=3, header=None)
                data_table['rater'] = np.repeat(irater, data_table.shape[0])
                data_table['subject'] = np.repeat(sub_num, data_table.shape[0])
                rater_final = pd.concat([rater_final, data_table], axis=0, ignore_index=True)
            except Exception as e:
                print(f"Warning: Error reading {fileN}: {e}")

    if rater_final.empty:
        return "Error: No data found in the provided data directory."

    rater_final.rename(columns={0:'node_id', 1:'x', 2:'y', 3:'z', 4:'ow', 5:'ox',
                                6:'oy', 7:'oz', 8:'vis', 9:'sel', 10:'lock',
                                11:'fid', 12:'description', 13:'associatedNodeID'}, inplace=True)

    Sub = pd.DataFrame({})
    size = []
    for r in raters:
        sub_temp = np.unique(rater_final[rater_final['rater']==r]['subject'])
        if sub_ignore:
            sub_temp = [x for x in sub_temp if x not in sub_ignore]
        data_table = pd.DataFrame({'rater': np.repeat(r,len(sub_temp)), 'subject':sub_temp})
        Sub = pd.concat([Sub, data_table], axis = 0, ignore_index=True)
        size.append((r,len(sub_temp)))

    size = sorted(size, key=lambda tup: tup[1], reverse=True)
    if not size:
        return "Error: No subjects found."
        
    Sub_Comp = list(set(Sub[Sub['rater']==size[0][0]]['subject'].values))
    if len(size) > 1:
        Sub_Comp = list(set(Sub_Comp) & set(Sub[Sub['rater']==size[1][0]]['subject'].values))

    for irate in range(2,len(raters)):
        Sub_Comp = list(set(Sub_Comp) & set(Sub[Sub['rater']==size[irate][0]]['subject'].values))

    Sub_Comp = sorted(Sub_Comp)

    Data_comp = rater_final[rater_final['subject'].isin(Sub_Comp)]
    
    Tot_Data = np.zeros((32,5,len(Sub_Comp),len(raters)))
    for irate in range(len(raters)):
        for isub in range(len(Sub_Comp)):
            subset = Data_comp[(Data_comp['rater']==raters[irate]) & (Data_comp['subject']==Sub_Comp[isub])].sort_values(['fid'])
            if len(subset) == 32:
                 Tot_Data[:,:,isub,irate] = subset.loc[:,['fid','x','y','z','subject']]

    Tot_diff = Tot_Data - np.tile(np.mean(Tot_Data,3)[:,:,:,np.newaxis],[1,1,1,len(raters)])
    Tot_eudiff = np.sqrt(Tot_diff[:,1,:,:]**2 + Tot_diff[:,2,:,:]**2 + Tot_diff[:,3,:,:]**2)
    Rater_AFLE = np.mean(Tot_eudiff,2).T
    Rater_AFLE_mean = np.mean(Tot_eudiff,1)
    
    # Plotting
    pal=sns.diverging_palette(h_neg=220, h_pos=10, s=50, l=50,sep=1,n=2,as_cmap=True)

    fig = plt.figure(figsize=(12,10))
    gs = gridspec.GridSpec(3, 10)

    ax1 = fig.add_subplot(gs[0:1, :8])

    plotData = {}
    plotData['afid'] = np.repeat(list(range(1,33)),5).flatten()
    plotData['AFLE'] = Rater_AFLE_mean.flatten()

    sns.barplot(x='afid', y='AFLE', data=pd.DataFrame(plotData),ax=ax1, errorbar='sd',zorder=5, color='lightblue',capsize = .3)
    ax1.set_ylabel('AFLE (mm)', fontweight='bold',fontsize=18, labelpad=12)
    ax1.set_ylim([0,5])
    ax1.set_xlabel(None)
    ax1.spines['right'].set_visible(False)
    ax1.spines['top'].set_visible(False)
    ax1.text(-.07, 1,'a)', transform=ax1.transAxes, fontsize=18, fontweight='bold')

    ax2 = fig.add_subplot(gs[1:, :])
    sns.heatmap(Rater_AFLE, annot = False, linewidth=.5, linecolor='w', ax=ax2, cmap=pal, cbar_kws={"shrink": .7,"label":"AFLE (mm)"}, xticklabels=list(range(1,33)), vmin=0,vmax=5)
    plt.gca().invert_yaxis()
    font = FontProperties(weight='bold', size=18)
    if len(ax2.figure.axes) > 1:
        ax2.figure.axes[-1].yaxis.label.set_font_properties(font)

    ax2.set_ylabel('Subject', fontweight='bold',fontsize=18, labelpad=12)
    ax2.set_xlabel('AFID', fontweight='bold',fontsize=18, labelpad=12)
    ax2.text(-.07, 1,'b)', transform=ax2.transAxes, fontsize=18, fontweight='bold')

    fig.suptitle("Mean anatomical fiducial localization error", y = 0.98, fontsize=22, fontweight='bold')

    plt.tight_layout()

    file_name="mean_AFLE_subject_space"
    plt.savefig(os.path.join(plots_dir, f"{file_name}.svg"),transparent=True)
    plt.savefig(os.path.join(plots_dir, f"{file_name}.png"),transparent=True,dpi=450)
    plt.close()
    
    return f"Analysis successfully completed. plots saved in {plots_dir}"
