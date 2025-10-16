# Another Python script
import numpy as np

def run_experiment():
    data = np.random.rand(5)
    print(f"Experiment data: {data}")
    return data.sum()

if __name__ == "__main__":
    total = run_experiment()
    print(f"Total sum: {total}")
