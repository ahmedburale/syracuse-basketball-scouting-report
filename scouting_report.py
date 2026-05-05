import cbbpy.mens_scraper as cbb
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec


# ── Configuration ──────────────────────────────────────────────
TEAM = "syracuse"
SEASON = 2024  # CBBpy uses the ending year (2025-26 season = 2026)
MIN_GAMES = 10
MIN_MPG = 10.0
NCAA_AVG_TS = 0.540  # Approximate D1 average TS% for reference line

# ── Step 2: Pull and prepare box score data ────────────────────
print(f"Pulling {TEAM.title()} box scores for {SEASON - 1}-{str(SEASON)[2:]} season...")
#game_info, box_scores, pbp = cbb.get_games_team(TEAM, SEASON, info=True, box=True, pbp=False)
game_info, box_scores, pbp = cbb.get_games_team(TEAM, SEASON, info=False, box=True, pbp=False)

print(f"Retrieved {len(game_info)} games and {len(box_scores)} player box score rows.")

# Clean box score data
box_scores = box_scores.copy()
box_scores["min"] = pd.to_numeric(box_scores["min"], errors="coerce")
numeric_cols = ["fgm", "fga", "2pm", "2pa", "3pm", "3pa", "ftm", "fta",
                "oreb", "dreb", "reb", "ast", "stl", "blk", "to", "pf", "pts"]
for col in numeric_cols:
    box_scores[col] = pd.to_numeric(box_scores[col], errors="coerce")

# Filter out rows where the player did not play
box_scores = box_scores[box_scores["min"] > 0].copy()

# Filter to only Syracuse players (exclude opponent rows)
team_name = box_scores["team"].mode()[0]
box_scores = box_scores[box_scores["team"] == team_name].copy()

# Count games per player
games_played = box_scores.groupby("player").size().reset_index(name="games")

# Aggregate season totals per player
season_totals = box_scores.groupby("player")[["min", "fgm", "fga", "3pm", "3pa",
                                               "ftm", "fta", "oreb", "dreb", "reb",
                                               "ast", "stl", "blk", "to", "pf",
                                               "pts"]].sum().reset_index()
season_totals = season_totals.merge(games_played, on="player")

# ── Step 3: Compute advanced metrics ──────────────────────────
# Shooting efficiency
season_totals["ts_pct"] = season_totals["pts"] / (
    2 * (season_totals["fga"] + 0.44 * season_totals["fta"])
)
season_totals["efg_pct"] = (
    (season_totals["fgm"] + 0.5 * season_totals["3pm"]) / season_totals["fga"]
)

# Per-minute production
season_totals["ppm"] = season_totals["pts"] / season_totals["min"]
season_totals["rpm"] = season_totals["reb"] / season_totals["min"]
season_totals["apm"] = season_totals["ast"] / season_totals["min"]
season_totals["oreb_pm"] = season_totals["oreb"] / season_totals["min"]
season_totals["dreb_pm"] = season_totals["dreb"] / season_totals["min"]

# Assist-to-turnover ratio (handle zero turnovers)
season_totals["ast_to"] = np.where(
    season_totals["to"] == 0,
    season_totals["ast"],  # If 0 turnovers, use raw assists as ratio
    season_totals["ast"] / season_totals["to"]
)

# Minutes per game
season_totals["mpg"] = season_totals["min"] / season_totals["games"]

# Filter to rotation players
rotation = season_totals[
    (season_totals["games"] >= MIN_GAMES) & (season_totals["mpg"] >= MIN_MPG)
].copy()
rotation = rotation.sort_values("pts", ascending=False).reset_index(drop=True)

print(f"\nRotation players ({len(rotation)}):")
print(rotation[["player", "games", "mpg", "pts", "ts_pct", "efg_pct", "ast_to"]].to_string(index=False))

# ── Step 4: Build the scouting report ─────────────────────────
fig = plt.figure(figsize=(16, 12))
fig.suptitle(
    f"{team_name} - Player Performance Scouting Report {SEASON - 1}-{str(SEASON)[2:]}",
    fontsize=16, fontweight="bold", y=0.98
)
gs = gridspec.GridSpec(2, 2, hspace=0.35, wspace=0.3)

# Shorten player names for display (first initial + last name)
def shorten_name(full_name):
    parts = full_name.strip().split()
    if len(parts) >= 2:
        return f"{parts[0][0]}. {parts[-1]}"
    return full_name

rotation["short_name"] = rotation["player"].apply(shorten_name)

# Panel 1: True Shooting % horizontal bar chart
ax1 = fig.add_subplot(gs[0, 0])
colors1 = ["#2E86AB" if ts >= NCAA_AVG_TS else "#A23B72" for ts in rotation["ts_pct"]]
bars1 = ax1.barh(rotation["short_name"], rotation["ts_pct"], color=colors1, edgecolor="white")
ax1.axvline(x=NCAA_AVG_TS, color="#E8702A", linestyle="--", linewidth=1.5, label=f"D1 Avg ({NCAA_AVG_TS:.1%})")
ax1.set_xlabel("True Shooting %")
ax1.set_title("Shooting Efficiency (TS%)", fontweight="bold")
ax1.legend(fontsize=8)
ax1.invert_yaxis()
ax1.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.0%}"))

# Panel 2: Points Per Minute vs Assists Per Minute scatter
ax2 = fig.add_subplot(gs[0, 1])
ax2.scatter(rotation["apm"], rotation["ppm"], s=100, c="#2E86AB", edgecolors="white", zorder=3)
for _, row in rotation.iterrows():
    ax2.annotate(row["short_name"], (row["apm"], row["ppm"]),
                 textcoords="offset points", xytext=(5, 5), fontsize=8)
ax2.set_xlabel("Assists Per Minute")
ax2.set_ylabel("Points Per Minute")
ax2.set_title("Scoring vs. Playmaking", fontweight="bold")
ax2.grid(True, alpha=0.3)

# Panel 3: eFG% vs TS% grouped bar chart
ax3 = fig.add_subplot(gs[1, 0])
x_pos = np.arange(len(rotation))
bar_width = 0.35
bars_efg = ax3.bar(x_pos - bar_width / 2, rotation["efg_pct"], bar_width, label="eFG%", color="#2E86AB")
bars_ts = ax3.bar(x_pos + bar_width / 2, rotation["ts_pct"], bar_width, label="TS%", color="#E8702A")
ax3.set_xticks(x_pos)
ax3.set_xticklabels(rotation["short_name"], rotation=45, ha="right", fontsize=8)
ax3.set_ylabel("Percentage")
ax3.set_title("eFG% vs TS% (Free Throw Impact)", fontweight="bold")
ax3.legend(fontsize=8)
ax3.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.0%}"))

# Panel 4: Rebounding profile stacked bar chart
ax4 = fig.add_subplot(gs[1, 1])
ax4.bar(rotation["short_name"], rotation["oreb_pm"], label="Off Reb/Min", color="#2E86AB")
ax4.bar(rotation["short_name"], rotation["dreb_pm"], bottom=rotation["oreb_pm"],
        label="Def Reb/Min", color="#E8702A")
ax4.set_ylabel("Rebounds Per Minute")
ax4.set_title("Rebounding Profile", fontweight="bold")
ax4.legend(fontsize=8)
ax4.set_xticklabels(rotation["short_name"], rotation=45, ha="right", fontsize=8)

# Key insights text box
top_scorer = rotation.loc[rotation["pts"].idxmax(), "short_name"]
most_efficient = rotation.loc[rotation["ts_pct"].idxmax(), "short_name"]
best_playmaker = rotation.loc[rotation["ast_to"].idxmax(), "short_name"]
insights = (
    f"Key Insights:\n"
    f"  Top Scorer: {top_scorer}\n"
    f"  Most Efficient (TS%): {most_efficient}\n"
    f"  Best Playmaker (A/TO): {best_playmaker}"
)
fig.text(0.5, 0.01, insights, ha="center", fontsize=10,
         bbox=dict(boxstyle="round,pad=0.5", facecolor="#F0F0F0", edgecolor="#CCCCCC"))

plt.savefig("syracuse_scouting_report.png", dpi=150, bbox_inches="tight")
plt.savefig("syracuse_scouting_report.pdf", bbox_inches="tight")
print("\nScouting report saved as syracuse_scouting_report.png and .pdf")
plt.show()

# ── Secret Mission: Opponent Scouting Comparison ──────────────
def get_team_metrics(team_input, season, min_games=10, min_mpg=10.0):
    """Pull box scores for any team and compute advanced metrics."""
    print(f"Pulling {team_input.title()} box scores...")
    info_opp, box_opp, _ = cbb.get_games_team(
        team_input, season, info=True, box=True, pbp=False
    )

    # Clean the box score data (same pipeline as the main report)
    box_opp = box_opp.copy()
    box_opp["min"] = pd.to_numeric(box_opp["min"], errors="coerce")
    num_cols = ["fgm", "fga", "2pm", "2pa", "3pm", "3pa", "ftm", "fta",
                "oreb", "dreb", "reb", "ast", "stl", "blk", "to", "pf", "pts"]
    for col in num_cols:
        box_opp[col] = pd.to_numeric(box_opp[col], errors="coerce")

    # Filter out rows where the player did not play
    box_opp = box_opp[box_opp["min"] > 0].copy()

    # Keep only the team's own players
    display_name = box_opp["team"].mode()[0]
    box_opp = box_opp[box_opp["team"] == display_name].copy()

    # Aggregate season totals per player
    gp = box_opp.groupby("player").size().reset_index(name="games")
    totals = box_opp.groupby("player")[["min", "fgm", "fga", "3pm", "3pa",
                                         "ftm", "fta", "oreb", "dreb", "reb",
                                         "ast", "stl", "blk", "to", "pf",
                                         "pts"]].sum().reset_index()
    totals = totals.merge(gp, on="player")

    # Compute advanced metrics
    totals["ts_pct"] = totals["pts"] / (2 * (totals["fga"] + 0.44 * totals["fta"]))
    totals["efg_pct"] = (totals["fgm"] + 0.5 * totals["3pm"]) / totals["fga"]
    totals["ppm"] = totals["pts"] / totals["min"]
    totals["rpm"] = totals["reb"] / totals["min"]
    totals["apm"] = totals["ast"] / totals["min"]
    totals["ast_to"] = np.where(
        totals["to"] == 0, totals["ast"], totals["ast"] / totals["to"]
    )
    totals["mpg"] = totals["min"] / totals["games"]

    # Filter to rotation players
    rot = totals[(totals["games"] >= min_games) & (totals["mpg"] >= min_mpg)].copy()
    rot = rot.sort_values("pts", ascending=False).reset_index(drop=True)

    return rot, display_name

def compute_team_averages(rot):
    """Compute minutes-weighted team averages across the 6 key metrics."""
    metrics = ["ts_pct", "efg_pct", "ppm", "rpm", "apm", "ast_to"]
    total_min = rot["min"].sum()
    averages = {}
    # Weight each player's metric by their share of total minutes
    for m in metrics:
        averages[m] = (rot[m] * rot["min"]).sum() / total_min
    return averages

def plot_opponent_comparison(syr_avgs, opp_avgs, syr_name, opp_name, season):
    """Create a radar chart comparing two teams across 6 metrics."""
    metrics = ["ts_pct", "efg_pct", "ppm", "rpm", "apm", "ast_to"]
    labels = ["TS%", "eFG%", "Pts/Min", "Reb/Min", "Ast/Min", "AST/TO"]

    # Pull raw values for each team
    syr_vals = [syr_avgs[m] for m in metrics]
    opp_vals = [opp_avgs[m] for m in metrics]

    # Normalize to 0-1 scale so all metrics fit on the same radar
    max_vals = [max(s, o) * 1.2 for s, o in zip(syr_vals, opp_vals)]
    syr_norm = [s / mx if mx > 0 else 0 for s, mx in zip(syr_vals, max_vals)]
    opp_norm = [o / mx if mx > 0 else 0 for o, mx in zip(opp_vals, max_vals)]

    # Close the radar polygon by repeating the first value
    angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
    syr_norm += syr_norm[:1]
    opp_norm += opp_norm[:1]
    angles += angles[:1]

    # Draw the radar chart
    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    ax.plot(angles, syr_norm, "o-", linewidth=2, label=syr_name, color="#2E86AB")
    ax.fill(angles, syr_norm, alpha=0.25, color="#2E86AB")
    ax.plot(angles, opp_norm, "o-", linewidth=2, label=opp_name, color="#A23B72")
    ax.fill(angles, opp_norm, alpha=0.25, color="#A23B72")

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_title(
        f"Scouting Comparison: {syr_name} vs {opp_name}\n{season - 1}-{str(season)[2:]}",
        fontsize=14, fontweight="bold", pad=20
    )
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))

    # Build a text summary of each team's advantages
    advantages_syr = [labels[i] for i in range(len(metrics)) if syr_vals[i] > opp_vals[i]]
    advantages_opp = [labels[i] for i in range(len(metrics)) if opp_vals[i] > syr_vals[i]]
    summary = f"{syr_name} advantages: {', '.join(advantages_syr) if advantages_syr else 'None'}\n"
    summary += f"{opp_name} strengths: {', '.join(advantages_opp) if advantages_opp else 'None'}"
    fig.text(0.5, 0.02, summary, ha="center", fontsize=10,
             bbox=dict(boxstyle="round,pad=0.5", facecolor="#F0F0F0", edgecolor="#CCCCCC"))

    # Save the comparison chart
    filename = f"scouting_comparison_{opp_name.lower().replace(' ', '_')}"
    plt.savefig(f"{filename}.png", dpi=150, bbox_inches="tight")
    print(f"\nComparison saved as {filename}.png")
    plt.show()

    # Choose any upcoming opponent (CBBpy resolves shorthand names)
    OPPONENT = "duke"

    # Pull opponent data using the same pipeline
    opp_rotation, opp_display = get_team_metrics(OPPONENT, SEASON)
    print(f"\n{opp_display} rotation players ({len(opp_rotation)}):")
    print(opp_rotation[["player", "games", "mpg", "pts", "ts_pct",
                        "efg_pct", "ast_to"]].to_string(index=False))

    # Compute team averages for both sides
    syr_avgs = compute_team_averages(rotation)
    opp_avgs = compute_team_averages(opp_rotation)

    # Generate the radar chart comparison
    plot_opponent_comparison(syr_avgs, opp_avgs, team_name, opp_display, SEASON)