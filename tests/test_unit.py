from transform import clean_team_name, playoff_table


def test_clean_team_name_removes_star_and_seed():
    assert clean_team_name("Boston Celtics* (1)") == "Boston Celtics"


def test_clean_team_name_leaves_clean_name_alone():
    assert clean_team_name("New York Knicks") == "New York Knicks"


def test_playoff_table_2025_has_16_teams_and_champion_first():
    df = playoff_table(2025)
    assert len(df) == 16
    assert df.iloc[0]["Team"] == "Oklahoma City Thunder"
