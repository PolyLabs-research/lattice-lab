"""Verify the archive and recalculate the 92-bit probe, whole-call and matched-order timings."""
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE/name).read_text())


def check(value, recorded):
    np.testing.assert_allclose(value, recorded, rtol=1e-11, atol=1e-8)


def screen(summary):
    data = summary["screen"]
    hits = 0
    gross = post = warm = direct = 0.
    post_pairs = warm_count = direct_count = 0
    for tag in "AB":
        with np.load(HERE/"screen"/f"clocks-{tag}.npz") as z:
            h, p, w, d = (z[k] for k in ("hit","post","warm","direct"))
            hits += h.shape[1]
            gross += (h[:,:,0]-h[:,:,1]).mean(axis=0).sum()
            post += (p[:,:,:,1]-p[:,:,:,0]).mean(axis=0).sum()
            post_pairs += p.shape[1]*p.shape[2]
            warm += (w[:,:,1]-w[:,:,0]).mean(axis=0).sum()
            warm_count += z["sizes"].sum()
            direct += (d[:,:,0]-d[:,:,1]).mean(axis=0).sum()
            direct_count += d.shape[1]
    assert hits == data["hits"]
    n = data["ordinary"]
    misses = post/post_pairs
    modeled = gross/n-(1-hits/n)*misses
    check([warm/warm_count, misses, modeled, direct/direct_count],
          [data["point"]["consecutive_miss_ns"],data["point"]["post_pari_miss_ns"],
           data["point"]["post_pari_net_ns"],data["direct_net_ns"]])
    print(f"Ordinary products: {n:,}, direct recoveries: {hits:,}")
    print(f"Post-PARI miss: {misses:.2f} ns, modeled saving: {modeled:.2f} ns per product")
    print(f"Complete timing subset: {direct/direct_count:.2f} ns saved per product")


def crossover(summary):
    names = ["grouped_two","interleaved_two","grouped_three","interleaved_three","order_effect_two",
             "order_effect_three","order_by_label_count","identical_plain_grouped",
             "identical_plain_interleaved","continuous_misses"]
    blocks, earlier = [], []
    for tag in "AB":
        with np.load(HERE/"interleaved"/f"direct-control-{tag}.npz") as z:
            a,b,s = z["clocks"].mean(axis=0).T
            earlier.append(np.column_stack(((a+b)/2-s,a-b)).mean(axis=0))
        workers = []
        for worker in range(2):
            with np.load(HERE/"crossover"/f"clocks-{worker}-{tag}.npz") as z:
                t=z["cross"].mean(axis=0)
                p=t[:,:,0].copy()
                p[2:] = (p[2:]+t[2:,:,1])/2
                ds=(p-t[:,:,2]).reshape(4,-1,32).mean(axis=2)
                d2,d3=ds[1]-ds[0],ds[3]-ds[2]
                sham=(t[2:,:,0]-t[2:,:,1]).reshape(2,-1,32).mean(axis=2)
                stream=z["continuous"].mean(axis=0)
                workers.append(np.vstack((*ds,d2,d3,d3-d2,*sham,(stream[:,0]-stream[:,1])/32)).T)
        blocks.append(np.mean(workers,axis=0))
    check(np.mean(earlier,axis=0),summary["interleaved"]["mean_ns"])
    points=np.concatenate(blocks).mean(axis=0)
    rng=np.random.default_rng(92122813)
    draws=np.concatenate([sum(b[rng.integers(len(b),size=(500,len(b)))].mean(axis=1)
                              for b in blocks)/len(blocks) for _ in range(100)])
    for i,name in enumerate(names):
        tail=.05/(2*(7 if i<7 else 2 if i<9 else 1))
        bounds=np.quantile(draws[:,i], [tail,1-tail])
        check(points[i],summary["matched_order"]["saved_ns"][name])
        check(bounds,summary["matched_order"]["intervals_ns"][name])
        print(f"{name}: {points[i]:+.2f} ns [{bounds[0]:+.2f}, {bounds[1]:+.2f}]")


def repeat_controls(summary):
    report = summary["unchanged_harness_repeats"]
    archives = (("original", "interleaved"), ("repeat_1", "repeats/run-1"), ("repeat_2", "repeats/run-2"))
    runs = []
    for label, folder in archives:
        blocks = []
        for tag in "AB":
            with np.load(HERE / folder / f"direct-control-{tag}.npz") as z:
                plain1, plain2, screened = z["clocks"].mean(axis=0).T
                paired = np.column_stack(((plain1 + plain2) / 2 - screened, plain1 - plain2))
                blocks.append(paired.reshape(-1, 32, 2).mean(axis=1))
        runs.append(blocks)
        point = np.concatenate(blocks).mean(axis=0)
        check(point, report["runs"][label]["mean_ns"])
        check(repeat_intervals(blocks, 0x92DC600), report["runs"][label]["simultaneous_95_ns"])
        print(f"{label}, plain minus screened: {point[0]:+.2f} ns, identical labels: {point[1]:+.2f} ns")
    changes = []
    for original, first, second in zip(*runs):
        changes.append(np.column_stack((first[:, 0] - original[:, 0], second[:, 0] - original[:, 0])))
    check(np.concatenate(changes).mean(axis=0), report["change_from_original_ns"])
    check(repeat_intervals(changes, 92122842), report["change_simultaneous_95_ns"])


def repeat_intervals(blocks, seed):
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(100):
        samples = [block[rng.integers(len(block), size=(500, len(block)))].mean(axis=1) for block in blocks]
        draws.append(np.mean(samples, axis=0))
    return np.quantile(np.concatenate(draws), [.0125, .9875], axis=0).T


if __name__=="__main__":
    summary=read("pari92.json")
    for name,digest in summary["evidence_sha256"].items():
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(f"Changed evidence file: {name}")
    screen(summary)
    crossover(summary)
    repeat_controls(summary)
