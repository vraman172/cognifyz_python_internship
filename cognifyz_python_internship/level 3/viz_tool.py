"""
viz_tool.py
Interactive data visualization helper.

Usage:
    python viz_tool.py
Then follow the on-screen menu:
 - Enter path to CSV, or type 'sample' to create and use a demo dataset.
 - Choose chart type and columns.
 - The script saves an interactive HTML file (Plotly) and opens it in your browser.
"""

import os
import webbrowser
import pandas as pd
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime
import tempfile

def load_dataset(path):
    if path.strip().lower() == "sample":
        # Small sample dataset
        df = pd.DataFrame({
            "date": pd.date_range("2024-01-01", periods=12, freq="M"),
            "sales": [120, 150, 130, 170, 180, 160, 190, 200, 210, 220, 230, 240],
            "profit": [20, 30, 25, 40, 45, 38, 50, 55, 60, 65, 70, 75],
            "region": ["North","South","East","West","North","South","East","West","North","South","East","West"],
            "category": ["A","A","B","B","A","B","A","B","A","A","B","B"]
        })
        return df
    else:
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")
        return pd.read_csv(path)

def list_columns(df):
    print("\nColumns found:")
    for i, c in enumerate(df.columns):
        print(f"  {i+1}. {c}  (dtype: {df[c].dtype})")
    print()

def save_and_open_fig(fig, prefix="viz"):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{prefix}_{timestamp}.html"
    fig.write_html(filename, include_plotlyjs="cdn")
    print(f"Saved interactive chart to: {os.path.abspath(filename)}")
    try:
        webbrowser.open("file://" + os.path.abspath(filename))
    except Exception:
        pass

def make_heatmap(df, prefix="heatmap"):
    # compute correlation for numeric columns
    numeric = df.select_dtypes(include="number")
    if numeric.shape[1] < 2:
        print("Not enough numeric columns to make a correlation heatmap.")
        return
    corr = numeric.corr()
    plt.figure(figsize=(8,6))
    sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"{prefix}_{timestamp}.png"
    plt.tight_layout()
    plt.savefig(fname, dpi=150)
    plt.close()
    print(f"Saved correlation heatmap to: {os.path.abspath(fname)}")
    # Try to open automatically (works on most systems)
    try:
        webbrowser.open("file://" + os.path.abspath(fname))
    except Exception:
        pass

def interactive_menu(df):
    while True:
        print("\nChoose a chart type:")
        print("  1) Scatter plot")
        print("  2) Line chart")
        print("  3) Bar chart")
        print("  4) Histogram")
        print("  5) Box plot")
        print("  6) Pie chart")
        print("  7) Correlation heatmap (static PNG)")
        print("  8) Show DataFrame head")
        print("  9) List columns")
        print("  0) Exit")
        choice = input("Enter choice (0-9): ").strip()
        if choice == "0":
            print("Bye!")
            break
        if choice == "8":
            print("\nDataFrame head:\n")
            print(df.head().to_string(index=False))
            continue
        if choice == "9":
            list_columns(df)
            continue
        # Map choice to required columns
        try:
            if choice in {"1","2","3"}:
                x = input("Choose X column (for categories you can use strings): ").strip()
                y = input("Choose Y column (numeric): ").strip()
                color = input("Optional: color column (leave blank for none): ").strip() or None
                if choice == "1":
                    fig = px.scatter(df, x=x, y=y, color=color, title=f"Scatter: {y} vs {x}")
                elif choice == "2":
                    fig = px.line(df, x=x, y=y, color=color, title=f"Line: {y} vs {x}")
                else:
                    fig = px.bar(df, x=x, y=y, color=color, title=f"Bar: {y} vs {x}")
                save_and_open_fig(fig, prefix=["scatter","line","bar"][int(choice)-1])

            elif choice == "4":
                col = input("Choose column for histogram (numeric): ").strip()
                nbins = input("Optional: number of bins (enter to skip): ").strip()
                kwargs = {}
                if nbins.isdigit():
                    kwargs["nbins"] = int(nbins)
                fig = px.histogram(df, x=col, title=f"Histogram: {col}", **kwargs)
                save_and_open_fig(fig, prefix="hist")

            elif choice == "5":
                y = input("Choose column for box plot (numeric): ").strip()
                group = input("Optional: group by column (leave blank for none): ").strip() or None
                if group:
                    fig = px.box(df, x=group, y=y, title=f"Box plot of {y} grouped by {group}")
                else:
                    fig = px.box(df, y=y, title=f"Box plot of {y}")
                save_and_open_fig(fig, prefix="box")

            elif choice == "6":
                names = input("Choose label column (categorical): ").strip()
                values = input("Choose value column (numeric) or leave blank to count labels: ").strip() or None
                if values:
                    fig = px.pie(df, names=names, values=values, title=f"Pie: {names} by {values}")
                else:
                    counts = df[names].value_counts().reset_index()
                    counts.columns = [names, "count"]
                    fig = px.pie(counts, names=names, values="count", title=f"Pie: counts of {names}")
                save_and_open_fig(fig, prefix="pie")

            elif choice == "7":
                make_heatmap(df)
            else:
                print("Invalid choice — try again.")
        except Exception as e:
            print("Error creating chart:", e)

def main():
    print("=== Data Visualization Tool ===")
    path = input("Enter CSV path, or type 'sample' to use a demo dataset: ").strip()
    try:
        df = load_dataset(path)
    except Exception as e:
        print("Failed to load dataset:", e)
        return

    print(f"Loaded dataset with {df.shape[0]} rows and {df.shape[1]} columns.")
    list_columns(df)
    interactive_menu(df)

if __name__ == "__main__":
    main()
