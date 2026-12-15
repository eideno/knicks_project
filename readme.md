## Did the 2026 Knicks Make the Biggest Playoff Jump in NBA History?

A data pipeline that ranks each NBA playoff team from 1984 (the first year the 16 team format began) based on how much better the team performed in the postseason compared to the regular season. It scrapes standings pages from Basketball Reference, cleans and merges both seasons' data, computes two "jump" metrics (rank jump, win % jump), and populates a Streamlit application to show the ranking for the 2026 Knicks among all time. For basketball fans and analysts interested in testing that hypothesis with data instead of opinions.


## How to Run

1. Clone the repo, open it in VS Code, then **Reopen in Container** (requires Docker Desktop); the container is based on the course image `mafudge/ist356`.

2. Execute the pipeline (extract -> transform -> load) in the repo directory:
      `python code/pipeline.py`. Unprocessed pages will be cached in `cache/raw/` (included in the repo), so execution only takes seconds. In case the cache does not exist, the first execution will download 86 pages in ~6 minutes (with a 4 second interval between requests due to the website's rate limiting).

3. Launch the dashboard: 
`streamlit run code/dashboard.py`

4. Execute the tests:
   `pytest tests`


## Project Structure

- `code/extract.py` -> downloads and caches standings pages (requests, error handling, caching)
- `code/transform.py` -> parsing HTML tables, cleaning team names, merging seasons, calculating both metrics, writing to `cache/playoff_jumps.csv`
- `code/pipeline.py` -> executes all steps in order
- `code/dashboard.py` -> Streamlit + Plotly dashboard with a metric dropdown
- `notebooks/explore.ipynb` -> exploration of the raw table structure
- `tests/` -> unit tests (individual functions), smoke test (whole transform)


## Data Sources

- Basketball Reference Regular Season Standings: `basketball-reference.com/leagues/NBA_{season}_standings.html`
- Basketball Reference Playoff Standings: `basketball-reference.com/playoffs/NBA_{season}_standings.html`

NBA Seasons from 1984 to 2026


## AI Use Statement

I used Claude for planning stages in the pipeline and debugging. I investigated the actual structure of tables at Basketball Reference on my own in a Jupyter notebook, which I then used to write the transform stage. Claude suggested code was wrong or needed to be adjusted several times: a chart margin configuration by Claude cut off team names in the Streamlit application, while the fix of adding theme=None option disabled automatic margins at Streamlit side (automargin=True solved this problem). I was also able to find bugs in my code, e.g., an incorrect order of merge that silently passed non-playoff teams.
