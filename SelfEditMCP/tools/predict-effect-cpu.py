"""Nominal displacement for one packed site. No causal or endpoint claim."""
import json,sys
from audit_packed_response import audit
if __name__=="__main__":
    result=audit(sys.argv[1],sys.argv[2].split(','))
    result["mean_pred_shift"]=sum(x["change"] for x in result["rows"])/len(result["rows"])
    print(json.dumps(result,indent=2,allow_nan=False))
