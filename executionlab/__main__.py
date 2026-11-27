import argparse
import json
from pathlib import Path
from executionlab.model import Model
from executionlab.solver import solve
from executionlab.study import demo,markdown,code_hash


def strict_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('Duplicate JSON field')
        result[key]=value
    return result


def main():
    parser=argparse.ArgumentParser(description='Hypothetical capacity-constrained execution scheduling')
    parser.add_argument('command',choices=['demo','solve']);parser.add_argument('--model',type=Path);parser.add_argument('--risk-aversion',type=float,default=1e-5);parser.add_argument('--output',type=Path,default=Path('runtime/study'));args=parser.parse_args()
    try:
        args.output.mkdir(exist_ok=True,parents=True)
        if args.command=='demo':
            report=demo();(args.output/'evaluation.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');(args.output/'RESULTS.md').write_text(markdown(report));print(markdown(report))
        else:
            if not args.model:raise ValueError('solve requires --model')
            if args.model.stat().st_size>100000:raise ValueError('Model input exceeds 100 KB')
            payload=json.loads(args.model.read_text(),object_pairs_hook=strict_pairs,parse_constant=lambda value:(_ for _ in ()).throw(ValueError('Nonfinite JSON value')))
            model=Model(**payload);result=solve(model,args.risk_aversion);result.update(model=model.data(),code_sha256=code_hash(),hypothetical=True)
            (args.output/'solution.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');print(json.dumps(result['certificate'],indent=2))
        print('artifacts:',args.output)
    except (OSError,TypeError,ValueError) as error:parser.exit(2,str(error)+'\n')
if __name__=='__main__':main()
