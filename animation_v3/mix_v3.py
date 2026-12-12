import numpy as np, scipy.io.wavfile as w
exec(open('mix2.py').read().split('# SFX')[0])   # dialogue + music bus + ducking, as in v2
PACK='/mnt/user-data/uploads/Downloads/mm_sfx_pack2.wav'
IDX=[["audience_gasp",0,71040],["bangles",95040,57600],["body_thud",176640,48000],["chappal_spin",248640,38400],["chase_run",311040,144000],["cooker",479040,96000],["ding_pop",599040,28800],["dizzy_birds",651840,96000],["door_bang",771840,48000],["freeze_clunk",843840,42240],["kitchen_sizzle",910080,288000],["mobile_game",1222080,105600],["room_tone",1351680,384000],["rubber_stretch",1759680,57600],["sitcom_laugh",1841280,119040],["stomp_fast",1984320,76800],["zoom_whoosh_a",2085120,23040],["zoom_whoosh_b",2132160,23040]]
_sr,_p=w.read(PACK); _p=_p.astype(np.float32)/32768
P={n:_p[s:s+l] for n,s,l in IDX}
def sfx2(n,t,target,maxlen=None,fi=0.003,fo=0.05,loop_to=None):
    x=P[n]
    if loop_to: x=np.tile(x,int(np.ceil(loop_to*SR/len(x))))[:int(loop_to*SR)]
    if maxlen: x=x[:int(maxlen*SR)]
    x=fade(x,fi,fo); g=min(10**((target-rms(x))/20), 10**(-6/20)/(np.abs(x).max()+1e-9)); put(out,x*g,t)
# ambience beds
sfx2('room_tone',10.24,-40,loop_to=22.0,fi=0.4,fo=0.5)
sfx2('kitchen_sizzle',10.24,-36,maxlen=3.0,fi=0.2,fo=0.8)
# beats (v2 kit, kept)
sfx('phone_vibrate',12.95,-31)
sfx('whoosh_time',15.35,-24)
sfx('clock_tick',15.75,-29)
sfx('gulp',20.1,-21)
sfx('heartbeat',25.9,-27)
sfx('drama_hit',27.84,-19,fo=0.4)
sfx('record_scratch',32.28,-18)
sfx('crickets',32.7,-31,maxlen=0.7,fo=0.3)
sfx('sting',35.55,-21)
sfx('chappal_whoosh',37.05,-24)
sfx('chappal_slap',37.38,-17)
old=L('kw/slap.wav'); old=old*min(10**((-20-rms(old))/20),10**(-8/20)/np.abs(old).max()); put(out,old,37.38)
# new variants
sfx2('ding_pop',2.62,-24)
sfx2('door_bang',10.18,-21)
sfx2('bangles',10.6,-25)
sfx2('mobile_game',13.3,-29,maxlen=2.0,fo=0.3)
sfx2('cooker',15.7,-23,maxlen=1.3,fo=0.3)
sfx2('stomp_fast',16.9,-23)
sfx2('zoom_whoosh_b',17.85,-21)
sfx2('bangles',18.2,-25); sfx2('bangles',19.2,-27)
sfx2('bangles',24.95,-29)
sfx2('zoom_whoosh_a',25.97,-21); sfx2('rubber_stretch',26.05,-25)
sfx2('zoom_whoosh_b',26.49,-21)
sfx2('zoom_whoosh_a',27.19,-21); sfx2('rubber_stretch',27.25,-25)
sfx2('audience_gasp',28.25,-27,fo=0.4)
sfx2('freeze_clunk',32.3,-21)
sfx2('bangles',35.7,-25)
sfx2('chappal_spin',37.0,-21)
sfx2('body_thud',37.62,-21)
sfx2('dizzy_birds',37.75,-25,fo=0.4)
sfx2('chase_run',39.25,-25,fo=0.5)
sfx2('sitcom_laugh',39.35,-25,fo=0.6)
pk=np.max(np.abs(out)); out=out/pk*0.92
w.write('mix3.wav',SR,(out*32767).astype(np.int16)); print('peak',20*np.log10(pk))
