"""
Step 3 -> Run whole pipeline: extract -> transform -> load.
"""
from extract import extract_all
from transform import build_dataset, save_output


def run_pipeline():
    print("step 1: extract (cached pages are skipped)")
    extract_all()

    print("step 2: transform")
    df = build_dataset()

    print("step 3: load")
    save_output(df)


if __name__ == "__main__":
    run_pipeline()