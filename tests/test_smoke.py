from extract import FIRST_SEASON, LAST_SEASON
from transform import build_dataset


def test_build_dataset_runs_and_every_team_matches():
    df = build_dataset()
    assert len(df) == (LAST_SEASON - FIRST_SEASON + 1) * 16   # 16 playoff teams per season
    assert df["reg_win_pct"].isna().sum() == 0               # every playoff team found its regular season