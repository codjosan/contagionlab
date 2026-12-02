from pathlib import Path
from contagionlab.data import load_dataset
from contagionlab.candidate_clearing import CandidateClearingEngine
from contagionlab.candidate_liquidity import CandidateLiquidityEngine
from contagionlab.candidate_contagion import CandidateContagionEngine
root=Path(__file__).resolve().parents[1]
I,C,A,H,S=load_dataset(root/'data')
clearing=CandidateClearingEngine(I,C,A)
liquidity=CandidateLiquidityEngine(I,A,H)
engine=CandidateContagionEngine((I,C,A,H,S),clearing,liquidity)
print(engine.run_scenario(S[0]))
