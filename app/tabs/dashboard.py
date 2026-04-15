"""RetailCo Dashboard Tab — BI-style metrics with Plotly charts."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from app.monitoring.metrics_store import get_metrics
from app.monitoring.ragas_eval import run_evaluation, get_evaluation_history


def render_dashboard():
    """Render the BI dashboard with KPIs, charts, and RAGAS evaluation."""
    st.header("Monitoring Dashboard")

    # --- Period selector ---
    period = st.radio(
        "Time period",
        options=["hourly", "daily", "weekly", "monthly", "yearly"],
        horizontal=True,
        index=1,
    )

    metrics = get_metrics(period)
    summary = metrics.get("summary", {})

    # --- Check for empty data ---
    if summary.get("total_requests", 0) == 0:
        st.info("No data yet. Start chatting with the agent to generate metrics.")
        _render_ragas_section()
        return

    # =========================================================================
    # Row 1 — KPI Cards
    # =========================================================================
    st.subheader("Key Performance Indicators")
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Requests", summary["total_requests"])
    k2.metric("Avg Latency (ms)", f"{summary['avg_latency']:.0f}")
    k3.metric("Cache Hit Rate (%)", f"{summary['cache_hit_rate'] * 100:.1f}")
    k4.metric("Est. Cost ($)", f"{summary['total_cost']:.4f}")
    k5.metric("Unresolved", summary["unresolved_count"])

    # =========================================================================
    # Row 2 — Requests Over Time & Token Consumption
    # =========================================================================
    r2c1, r2c2 = st.columns(2)

    with r2c1:
        st.subheader("Requests Over Time")
        rot = metrics.get("requests_over_time", {})
        if rot:
            df_rot = pd.DataFrame(
                {"time": list(rot.keys()), "requests": list(rot.values())}
            )
            fig_rot = px.bar(df_rot, x="time", y="requests", color_discrete_sequence=["#4F46E5"])
            fig_rot.update_layout(xaxis_title="Time", yaxis_title="Requests", showlegend=False)
            st.plotly_chart(fig_rot, use_container_width=True)
        else:
            st.info("No request timeline data.")

    with r2c2:
        st.subheader("Token Consumption")
        tot = metrics.get("tokens_over_time", {})
        if tot:
            times = list(tot.keys())
            tokens_in = [v["in"] for v in tot.values()]
            tokens_out = [v["out"] for v in tot.values()]
            fig_tok = go.Figure()
            fig_tok.add_trace(
                go.Bar(name="Input Tokens", x=times, y=tokens_in, marker_color="#4F46E5")
            )
            fig_tok.add_trace(
                go.Bar(name="Output Tokens", x=times, y=tokens_out, marker_color="#7C3AED")
            )
            fig_tok.update_layout(barmode="stack", xaxis_title="Time", yaxis_title="Tokens")
            st.plotly_chart(fig_tok, use_container_width=True)
        else:
            st.info("No token data.")

    # =========================================================================
    # Row 3 — Latency Distribution, Agent Breakdown, Cache Hit vs Miss
    # =========================================================================
    r3c1, r3c2, r3c3 = st.columns(3)

    with r3c1:
        st.subheader("Latency Distribution")
        latencies = metrics.get("latencies", [])
        if latencies:
            arr = np.array(latencies)
            p50 = float(np.percentile(arr, 50))
            p90 = float(np.percentile(arr, 90))
            p99 = float(np.percentile(arr, 99))

            fig_lat = px.histogram(x=latencies, nbins=30, color_discrete_sequence=["#4F46E5"])
            fig_lat.update_layout(xaxis_title="Latency (ms)", yaxis_title="Count", showlegend=False)
            for val, label, color in [(p50, "p50", "green"), (p90, "p90", "orange"), (p99, "p99", "red")]:
                fig_lat.add_vline(x=val, line_dash="dash", line_color=color,
                                  annotation_text=f"{label}: {val:.0f}ms")
            st.plotly_chart(fig_lat, use_container_width=True)
        else:
            st.info("No latency data.")

    with r3c2:
        st.subheader("Agent Breakdown")
        ab = metrics.get("agent_breakdown", {})
        if ab:
            fig_pie = px.pie(names=list(ab.keys()), values=list(ab.values()),
                             color_discrete_sequence=px.colors.qualitative.Set2)
            fig_pie.update_traces(textposition="inside", textinfo="label+percent")
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No agent data.")

    with r3c3:
        st.subheader("Cache Hit vs Miss")
        cs = metrics.get("cache_stats", {})
        if cs.get("hits", 0) + cs.get("misses", 0) > 0:
            fig_cache = go.Figure()
            fig_cache.add_trace(
                go.Bar(name="Hits", x=["Cache"], y=[cs["hits"]], marker_color="#10B981")
            )
            fig_cache.add_trace(
                go.Bar(name="Misses", x=["Cache"], y=[cs["misses"]], marker_color="#EF4444")
            )
            fig_cache.update_layout(barmode="group", yaxis_title="Count")
            st.plotly_chart(fig_cache, use_container_width=True)
        else:
            st.info("No cache data.")

    # =========================================================================
    # Row 4 — Blocked Requests & Unresolved
    # =========================================================================
    r4c1, r4c2 = st.columns(2)

    with r4c1:
        st.subheader("Blocked Requests by Reason")
        blocked = metrics.get("blocked", [])
        if blocked:
            reasons = {}
            for b in blocked:
                r = b.get("reason", "unknown")
                reasons[r] = reasons.get(r, 0) + 1
            fig_blocked = px.bar(
                x=list(reasons.keys()), y=list(reasons.values()),
                color_discrete_sequence=["#EF4444"],
            )
            fig_blocked.update_layout(xaxis_title="Reason", yaxis_title="Count", showlegend=False)
            st.plotly_chart(fig_blocked, use_container_width=True)
        else:
            st.info("No blocked requests.")

    with r4c2:
        st.subheader("Unresolved Requests")
        unresolved = metrics.get("unresolved", [])
        if unresolved:
            df_unresolved = pd.DataFrame(unresolved)
            st.dataframe(df_unresolved, use_container_width=True)
        else:
            st.info("No unresolved requests.")

    # =========================================================================
    # RAGAS Evaluation Section
    # =========================================================================
    st.divider()
    _render_ragas_section()


def _render_ragas_section():
    """Render the RAGAS evaluation panel."""
    st.subheader("RAGAS Evaluation")

    if st.button("Run Evaluation", type="primary"):
        with st.spinner("Running RAGAS evaluation (this may take a few minutes)..."):
            try:
                result = run_evaluation()
                scores = result.get("scores", {})
                st.success(f"Evaluation complete — {result.get('num_questions', 0)} questions evaluated.")

                sc1, sc2, sc3, sc4 = st.columns(4)
                sc1.metric("Faithfulness", f"{scores.get('faithfulness', 0):.4f}")
                sc2.metric("Answer Relevancy", f"{scores.get('answer_relevancy', 0):.4f}")
                sc3.metric("Context Precision", f"{scores.get('context_precision', 0):.4f}")
                sc4.metric("Context Recall", f"{scores.get('context_recall', 0):.4f}")
            except Exception as e:
                st.error(f"Evaluation failed: {e}")

    # Show latest scores from history
    history = get_evaluation_history()
    if history:
        latest = history[-1]
        scores = latest.get("scores", {})
        st.markdown("**Latest Evaluation Scores**")
        sc1, sc2, sc3, sc4 = st.columns(4)
        sc1.metric("Faithfulness", f"{scores.get('faithfulness', 0):.4f}")
        sc2.metric("Answer Relevancy", f"{scores.get('answer_relevancy', 0):.4f}")
        sc3.metric("Context Precision", f"{scores.get('context_precision', 0):.4f}")
        sc4.metric("Context Recall", f"{scores.get('context_recall', 0):.4f}")

        # Trend chart if multiple runs
        if len(history) > 1:
            st.markdown("**Score Trend Over Runs**")
            trend_data = []
            for i, run in enumerate(history):
                s = run.get("scores", {})
                ts = run.get("timestamp", f"Run {i + 1}")
                for metric_name in ["faithfulness", "answer_relevancy", "context_precision", "context_recall"]:
                    trend_data.append({
                        "run": ts,
                        "metric": metric_name,
                        "score": s.get(metric_name, 0),
                    })
            df_trend = pd.DataFrame(trend_data)
            fig_trend = px.line(df_trend, x="run", y="score", color="metric", markers=True)
            fig_trend.update_layout(xaxis_title="Evaluation Run", yaxis_title="Score")
            st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.info("No evaluation history. Click 'Run Evaluation' to start.")
