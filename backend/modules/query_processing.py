<<<<<<< HEAD
import re
import math
from datetime import datetime, date
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# =========================================================
# QueryResult: unified output surface
# =========================================================

class QueryResult:
    """Wrapper around results to keep consistent outputs."""

    def __init__(self, intent: str, result: Any, details: Dict[str, Any]):
        self.intent = intent
        self.result = result
        self.details = details or {}

        # Human-readable message
        if result is None:
            self.message = self.details.get("error") or f"❌ Could not understand the query. (intent={intent})"
        else:
            # Build a nicer message when we can
            parts = []
            if intent == "aggregation":
                agg = self.details.get("agg")
                col = self.details.get("column")
                by = self.details.get("by")
                if agg and col:
                    if by:
                        parts.append(f"{agg} of '{col}' by '{by}'")
                    else:
                        parts.append(f"{agg} of '{col}'")
            elif intent == "topk":
                n = self.details.get("n")
                col = self.details.get("column")
                direction = self.details.get("direction")
                if col and n:
                    dir_word = "largest" if direction == "desc" else "smallest"
                    parts.append(f"Top {n} {dir_word} by '{col}'")
            elif intent == "value_counts":
                col = self.details.get("column")
                if col:
                    parts.append(f"Value counts for '{col}'")
            elif intent == "unique":
                col = self.details.get("column")
                if col:
                    parts.append(f"Unique values in '{col}'")
            elif intent == "preview":
                parts.append("Preview rows")
            elif intent == "filter_preview":
                parts.append("Filtered rows")
            if self.details.get("date_filter_applied"):
                parts.append("(date filter applied)")
            self.message = "✅ " + ("; ".join(parts) if parts else f"Query executed (intent={intent})")

    @property
    def scalar(self):
        """Return numeric result if available, else None."""
        if isinstance(self.result, (int, float, np.number)):
            return float(self.result)
        return None

    @property
    def series(self):
        """Return pandas Series if available, else None."""
        if isinstance(self.result, pd.Series):
            return self.result
        return None

    @property
    def dataframe(self):
        """Return pandas DataFrame if available, else None."""
        if isinstance(self.result, pd.DataFrame):
            return self.result
        return None

    @property
    def plot_suggestion(self):
        """Suggest a plot type based on the result + details."""
        if self.details.get("plot") in {"bar", "line", "hist", "heatmap"}:
            return self.details["plot"]

        # Fallback heuristics
        if self.intent in {"topk", "value_counts", "aggregation"} and self.dataframe is not None:
            # groupby agg returns small dataframe typically -> bar chart
            if self.dataframe.shape[1] in (2, 3) and self.dataframe.shape[0] <= 50:
                return "bar"
        if self.series is not None:
            # index numeric/date -> line, else bar
            try:
                if pd.api.types.is_numeric_dtype(self.series.index) or pd.api.types.is_datetime64_any_dtype(self.series.index):
                    return "line"
            except Exception:
                pass
            return "bar"
        if self.dataframe is not None:
            # If correlation matrix requested
            if self.details.get("is_correlation"):
                return "heatmap"
            if self.dataframe.shape[1] <= 5:
                return "bar"
            return "heatmap"
        return None

    def __repr__(self):
        return f"QueryResult(intent={self.intent}, details={self.details})"


# =========================================================
# Text helpers + fuzzy matching
# =========================================================

_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12
}

def _normalize(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

def _tokens(s: str) -> List[str]:
    return [t for t in _normalize(s).split() if t]

def _levenshtein(a: str, b: str) -> int:
    # Simple DP edit distance
    la, lb = len(a), len(b)
    dp = list(range(lb + 1))
    for i in range(1, la + 1):
        prev = dp[0]
        dp[0] = i
        for j in range(1, lb + 1):
            cur = dp[j]
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
            prev = cur
    return dp[lb]

def _best_column_match(df: pd.DataFrame, phrase: str, prefer_numeric: bool = False) -> Optional[str]:
    """
    Fuzzy column matcher using:
      - exact/substring match
      - token overlap
      - small edit distance
    """
    if not isinstance(phrase, str) or not phrase.strip():
        return None
    phrase_n = _normalize(phrase)

    cols = list(map(str, df.columns))
    # Exact or substring
    for c in cols:
        c_n = _normalize(c)
        if c_n == phrase_n or phrase_n in c_n or c_n in phrase_n:
            if not prefer_numeric or pd.api.types.is_numeric_dtype(df[c]):
                return c

    # Score: token overlap + inverse edit distance
    p_toks = set(_tokens(phrase))
    best_col, best_score = None, -math.inf
    for c in cols:
        c_n = _normalize(c)
        c_toks = set(_tokens(c))
        overlap = len(p_toks & c_toks)
        edit = _levenshtein(phrase_n, c_n)
        # lower edit distance is better; add small weight for overlap and substring
        substring_bonus = 1.0 if (phrase_n in c_n or c_n in phrase_n) else 0.0
        score = (overlap * 2.0) + substring_bonus + max(0.0, 5.0 - edit)  # cap edit contribution
        # nudge numeric-first when requested
        if prefer_numeric and pd.api.types.is_numeric_dtype(df[c]):
            score += 0.5
        if score > best_score:
            best_col, best_score = c, score
    return best_col

def _match_columns_in_text(df: pd.DataFrame, query: str, prefer_numeric: bool = False) -> List[str]:
    """
    Return likely columns mentioned in the query, ordered by confidence.
    We try quoted first, then fuzzy from query n-grams.
    """
    q = query
    cols_found: List[str] = []
    used = set()

    # Quoted names
    for m in re.finditer(r"['\"]([^'\"]+)['\"]", q):
        col = _best_column_match(df, m.group(1), prefer_numeric=prefer_numeric)
        if col and col not in used:
            used.add(col)
            cols_found.append(col)

    # Try each token or bigram
    words = _tokens(q)
    grams: List[str] = []
    grams.extend(words)
    grams.extend([" ".join(words[i:i+2]) for i in range(len(words)-1)])
    grams.extend([" ".join(words[i:i+3]) for i in range(len(words)-2)])
    for g in grams:
        col = _best_column_match(df, g, prefer_numeric=prefer_numeric)
        if col and col not in used and (g in _normalize(col) or _normalize(col) in g or len(g) >= 3):
            used.add(col)
            cols_found.append(col)

    # Keep order but unique
    return cols_found

def _extract_top_n(query: str) -> Optional[int]:
    m = re.search(r"\btop\s+(\d+)\b", query, flags=re.I)
    if m:
        return int(m.group(1))
    m = re.search(r"\bfirst\s+(\d+)\b", query, flags=re.I)
    if m:
        return int(m.group(1))
    m = re.search(r"\b(?:show|return)\s+(\d+)\s+(?:rows|records|items)\b", query, flags=re.I)
    if m:
        return int(m.group(1))
    return None

def _extract_sort_direction(query: str) -> Optional[str]:
    q = query.lower()
    if any(w in q for w in ["top", "largest", "highest", "desc", "descending"]):
        return "desc"
    if any(w in q for w in ["bottom", "smallest", "lowest", "asc", "ascending"]):
        return "asc"
    return None

def _extract_groupby_col(df: pd.DataFrame, query: str) -> Optional[str]:
    m = re.search(r"\bby\s+([a-zA-Z0-9_\-\.\s]+)", query, flags=re.I)
    if m:
        return _best_column_match(df, m.group(1).strip(), prefer_numeric=False)
    return None

def _extract_aggregation(query: str) -> Optional[str]:
    q = query.lower()
    agg_map = {
        "average": "mean", "avg": "mean", "mean": "mean",
        "sum": "sum", "total": "sum",
        "count": "count", "how many": "count", "number of": "count",
        "max": "max", "highest": "max", "largest": "max",
        "min": "min", "lowest": "min", "smallest": "min",
        "median": "median", "std": "std", "variance": "var",
    }
    for k, v in agg_map.items():
        if k in q:
            return v
    return None

def _find_numeric_columns(df: pd.DataFrame) -> List[str]:
    return [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]

def _find_datetime_columns(df: pd.DataFrame) -> List[str]:
    cols = []
    for c in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[c]):
            cols.append(c)
            continue
        # try a quick parse sample
        sample = df[c].astype(str).head(25)
        hits = 0
        for v in sample:
            try:
                pd.to_datetime(v, errors="raise")
                hits += 1
            except Exception:
                pass
        if hits >= max(5, int(0.6 * len(sample))):
            cols.append(c)
    return cols

def _month_name_to_number(s: str) -> Optional[int]:
    return _MONTHS.get(s.lower())

def _parse_date_token(s: str) -> Optional[pd.Timestamp]:
    try:
        return pd.to_datetime(s, errors="raise")
    except Exception:
        return None

def _end_of_month(ts: pd.Timestamp) -> pd.Timestamp:
    next_m = (ts.to_period("M") + 1).to_timestamp()
    return next_m - pd.Timedelta(days=1)

def _detect_date_filter(df: pd.DataFrame, query: str) -> Dict[str, Any]:
    """
    Return a dict like:
      {"date_col": str, "start": Timestamp|None, "end": Timestamp|None, "on": Timestamp|None}
    or {} if no date signal.
    Supported phrases:
      - in June 2020 / in 2020 / in Mar 2021
      - on 2020-06-15
      - before 2021-03, after 2020-06
    """
    dt_cols = _find_datetime_columns(df)
    if not dt_cols:
        return {}

    q = query.lower()
    date_col = None
    # Prefer a datetime column mentioned in the query
    for c in dt_cols:
        if _normalize(c) in _normalize(q):
            date_col = c
            break
    if not date_col:
        date_col = dt_cols[0]

    # on <date>
    m = re.search(r"\bon\s+([0-9]{4}\-[0-9]{1,2}\-[0-9]{1,2})\b", q)
    if m:
        ts = _parse_date_token(m.group(1))
        if ts is not None:
            return {"date_col": date_col, "on": ts}

    # in <month> <year> OR <monthname> <year>
    m = re.search(r"\bin\s+([a-zA-Z]+)\s+([0-9]{4})\b", q)
    if m:
        month = _month_name_to_number(m.group(1))
        year = int(m.group(2))
        if month:
            start = pd.Timestamp(year=year, month=month, day=1)
            end = _end_of_month(start)
            return {"date_col": date_col, "start": start, "end": end}

    # in <year>
    m = re.search(r"\bin\s+([0-9]{4})\b", q)
    if m:
        year = int(m.group(1))
        start = pd.Timestamp(year=year, month=1, day=1)
        end = pd.Timestamp(year=year, month=12, day=31)
        return {"date_col": date_col, "start": start, "end": end}

    # before / after YYYY-MM or YYYY
    m = re.search(r"\bbefore\s+([0-9]{4})(?:\-([0-9]{1,2}))?\b", q)
    if m:
        year = int(m.group(1))
        month = int(m.group(2)) if m.group(2) else 1
        end = pd.Timestamp(year=year, month=month, day=1) - pd.Timedelta(days=1)
        return {"date_col": date_col, "end": end}

    m = re.search(r"\bafter\s+([0-9]{4})(?:\-([0-9]{1,2}))?\b", q)
    if m:
        year = int(m.group(1))
        month = int(m.group(2)) if m.group(2) else 12
        start = _end_of_month(pd.Timestamp(year=year, month=month, day=1)) + pd.Timedelta(days=1)
        return {"date_col": date_col, "start": start}

    return {}


# =========================================================
# Detector (turn query → plan)
# =========================================================

class QueryDetector:
    """Detects user intent from natural language queries."""

    def __init__(self, df: pd.DataFrame):
        self.df = df

    def detect(self, query: str) -> Dict[str, Any]:
        q = query.strip()
        q_l = q.lower()

        # Matched columns (possible targets)
        matched_cols = _match_columns_in_text(self.df, q, prefer_numeric=False)
        matched_num_cols = [c for c in matched_cols if pd.api.types.is_numeric_dtype(self.df[c])]
        num_cols_all = _find_numeric_columns(self.df)

        # Date filter (may be used with any intent)
        date_filter = _detect_date_filter(self.df, q)

        # value counts / unique
        if "value counts" in q_l or "frequency" in q_l or "freq" in q_l:
            col = matched_cols[0] if matched_cols else None
            return {"intent": "value_counts", "column": col, "date_filter": date_filter}
        if "unique" in q_l or "distinct" in q_l:
            col = matched_cols[0] if matched_cols else None
            return {"intent": "unique", "column": col, "date_filter": date_filter}

        # correlation
        if "correlation" in q_l or "corr" in q_l or "heatmap" in q_l:
            return {"intent": "correlation", "date_filter": date_filter}

        # histogram / distribution
        if "hist" in q_l or "histogram" in q_l or "distribution" in q_l:
            target = matched_num_cols[0] if matched_num_cols else (num_cols_all[0] if num_cols_all else None)
            return {"intent": "histogram", "column": target, "date_filter": date_filter}

        # Top/bottom / sorting
        direction = _extract_sort_direction(q)
        if direction:
            n = _extract_top_n(q) or 5
            by = None
            # "by <col>" pattern or numeric col mention
            by = _extract_groupby_col(self.df, q) or (matched_num_cols[0] if matched_num_cols else (num_cols_all[0] if num_cols_all else None))
            return {"intent": "topk", "n": n, "direction": direction, "column": by, "date_filter": date_filter}

        # Aggregations
        agg = _extract_aggregation(q)
        if agg:
            # pick target column: prefer numeric from matches; else first numeric
            target = matched_num_cols[0] if matched_num_cols else (num_cols_all[0] if num_cols_all else None)
            by = _extract_groupby_col(self.df, q)
            return {"intent": "aggregation", "agg": agg, "column": target, "by": by, "date_filter": date_filter}

        # If user mentions a column + a date filter, default to SUM (very common)
        if date_filter and (matched_num_cols or num_cols_all):
            target = matched_num_cols[0] if matched_num_cols else num_cols_all[0]
            return {"intent": "aggregation", "agg": "sum", "column": target, "by": None, "date_filter": date_filter}

        # Preview
        if any(w in q_l for w in ["show", "preview", "head", "first rows", "sample"]):
            return {"intent": "preview", "n": _extract_top_n(q) or 5, "date_filter": date_filter}

        # Unknown
        return {"intent": "unknown", "date_filter": date_filter}


# =========================================================
# Executor (plan → result)
# =========================================================

class QueryEngine:
    """Executes detected queries on the dataframe."""

    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.detector = QueryDetector(df)

    def _apply_date_filter(self, df: pd.DataFrame, dfilt: Dict[str, Any]) -> Tuple[pd.DataFrame, bool]:
        if not dfilt:
            return df, False
        date_col = dfilt.get("date_col")
        if not date_col or date_col not in df.columns:
            # try first datetime col
            dt_cols = _find_datetime_columns(df)
            if not dt_cols:
                return df, False
            date_col = dt_cols[0]

        df2 = df.copy()
        df2[date_col] = pd.to_datetime(df2[date_col], errors="coerce")
        mask = pd.Series(True, index=df2.index)
        if dfilt.get("on") is not None:
            on = pd.Timestamp(dfilt["on"]).normalize()
            mask &= df2[date_col].dt.normalize() == on
        if dfilt.get("start") is not None:
            mask &= df2[date_col] >= pd.Timestamp(dfilt["start"])
        if dfilt.get("end") is not None:
            mask &= df2[date_col] <= pd.Timestamp(dfilt["end"])
        return df2[mask], True

    def run(self, query: str, enable_llm_fallback: bool = False) -> QueryResult:
        plan = self.detector.detect(query)
        intent = plan["intent"]
        date_filter = plan.get("date_filter") or {}
        df2, date_applied = self._apply_date_filter(self.df, date_filter)

        # -------- aggregation ----------
        if intent == "aggregation":
            agg_func = plan.get("agg")
            col = plan.get("column")
            by = plan.get("by")

            if not col:
                return QueryResult(intent, None, {"error": "No numeric column found for aggregation."})

            if by:
                if by not in df2.columns:
                    return QueryResult(intent, None, {"error": f"Group-by column '{by}' not found."})
                if agg_func == "count":
                    out = df2.groupby(by)[col].count().reset_index(name=f"{col}_count")
                else:
                    out = df2.groupby(by)[col].agg(agg_func).reset_index()
                return QueryResult(
                    intent,
                    out,
                    {"column": col, "agg": agg_func, "by": by, "date_filter_applied": date_applied, "plot": "bar"}
                )

            # scalar aggregation
            if agg_func == "count":
                val = int(df2[col].count())
            else:
                try:
                    val = float(getattr(df2[col], agg_func)())
                except Exception:
                    return QueryResult(intent, None, {"error": f"Aggregation '{agg_func}' not supported."})

            return QueryResult(
                intent,
                val,
                {"column": col, "agg": agg_func, "date_filter_applied": date_applied}
            )

        # -------- topk ----------
        if intent == "topk":
            n = int(plan.get("n") or 5)
            col = plan.get("column")
            direction = plan.get("direction", "desc")
            if not col:
                return QueryResult(intent, None, {"error": "No numeric column found for ranking."})
            if col not in df2.columns:
                return QueryResult(intent, None, {"error": f"Column '{col}' not found."})
            asc = direction == "asc"
            out = df2.sort_values(by=col, ascending=asc).head(n)
            return QueryResult(intent, out, {"column": col, "n": n, "direction": direction, "date_filter_applied": date_applied, "plot": "bar"})

        # -------- value_counts ----------
        if intent == "value_counts":
            col = plan.get("column")
            if not col:
                # pick first non-numeric to show frequencies
                candidates = [c for c in df2.columns if not pd.api.types.is_numeric_dtype(df2[c])]
                col = candidates[0] if candidates else df2.columns[0]
            vc = df2[col].value_counts(dropna=False)
            return QueryResult(intent, vc, {"column": col, "date_filter_applied": date_applied, "plot": "bar"})

        # -------- unique ----------
        if intent == "unique":
            col = plan.get("column")
            if not col:
                col = df2.columns[0]
            vals = pd.Series(sorted(df2[col].dropna().unique()))
            vals.name = col
            return QueryResult(intent, vals, {"column": col, "date_filter_applied": date_applied})

        # -------- histogram ----------
        if intent == "histogram":
            col = plan.get("column")
            if not col:
                num_cols = _find_numeric_columns(df2)
                if not num_cols:
                    return QueryResult(intent, None, {"error": "No numeric column available for histogram."})
                col = num_cols[0]
            s = df2[col].dropna()
            s.name = col
            return QueryResult(intent, s, {"column": col, "date_filter_applied": date_applied, "plot": "hist"})

        # -------- correlation ----------
        if intent == "correlation":
            num_cols = _find_numeric_columns(df2)
            if len(num_cols) < 2:
                return QueryResult(intent, None, {"error": "Need at least two numeric columns for correlation."})
            corr = df2[num_cols].corr()
            return QueryResult(intent, corr, {"is_correlation": True, "date_filter_applied": date_applied, "plot": "heatmap"})

        # -------- preview ----------
        if intent == "preview":
            n = int(plan.get("n") or 5)
            return QueryResult(intent, df2.head(n), {"n": n, "date_filter_applied": date_applied})

        # -------- unknown ----------
        return QueryResult("unknown", None, {"query": query})

# =========================================================
# Public API
# =========================================================

def run_nl_query(df: pd.DataFrame, query: str, enable_llm_fallback: bool = False) -> QueryResult:
    engine = QueryEngine(df)
    return engine.run(query, enable_llm_fallback)
=======
# backend/modules/query_processing.py
from typing import Dict, Any
from ..services.together_ai_service import together_query
import json

def build_intent_prompt(user_query: str, df_sample_csv: str = None):
    """
    Compose a prompt to ask TogetherAI to convert an English question into a structured JSON intent.
    Example output:
    {
      "action": "aggregate",
      "params": {"by":"region", "column":"sales", "agg":"mean"}
    }
    """
    base = f"You are a data assistant. Convert the user request into a JSON object with keys 'action' and 'params'.\nUser request: \"{user_query}\"\n"
    base += "Possible actions: describe, plot, aggregate, filter, top_n. Params depend on action. Return valid JSON only.\n"
    if df_sample_csv:
        base += f"CSV sample:\n{df_sample_csv}\n"
    return base

def parse_intent_with_together(user_query: str, df_sample_csv: str = None):
    prompt = build_intent_prompt(user_query, df_sample_csv)
    res = together_query(prompt)
    if not isinstance(res, dict):
        return {"action": "describe", "params": {}}
    if res.get("error"):
        return {"action": "describe", "params": {}}
    text = res.get("text", "")
    # Try to parse JSON out of text
    try:
        # Sometimes model returns code block; attempt to extract JSON substring
        import re
        m = re.search(r"\{.*\}", text, flags=re.DOTALL)
        jtxt = m.group(0) if m else text
        return json.loads(jtxt)
    except Exception:
        # fallback heuristic
        q = user_query.lower()
        if "plot" in q or "graph" in q:
            return {"action": "plot", "params": {}}
        if "mean" in q or "average" in q:
            return {"action": "aggregate", "params": {}}
        return {"action": "describe", "params": {}}
>>>>>>> 780149116b29897be6a1daee83a65deb93798652
