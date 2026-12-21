"""REAL Studio: auditable shot-manifest gate. Pure Python; no purchases or APIs.

Passing this gate proves structural/provenance completeness, not visual excellence.
Human review scores must be supplied separately before a production release.
"""
from dataclasses import dataclass
from typing import Literal
@dataclass(frozen=True)
class Shot:
    start_frame:int
    end_frame:int
    intent:str
    asset:str
    kind:Literal['real','still','animation']
    license:str
    credit:str=''
    reconstruction:bool=False
    continuous_pov:bool=False
    review_score:float|None=None

def audit(shots:list[Shot], frames:int, fps:int=24, threshold:float=9.5):
    assert frames>0 and fps>0 and shots
    errors=[]; warnings=[]; q=0; observed=0; motion=0; real=0; prev=0
    for i,s in enumerate(shots):
        label=f'shot {i+1}';dur=s.end_frame-s.start_frame
        if s.start_frame!=prev or dur<=0:errors.append(f'{label}: missing frames or overlap')
        prev=s.end_frame
        if not s.intent.strip() or not s.asset.strip():errors.append(f'{label}: missing illustration intent or asset')
        if s.kind not in ('real','still','animation'):errors.append(f'{label}: unknown visual type')
        if not s.license.strip():errors.append(f'{label}: unspecified rights')
        if s.kind=='real':
            real+=dur
            if not s.credit.strip():errors.append(f'{label}: missing credit')
        else:
            if not s.reconstruction:errors.append(f'{label}: reconstruction not identified')
        if s.kind=='animation':motion+=dur
        if dur/fps>10 and not s.continuous_pov:warnings.append(f'{label}: sustained shot; review rhythm')
        if s.review_score is None:warnings.append(f'{label}: editorial score missing')
        elif not 0<=s.review_score<=10:errors.append(f'{label}: invalid score')
        else:
            observed+=1;q+=s.review_score
            if s.review_score<threshold:warnings.append(f'{label}: below {threshold}/10')
    if prev!=frames:errors.append('final duration mismatch')
    return {'structural_pass':not errors,'release_pass':not errors and observed==len(shots) and all(s.review_score is not None and s.review_score>=threshold for s in shots),
            'errors':errors,'warnings':warnings,'reviewed_shots':observed,'shot_count':len(shots),
            'mean_review':q/observed if observed else None,'real_seconds':real/fps,'animated_seconds':motion/fps}
if __name__=='__main__':
    a=Shot(0,24,'show source event','source.mp4','real','CC0','Author',review_score=9.5)
    b=Shot(24,48,'show invisible mechanism','model.mp4','animation','original',reconstruction=True,review_score=9.4)
    assert audit([a,b],48)['structural_pass']
    assert not audit([a,b],48)['release_pass']
    assert not audit([a],48)['structural_pass']
    assert not audit([Shot(0,24,'intent','x','real','CC0')],24)['structural_pass']
    assert not audit([Shot(0,24,'intent','x','still','original')],24)['structural_pass']
    print('5 checks passed')
