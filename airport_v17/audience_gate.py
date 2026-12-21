"""Reusable, data-driven editorial gate; no customer analytics constants.
Pass observed metrics and targets as JSON. Missing data stays unmeasured.
This is not a prediction or substitute for audience testing.
"""
import json,sys
def evaluate(data):
    targets=data['targets']; observed=data.get('observed',{})
    checks={}
    for metric,target in targets.items():
        val=observed.get(metric)
        checks[metric]={'target':target,'observed':val,'pass':None if val is None else val>=target}
    return {'measurements':checks,'audience_validated':bool(checks) and all(x['pass'] is True for x in checks.values()),'test_plan':['Compare time-coded cold opens with viewers unfamiliar with the subject','Record comprehension of the promise at 15s and 30s','Check 1080p and 720p on a TV from normal viewing distance','Check captions and speech intelligibility with television speakers','After publication compare 30s retention and average view percentage at matched elapsed times and traffic sources']}
if __name__=='__main__':
    data=json.load(open(sys.argv[1]));print(json.dumps(evaluate(data),indent=2))
