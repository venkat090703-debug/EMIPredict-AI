"""One colour system for every chart (EDA figures + Streamlit app)."""

# Eligibility is a *state*, so it uses the status palette (always shown with a label).
STATUS = {"Eligible": "#0aac23", "High_Risk": "#f18a59", "Not_Eligible": "#dc3c3d"}

# Categorical slots, fixed order (identity e.g. EMI scenario / model name)
CATEGORICAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]

SEQ_BLUE = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
PRIMARY = "#257de0"
DIVERGING = ["#257de0", "#f0f0f0", "#f47230"]   # negative / neutral / positive

TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"
