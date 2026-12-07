from pathlib import Path
import json
import os

# Setting up Paths

SOURCE = Path("/path/to/data/train")

WORK = Path("/path/to/brats_nnunet_work")

DATASET_ID = 501
DATASET_NAME = "BraTS2024PT"

DATASET_DIR = WORK / "raw" / f"Dataset{DATASET_ID:03d}_{DATASET_NAME}"

IMAGES_TR = DATASET_DIR / "imagesTr"
LABELS_TR = DATASET_DIR / "labelsTr"

# Creating Directories for output

IMAGES_TR.mkdir(parents=True, exist_ok=True)
LABELS_TR.mkdir(parents=True, exist_ok=True)

cases = []

for case in SOURCE.iterdir():
    if case.is_dir:
        cases.append(case)

cases.sort()

print(f"Found {len(cases)} cases.")
print(f"Creating the nnunet dataset at: {DATASET_DIR}")
print()

# Channel mapping according to nnunet

channels = {
    "0000": "t1n",
    "0001": "t1c",
    "0002": "t2w",
    "0003": "t2f"
}

# Creatign symbolic links

num_created = 0

for case_dir in cases:

    original_case_name = case_dir.name
    case_id = original_case_name.replace("-","_")

    for channel_number, modality in channels.items():
        source_file = (case_dir / f"{original_case_name}-{modality}.nii.gz")
        destination = (IMAGES_TR / f"{case_id}_{channel_number}.nii.gz")

        if not source_file.exists():
            raise FileNotFoundError(f"Missing source image:\n{source_file}")

        if not destination.exists():
            os.symlink(source_file, destination)


    # Segmentation
    source_seg = (case_dir / f"{original_case_name}-seg.nii.gz")
    destination_seg = (LABELS_TR / f"{case_id}.nii.gz")
        
    if not source_file.exists():
        raise FileNotFoundError(f"Missing segmentaion:\n{source_seg}")

    if not destination_seg.exists():
        os.symlink(source_seg, destination_seg)

    num_created =+ 1

    if num_created % 250 == 0:
        print(f"Processed {num_created} cases...")


# Dataset json file

dataset_json = {

    "channel_names": {
        "0": "T1n",
        "1": "T1c",
        "2": "T2w",
        "3": "T2f"
    },

    "labels": {
        "background": 0,
        "NETC": 1,
        "SNFH": 2,
        "ET": 3,
        "RC": 4
    },

    "numTraining": len(cases),

    "file_ending": ".nii.gz"
}

json_path = DATASET_DIR / "dataset.json"

with open(json_path, "w") as f:
    json.dump(json_path, f, indent=4)


print()
print("==========================================")
print("DONE")
print("==========================================")
print(f"Cases: {len(cases)}")
print(f"Dataset directory:")
print(DATASET_DIR)
print()
print(f"dataset.json created at:")
print(json_path)





