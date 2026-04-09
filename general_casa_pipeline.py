# --------------------------
# General CASA Calibration Script (with Polarization Calibrator)
# --------------------------

import time

# --------- EDIT THIS SECTION ----------
ms_name = '12B-158.sb28753012.eb29105302.56758.04475673611.ms/'  # <- Change to your measurement set
refant = 'ea22'
fluxcal = 'J1331+3030'             # Primary calibrator
phasecals = 'J1024-0052'         # Phase calibrators
polcal = 'J0713+4349'              # Polarization calibrator (handled later)
spw_range = '16~31'
model_image = '3C286_S.im'
# --------------------------------------

# 1. Antenna position corrections
gencal(vis=ms_name, caltable=ms_name+'.antpos', caltype='antpos')

# 2. Set model flux for standard calibrator
setjy(vis=ms_name, listmodels=True)
setjy(vis=ms_name, field=fluxcal, standard='Perley-Butler 2017',
      model=model_image, usescratch=True, scalebychan=True, spw='')

#
gaincal(vis=ms_name, caltable=ms_name+'.G0all', field = ','.join([fluxcal, phasecals, polcal]), refant=refant, spw=spw_range,gaintype='G',calmode='p', solint='int', minsnr=5, gaintable=[ms_name+'.antpos'])

#plotms(
    #vis=ms_name + '.G0all',
    #xaxis='time',
    #yaxis='phase',
    #coloraxis='corr',
    #iteraxis='antenna',
    #plotrange=[-1, -1, -180, 180]
#)
#time.sleep(60)  # Pause for 3 minutes
#input("Close the plotms window and press Enter to continue...")

# 3. Initial phase calibration (G0)
gaincal(vis=ms_name, caltable=ms_name+'.G0', field=fluxcal,
        refant=refant, spw=spw_range, gaintype='G', calmode='p',
        solint='int', minsnr=5, gaintable=[ms_name+'.antpos'])

#plotms(vis=ms_name+'.G0', xaxis='time', yaxis='phase', coloraxis='corr',
       #iteraxis='antenna', plotrange=[-1, -1, -180, 180])
#time.sleep(60)
#input("Close the plotms window and press Enter to continue...")

# 4. Delay calibration (K0)
gaincal(vis=ms_name, caltable=ms_name+'.K0', field=fluxcal, refant=refant,
        spw=spw_range, gaintype='K', solint='inf', combine='scan', minsnr=5,
        gaintable=[ms_name+'.antpos', ms_name+'.G0'])

#plotms(vis=ms_name+'.K0', xaxis='antenna1', yaxis='delay', coloraxis='baseline')
#time.sleep(20)
#input("Close the plotms window and press Enter to continue...")

# 5. Bandpass calibration (B0)
bandpass(vis=ms_name, caltable=ms_name+'.B0', field=fluxcal, spw='',
         refant=refant, combine='scan', solint='inf', bandtype='B',
         gaintable=[ms_name+'.antpos', ms_name+'.G0', ms_name+'.K0'])

#plotms(vis=ms_name+'.B0', field=fluxcal, xaxis='chan', yaxis='amp',
       #coloraxis='corr', iteraxis='antenna', gridrows=2, gridcols=2)
#time.sleep(300)
#input("Close the plotms window and press Enter to continue...")

#plotms(vis=ms_name+'.B0', field=fluxcal, xaxis='chan', yaxis='phase',
       #coloraxis='corr', plotrange=[-1, -1, -180, 180], iteraxis='antenna',
       #gridrows=2, gridcols=2)
#time.sleep(250)
#input("Close the plotms window and press Enter to continue...")
# 6. Final amplitude + phase gaincal (G1)
gaincal(vis=ms_name, caltable=ms_name+'.G1', field=fluxcal, spw=spw_range,
        solint='inf', refant=refant, gaintype='G', calmode='ap',
        solnorm=False,
        gaintable=[ms_name+'.antpos', ms_name+'.K0', ms_name+'.B0'],
        interp=['', '', 'nearest'])


gaincal(vis=ms_name, caltable=ms_name+'.G1', field=phasecals, spw=spw_range,
            solint='inf', refant=refant, gaintype='G', calmode='ap',
            gaintable=[ms_name+'.antpos', ms_name+'.K0', ms_name+'.B0'],
            append=True)

#plotms(vis=ms_name+'.G1', xaxis='time', yaxis='amp', gridrows=1, gridcols=2,
       #iteraxis='corr', coloraxis='baseline')
#time.sleep(120)
#input("Close the plotms window and press Enter to continue...")
#plotms(vis=ms_name+'.G1', xaxis='time', yaxis='phase', gridrows=1, gridcols=2,
       #iteraxis='corr', coloraxis='baseline', plotrange=[-1, -1, -180, 180])
#time.sleep(120)
#input("Close the plotms window and press Enter to continue...")
# 7. Flux scaling
myscale = fluxscale(vis=ms_name, caltable=ms_name+'.G1',
                    fluxtable=ms_name+'.fluxscale1',
                    reference=[fluxcal],
                    transfer=[phasecals],
                    incremental=False)

# 8. Apply calibration to flux and phase calibrators (excluding polcal)
caltables = [ms_name+'.antpos', ms_name+'.fluxscale1', ms_name+'.K0', ms_name+'.B0']
for field in [fluxcal ,phasecals]:
    applycal(vis=ms_name, field=field, gaintable=caltables,
             gainfield=['', field, '', ''], interp=['', 'nearest', '', ''], calwt=False)

# 9. Apply calibration to science fields (adjust field='2~65' as needed)
applycal(vis=ms_name, field='3~66', gaintable=caltables,
         gainfield=['', phasecals, '', ''], interp=['', 'nearest', '', ''], calwt=False)

flagdata(vis=ms_name, mode='rflag', datacolumn='corrected', timecutoff=4.0, freqcutoff=4.0, action='apply')

# 10. Plot corrected data for inspection
#plotms(vis=ms_name, field='1', correlation='RR,LL',
           #avgtime='60', xaxis='channel', yaxis='amp',
           #ydatacolumn='corrected', coloraxis='corr')
#time.sleep(180)
#input("Close the plotms window and press Enter to continue...")
#plotms(vis=ms_name, field='2', correlation='RR,LL',
           #avgtime='60', xaxis='channel', yaxis='amp',
           #ydatacolumn='corrected', coloraxis='corr')
#input("Close the plotms window and press Enter to continue...")
#plotms(vis=ms_name, field='67', correlation='RR,LL',
           #avgtime='60', xaxis='channel', yaxis='amp',
           #ydatacolumn='corrected', coloraxis='corr')
#input("Close the plotms window and press Enter to continue...")

#plotms(vis=ms_name, field=fluxcal, correlation='RR,LL',
       #avgtime='60', xaxis='channel', yaxis='phase',
       #ydatacolumn='corrected', coloraxis='corr', plotrange=[-1, -1, -180, 180])
#time.sleep(180)
#input("Close the plotms window and press Enter to continue...")

#plotms(vis=ms_name, field=phasecals, correlation='RR,LL',
           #avgtime='60', xaxis='channel', yaxis='phase',
           #ydatacolumn='corrected', coloraxis='corr', plotrange=[-1, -1, -180, 180])
#time.sleep(180)
#input("Close the plotms window and press Enter to continue...")
#plotms(vis=ms_name, field=polcal, correlation='RR,LL',
           #avgtime='60', xaxis='channel', yaxis='phase',
           #ydatacolumn='corrected', coloraxis='corr', plotrange=[-1, -1, -180, 180])
#input("Close the plotms window and press Enter to continue...")

# 11. Split calibrated fields into separate MS files
msmd.open(ms_name)
field_names = msmd.fieldnames()
for field in field_names:
    output_ms = field.replace("_", "_") + '.ms'
    split(vis=ms_name, outputvis=output_ms, field=field, datacolumn='corrected')
    print('Split field', field, 'into', output_ms)
msmd.done()




