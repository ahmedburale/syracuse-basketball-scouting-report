# Syracuse Basketball Player Scouting Report

## Project Overview

This project builds a Python based basketball scouting report for Syracuse Men's Basketball using real NCAA box score data. The script pulls season box score data, cleans and aggregates player statistics, computes advanced basketball metrics, and generates a multi panel scouting report for coaching analysis.

## Dataset

The project uses CBBpy to pull NCAA men's basketball box score data from ESPN.

For this project, the report was built for Syracuse Orange for the 2023 to 2024 season.

## Tools and Libraries

Python  
PyCharm  
CBBpy  
pandas  
NumPy  
matplotlib  
matplotlib GridSpec  

## Project Workflow

1. Pull Syracuse season box score data using CBBpy
2. Clean scraped player box score data
3. Convert numeric columns from text to numeric format
4. Filter out players who did not play
5. Keep only Syracuse player rows
6. Aggregate game level box score rows into season level player totals
7. Calculate advanced metrics
8. Filter to rotation players
9. Build a four panel scouting report
10. Save the report as PNG and PDF

## Advanced Metrics

True Shooting Percentage  
Effective Field Goal Percentage  
Points Per Minute  
Rebounds Per Minute  
Assists Per Minute  
Assist to Turnover Ratio  
Offensive Rebounds Per Minute  
Defensive Rebounds Per Minute  

## Key Results

The final report identified:

Top Scorer: J. Mintz  
Most Efficient Player by TS%: M. Brown  
Best Playmaker by Assist to Turnover Ratio: J. Mintz  

## Output Files

syracuse_scouting_report.png  
syracuse_scouting_report.pdf  

## Business and Basketball Value

This report helps a coaching staff quickly compare player performance across shooting efficiency, scoring, playmaking, and rebounding. Instead of only looking at raw points, the report highlights which players are efficient, which players create offense, and which players contribute on the boards.

## How to Run

Install the required packages:

```bash
pip install -r requirements.txt