import os
#datasets = [f'R2_{i}' for i in range(1,65)]
datasets = ['J1024-0052']
sbatch_script = """#!/bin/bash
#SBATCH --export ALL
#SBATCH --mem=8GB
#SBATCH -D /lustre/aoc/observers/nm-14303/test_aips_processed_with_casa/2136750657/12B-158.sb28753012.eb29105302.56758.04475673611
#SBATCH --time=0-0:60:00
#SBATCH --mail-type=END,FAIL
xvfb-run -d casa --nogui -c \"flagdata(vis='{dataset}.ms',mode='clip',clipminmax=[0,0.4]);  tclean(vis='{dataset}.ms',imagename='{dataset}',niter=500,deconvolver='mtmfs',imsize=[100,100],cell=['0.2arcsec','0.2arcsec'],weighting='briggs',robust=0.5,pblimit=-1,spw='16,19~28',nterms=2,cyclefactor=4,restoringbeam=['1arcsec'])\""""
for dataset in datasets:
    script_filename = f'tclean_{dataset}.sh'
    with open(script_filename,'w') as myfile:
        myfile.write(sbatch_script.format(dataset=dataset))
    os.system(f'sbatch {script_filename}')
    os.remove(script_filename)
    
