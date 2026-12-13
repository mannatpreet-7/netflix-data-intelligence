# Notebooks

This project keeps its exploratory logic in the reusable `src/netflix_intel`
package so the dashboard and any future notebook share exactly the same code.

To explore the data interactively:

```python
import sys
sys.path.insert(0, "../src")

from netflix_intel.data_loader import load_clean_data
from netflix_intel import analytics as an
from netflix_intel import visuals as vz

df = load_clean_data()
an.overview_metrics(df)
an.top_countries(df, 10)
vz.donut_content_type(an.content_type_split(df)).show()
```

The six dashboard pages under `app/pages/` are the canonical worked examples.