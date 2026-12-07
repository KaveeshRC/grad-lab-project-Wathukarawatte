from pathlib import Path
from collections import defaultdict
import json
import random
import re

base = Path("/path/to/brats_nnunet_work")

labels_dir = base / "raw/Dataset501_BraTS2024PT/labelsTr"

split_file = (base/"preprocessed/Dataset501_BraTS2024PT"/"splits_final.json")

case_ids = []

for p in labels_dir.glob("*.nii.gz"):
    case_id = p.name.removesuffix(".nii.gz")
    case_ids.append(case_id)

case_ids.sort()

assert len(case_ids) == 1621
assert len(case_ids) == len(set(case_ids))

patients = defaultdict(list)

for case_id in case_ids:
    match = re.fullmatch(r"(.+)[_-](\d{3})", case_id)
    if match is None:
        raise ValueError(f"Unexpected case ID: {case_id}")

    patient_id = match.group(1)
    patients[patient_id].append(case_id)

patient_ids = sorted(patients)

assert len(patient_ids) == 731

rng = random.Random(12345)
rng.shuffle(patient_ids)

n_train = int(0.8 * len(patient_ids))

train_patients = set(patient_ids[:n_train])
val_patients = set(patient_ids[n_train:])

train_cases = []

for patient in train_patients:
    for case in patients[patient]:
        train_cases.append(case)

train_cases.sort()

val_cases = []

for patient in val_patients:
    for case in patients[patient]:
        val_cases.append(case)

val_cases.sort()

assert train_patients.isdisjoint(val_patients)
assert set(train_cases).isdisjoint(val_cases)
assert set(train_cases) | set(val_cases) == set(case_ids)

print("Training patients:", len(train_patients))
print("Validation patients:", len(val_patients))
print("Training cases:", len(train_cases))
print("Validation cases:", len(val_cases))
print("Total cases:", len(train_cases) + len(val_cases))
print("Patient overlap:", len(train_patients & val_patients))

split = [
    {
        "train": train_cases,
        "val": val_cases
    }
]

with open(split_file, "x") as f:
    json.dump(split, f, indent=4)

print("\nSaved to:", split_file)

with open(split_file) as f:
    saved = json.load(f)

assert saved == split
print("Saved split verified successfully!")
