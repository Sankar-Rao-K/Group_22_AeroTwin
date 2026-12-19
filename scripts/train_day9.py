"""Train a seeded Day 9 rod PINN and compare it with the finite-difference reference.

This run is experimental until it has been executed and its metrics reviewed.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from src.physics.config import load_config
from src.pinn.problems import Rod1D, Sizes
from src.pinn.train import TrainConfig, train
from src.pinn.evaluation import evaluate_rod


def run(steps: int, seed: int, out_dir: Path) -> dict:
    config = load_config()
    problem = Rod1D(config, Sizes(pde=2000, boundary=400))
    cfg = TrainConfig(adam_steps=steps, seed=seed, log_every=max(1, steps // 20))
    result = train(problem, cfg, verbose=True)
    evaluation = evaluate_rod(result.model, config, nx=101, requested_dt=0.1)
    metrics = evaluation['metrics']
    metrics.update({'case':'rod_1d_day9','seed':seed,'adam_steps':steps,'train_seconds':result.seconds,
                    'alpha_m2_s':problem.alpha,'reference_shape':list(evaluation['reference_K'].shape),
                    'status':'smoke' if steps < 1000 else 'training run; review before reporting'})
    out_dir.mkdir(parents=True, exist_ok=True)
    torch.save({'state_dict':result.model.state_dict(),'lower':result.model.lower.cpu(),
                'upper':result.model.upper.cpu(),'t0':result.model.t0,'dT':result.model.dT},out_dir/'day9_rod.pt')
    (out_dir/'day9_rod.json').write_text(json.dumps({'metrics':metrics,'history':result.history},indent=2),encoding='utf-8')
    return metrics


def main() -> None:
    parser=argparse.ArgumentParser(description='Run the Day 9 1D forward PINN and reference comparison.')
    parser.add_argument('--steps',type=int,default=500,help='Adam steps; short smoke run by default')
    parser.add_argument('--seed',type=int,default=2026)
    parser.add_argument('--output',type=Path,default=Path('results/day9'))
    args=parser.parse_args()
    if args.steps < 1: parser.error('--steps must be positive')
    print(json.dumps(run(args.steps,args.seed,args.output),indent=2))


if __name__=='__main__':
    main()
