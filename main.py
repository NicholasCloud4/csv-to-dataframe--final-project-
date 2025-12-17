# Nicholas Dhannie
# 2025-10-22

# Load plane (JAERO-format) CSV into a Pandas dataframe for analysis
#
# Usage:python3 main.py input_csv_file
#
# example: python main.py output.csv
# NOTE: TO SELF USE THE "RUN PYTHON FILE" IN VSCODES
#

import sys

import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import os
import re


def main():
    # Column names are my best guess.  Feel free to correct if wanted.
    df = pd.read_csv("output.csv",
                     on_bad_lines="warn",
                     names=[
                         "time_stamp", "date_stamp", "utc", "hex_code",
                         "ground_air", "station", "unkn1", "registration",
                         "unkn2", "unkn3", "manf", "model", "unkn4",
                         "carrier1", "carrier2", "carrier3", "msg_text",
                         "extra1", "extra2", "extra3"
                     ])

    # Add functions to do the tasks in the assignment.

    # a. convert date & time to epoch
    df["datetime"] = pd.to_datetime(
    df["date_stamp"].astype(str) + " " + df["time_stamp"].astype(str),
    format="%d-%m-%y %H:%M:%S",  # day-month-year
    errors="coerce"
    )
    df["epoch_time"] = df["datetime"].astype("int64") // 10**9

    #b. number of records
    print(f"Number of records: {len(df)}")
    #c. Number of columns.
    print(f"Number of columns: {len(df.columns)}")
    #d. First N lines (.head)
    print("HEAD:")
    print(df.head(20))
    #e. Last N lines (.tail)
    print("TAIL:")
    print(df.tail(20))
    # f. HTML output
    df.head(100).to_html("output_snippet.html")


    
    #g. Most and least popular carrier. Likely a histogram totaling up the occurrences of “Qatar”, “Delta” and so on. 
    # (50 points total) Post.

    print("\n(g) Carrier frequency analysis:")


    # carrier names 
    def clean_carrier(name):
        if pd.isna(name):
            return None
        name = str(name).strip()

        # Remove technical strings or separators cush as ";;", "/PHSHSE...", "#", and similar
        name = re.split(r"[;/#]", name)[0]

        # Remove common garbage words/numbers and trailing punctuation
        name = re.sub(r"[^A-Za-z\s&\-]", "", name)
        name = name.strip()

        # Keep only airline-like names
        if len(name) < 2 or name.lower() in ["na", "unknown", "none"]:
            return None
        return name

    df["carrier1_clean"] = df["carrier1"].apply(clean_carrier)

    # Count frequencies
    carrier_counts = df["carrier1_clean"].dropna().value_counts()

    # Saving counts to CSV
    carrier_counts.to_csv("carrierPopularity.csv", header=["count"])
    print("Cleaned carrier frequency saved to carrierPopularity.csv")

    # Most/least popular 
    most_popular = carrier_counts.idxmax()
    least_popular = carrier_counts.idxmin()
    print(f"Most popular carrier: {most_popular} ({carrier_counts.max()} records)")
    print(f"Least popular carrier: {least_popular} ({carrier_counts.min()} records)")

    # Matplotlib settings 
    matplotlib.rcParams["axes.unicode_minus"] = False
    matplotlib.rcParams["text.usetex"] = False
    matplotlib.rcParams["mathtext.default"] = "regular"

    # Escae special chars 
    carrier_counts.index = carrier_counts.index.map(lambda x: str(x).replace("$", r"\$"))

    # Plot Carriers
    top_n = carrier_counts.head(30)

    plt.figure(figsize=(14, 7))
    top_n.plot(kind="bar", color="skyblue")
    plt.title("Top 30 Carriers", fontsize=14)
    plt.xlabel("Carrier Name", fontsize=12)
    plt.ylabel("Number of Records", fontsize=12)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    # Save PNG 
    output_path = os.path.join(os.getcwd(), "carrierHistogram.png")
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"Cleaned histogram saved to: {output_path}")



    # I. Distribution of aircraft types
    print("\n(I) Distribution of aircraft types:")

    #Filter and clean manufacturer/model data
    df_aircraft = df.dropna(subset=["manf", "model"]).copy()

    # Cleaning up the whitespace
    df_aircraft["manf"] = df_aircraft["manf"].str.strip()
    df_aircraft["model"] = df_aircraft["model"].str.strip()

    # Removing junk entries 
    # Keeping rows that look like real manufacturer/model names (letters, digits, spaces)
    valid_pattern = re.compile(r"^[A-Za-z0-9\s\-]+$")
    df_aircraft = df_aircraft[
        df_aircraft["manf"].str.match(valid_pattern, na=False) &
        df_aircraft["model"].str.match(valid_pattern, na=False)
    ]

    # Combine manufacturer + model into one string
    df_aircraft["aircraft_type"] = df_aircraft["manf"] + " " + df_aircraft["model"]

    # Count occurrences
    aircraft_counts = df_aircraft["aircraft_type"].value_counts()

    # Save results to CSV
    aircraft_counts.to_csv("distributionAircraftType.csv", header=["count"])
    print("Aircraft type counts saved to distributionAircraftType.csv")

    # Plot top 20 aircraft types
    plt.figure(figsize=(12, 6))
    aircraft_counts.head(20).plot(kind="bar", color="lightgreen")
    plt.title("Top 20 Aircraft Types by Frequency", fontsize=14)
    plt.xlabel("Aircraft Type", fontsize=12)
    plt.ylabel("Number of Records", fontsize=12)
    plt.xticks(rotation=45, ha="right")

    plt.tight_layout()
    out_path = os.path.join(os.getcwd(), "distributionAircraftType.png")
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Distribution plot saved to: {out_path}")
    

    
    # j. Most common 3 hexids and type of aircraft for them.

    # Make a copy so it does not touch the original df
    df_temp = df.copy()

    # Count the top 3 hex codes
    hex_counts = df_temp['hex_code'].value_counts().head(3)

    print("\n(j) Most common 3 hex codes:")

    # Show aircraft types for each top hex code
    for hex_code in hex_counts.index:
        types = df_temp.loc[df_temp['hex_code'] == hex_code, 'manf'].dropna().unique()
        print(f"\nHex Code: {hex_code}")
        if len(types) == 0:
            print("Aircraft type(s): Unknown / not available")
        else:
            print(f"Aircraft type(s): {', '.join(types)}")


    
    # n. Find a picture of three aircraft (can be manual). 
    # Query the data-frame for the ones you want, and then look their hexid on-line.
    # (I did this manually.)
    hex_counts.head(3).to_csv("top3Hexcodes.txt", header=["count"])
    print("\n(n) Top 3 hex codes saved to top_3_hex_codes.txt")
    print("Saved top 3 hex codes to top3Hexcodes.txt")



    # O. Number of messages by 5-minute interval
    print("\n(O) Number of messages by 5-minute interval:")

    # Prepare data
    df_time = df.dropna(subset=["datetime"]).copy()
    df_time["time_5min"] = df_time["datetime"].dt.floor("5min")
    msg_counts = df_time["time_5min"].value_counts().sort_index()

    # Save CSV 
    msg_counts.to_csv("messages5min.csv", header=["count"])
    print("Message counts per 5-minute interval saved to messages5min.csv")

    # Ploting
    plt.figure(figsize=(14, 6))
    ax = plt.gca()

    ax.plot(msg_counts.index, msg_counts.values, marker="", linewidth=1.2, color="tab:blue")

    plt.title("Number of Messages per 5-Minute Interval", fontsize=14)
    plt.xlabel("Time (Every hour)", fontsize=12)
    plt.ylabel("Message Count", fontsize=12)
    plt.grid(True, linestyle="--", alpha=0.5)

    # Formating x-axi
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.xaxis.set_major_locator(mdates.MinuteLocator(interval=60))  # Show label every 60 min
    ax.xaxis.set_minor_locator(mdates.MinuteLocator(interval=5))   # Keep grid every 5 min

    plt.xticks(rotation=45, ha="right", fontsize=8)
    plt.tight_layout()
    plt.subplots_adjust(bottom=0.25)

    # Save
    out_path = os.path.join(os.getcwd(), "messages5min.png")
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Chart saved to: {out_path}")



if __name__ == "__main__":
    main()
