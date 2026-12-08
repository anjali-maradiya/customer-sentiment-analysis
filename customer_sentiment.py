# ==========================================
# CUSTOMER SENTIMENT ANALYSIS SYSTEM
# Technologies: Python, Tkinter, Pandas,
#               SQLite3, Matplotlib
# ==========================================

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------------
# DATABASE CONNECTION
# -------------------------------
conn = sqlite3.connect("sentiment.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS reviews (
    username TEXT,
    rating INTEGER,
    review TEXT,
    sentiment TEXT
)
""")
conn.commit()

# -------------------------------
# GLOBAL DATA
# -------------------------------
data = None

# -------------------------------
# SENTIMENT CLASSIFICATION
# -------------------------------
def get_sentiment(rating):
    if rating >= 4:
        return "Positive"
    elif rating == 3:
        return "Neutral"
    else:
        return "Negative"


# -------------------------------
# LOAD CSV DATASET
# -------------------------------
def load_data():
    global data

    file_path = filedialog.askopenfilename(
        title="Select customer review CSV",
        filetypes=[("CSV files", "*.csv")]
    )

    if not file_path:
        return

    try:
        loaded_data = pd.read_csv(file_path)

        required_columns = [
            "reviews.username",
            "reviews.rating",
            "reviews.text",
            "name"
        ]

        missing = [column for column in required_columns
                   if column not in loaded_data.columns]

        if missing:
            messagebox.showerror(
                "Invalid Dataset",
                "Missing required columns:\n" + "\n".join(missing)
            )
            return

        loaded_data["reviews.rating"] = pd.to_numeric(
            loaded_data["reviews.rating"], errors="coerce"
        )
        loaded_data = loaded_data.dropna(
            subset=["reviews.rating", "reviews.username",
                    "reviews.text", "name"]
        )

        loaded_data["Sentiment"] = loaded_data["reviews.rating"].apply(
            get_sentiment
        )

        data = loaded_data

        products = sorted(data["name"].dropna().astype(str).unique())
        product_box["values"] = products

        status_label.config(
            text=f"Dataset loaded successfully | {len(data)} reviews"
        )
        messagebox.showinfo("Success", "Dataset loaded successfully!")

    except Exception as error:
        messagebox.showerror("Load Error", str(error))


# -------------------------------
# SAVE DATA INTO SQLITE DATABASE
# -------------------------------
def save_to_db():
    if data is None:
        messagebox.showwarning("No Dataset", "Please load a CSV dataset first.")
        return

    try:
        cursor.execute("DELETE FROM reviews")

        records = []
        for _, row in data.iterrows():
            records.append((
                str(row["reviews.username"]),
                int(row["reviews.rating"]),
                str(row["reviews.text"]),
                str(row["Sentiment"])
            ))

        cursor.executemany(
            "INSERT INTO reviews (username, rating, review, sentiment) "
            "VALUES (?, ?, ?, ?)",
            records
        )
        conn.commit()

        messagebox.showinfo(
            "Database Saved",
            f"{len(records)} reviews stored in sentiment.db"
        )
        status_label.config(text=f"Saved {len(records)} reviews to SQLite")

    except Exception as error:
        conn.rollback()
        messagebox.showerror("Database Error", str(error))


# -------------------------------
# DISPLAY DATA FROM SQLITE
# -------------------------------
def show_data():
    table.delete(*table.get_children())

    try:
        cursor.execute(
            "SELECT username, rating, review, sentiment "
            "FROM reviews LIMIT 100"
        )
        rows = cursor.fetchall()

        for username, rating, review, sentiment in rows:
            table.insert(
                "", "end",
                values=(username, rating, str(review)[:80], sentiment)
            )

        status_label.config(text=f"Showing {len(rows)} records from SQLite")

    except Exception as error:
        messagebox.showerror("Database Error", str(error))


# -------------------------------
# OVERALL SENTIMENT ANALYSIS
# -------------------------------
def overall():
    if data is None:
        messagebox.showwarning("No Dataset", "Please load a dataset first.")
        return

    counts = data["Sentiment"].value_counts()
    positive = counts.get("Positive", 0)
    neutral = counts.get("Neutral", 0)
    negative = counts.get("Negative", 0)

    result_label.config(
        text=f"Total: {len(data)}   |   Positive: {positive}   "
             f"|   Neutral: {neutral}   |   Negative: {negative}"
    )

    labels = ["Positive", "Neutral", "Negative"]
    values = [positive, neutral, negative]

    plt.figure("Overall Sentiment")
    plt.bar(labels, values)
    plt.title("Overall Customer Sentiment")
    plt.xlabel("Sentiment")
    plt.ylabel("Number of Reviews")
    plt.tight_layout()
    plt.show()


# -------------------------------
# SENTIMENT PIE CHART
# -------------------------------
def pie():
    if data is None:
        messagebox.showwarning("No Dataset", "Please load a dataset first.")
        return

    counts = data["Sentiment"].value_counts()
    labels = ["Positive", "Neutral", "Negative"]
    values = [counts.get(label, 0) for label in labels]

    if sum(values) == 0:
        messagebox.showinfo("No Data", "There are no reviews to display.")
        return

    plt.figure("Sentiment Distribution")
    plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
    plt.title("Customer Sentiment Distribution")
    plt.tight_layout()
    plt.show()


# -------------------------------
# PRODUCT-WISE ANALYSIS
# -------------------------------
def product_analysis():
    if data is None:
        messagebox.showwarning("No Dataset", "Please load a dataset first.")
        return

    product = product_box.get()

    if not product:
        messagebox.showwarning("Select Product", "Please select a product.")
        return

    product_data = data[data["name"].astype(str) == product]
    counts = product_data["Sentiment"].value_counts()

    result_label.config(
        text=f"{product}   |   Positive: {counts.get('Positive', 0)}   "
             f"|   Neutral: {counts.get('Neutral', 0)}   "
             f"|   Negative: {counts.get('Negative', 0)}"
    )

    labels = ["Positive", "Neutral", "Negative"]
    values = [counts.get(label, 0) for label in labels]

    plt.figure("Product Sentiment")
    plt.bar(labels, values)
    plt.title(f"Sentiment Analysis - {product}")
    plt.xlabel("Sentiment")
    plt.ylabel("Number of Reviews")
    plt.tight_layout()
    plt.show()


# -------------------------------
# SEARCH CUSTOMER IN SQLITE
# -------------------------------
def search():
    keyword = search_box.get().strip()

    if not keyword:
        messagebox.showwarning("Search", "Enter a username to search.")
        return

    table.delete(*table.get_children())

    try:
        cursor.execute(
            "SELECT username, rating, review, sentiment "
            "FROM reviews WHERE username LIKE ?",
            ("%" + keyword + "%",)
        )
        rows = cursor.fetchall()

        for username, rating, review, sentiment in rows:
            table.insert(
                "", "end",
                values=(username, rating, str(review)[:80], sentiment)
            )

        status_label.config(text=f"Search results: {len(rows)} record(s)")

    except Exception as error:
        messagebox.showerror("Search Error", str(error))


# -------------------------------
# EXPORT DATA USING PANDAS
# -------------------------------
def export():
    if data is None:
        messagebox.showwarning("No Dataset", "Please load a dataset first.")
        return

    file_path = filedialog.asksaveasfilename(
        title="Export processed data",
        defaultextension=".csv",
        initialfile="customer_sentiment_output.csv",
        filetypes=[("CSV files", "*.csv")]
    )

    if not file_path:
        return

    try:
        data.to_csv(file_path, index=False)
        messagebox.showinfo("Export Complete", "Processed data exported.")
        status_label.config(text="CSV export completed")

    except Exception as error:
        messagebox.showerror("Export Error", str(error))


# -------------------------------
# CLOSE DATABASE CLEANLY
# -------------------------------
def close_app():
    conn.close()
    root.destroy()


# ==========================================
# TKINTER USER INTERFACE
# ==========================================
root = tk.Tk()
root.title("Customer Sentiment Analysis System")
root.geometry("1050x720")
root.minsize(900, 620)
root.configure(bg="#f3f5f8")

# Heading
heading = tk.Label(
    root,
    text="Customer Sentiment Analysis System",
    font=("Arial", 20, "bold"),
    bg="#f3f5f8",
    fg="#203047"
)
heading.pack(pady=(14, 4))

subtitle = tk.Label(
    root,
    text="Load reviews, analyse sentiment and explore product feedback",
    font=("Arial", 10),
    bg="#f3f5f8",
    fg="#5b6573"
)
subtitle.pack(pady=(0, 10))

# Dataset controls
data_frame = tk.LabelFrame(
    root, text="1. Dataset and Database",
    font=("Arial", 10, "bold"),
    padx=10, pady=8, bg="#ffffff"
)
data_frame.pack(fill="x", padx=14, pady=6)

tk.Button(data_frame, text="Load CSV Dataset", width=18,
          command=load_data).grid(row=0, column=0, padx=5, pady=4)
tk.Button(data_frame, text="Save to Database", width=18,
          command=save_to_db).grid(row=0, column=1, padx=5, pady=4)
tk.Button(data_frame, text="Show Database Records", width=20,
          command=show_data).grid(row=0, column=2, padx=5, pady=4)
tk.Button(data_frame, text="Export Processed CSV", width=20,
          command=export).grid(row=0, column=3, padx=5, pady=4)

# Analysis controls
analysis_frame = tk.LabelFrame(
    root, text="2. Sentiment Analysis",
    font=("Arial", 10, "bold"),
    padx=10, pady=8, bg="#ffffff"
)
analysis_frame.pack(fill="x", padx=14, pady=6)

tk.Button(analysis_frame, text="Overall Analysis", width=18,
          command=overall).grid(row=0, column=0, padx=5, pady=4)
tk.Button(analysis_frame, text="Sentiment Pie Chart", width=18,
          command=pie).grid(row=0, column=1, padx=5, pady=4)

tk.Label(analysis_frame, text="Select Product:",
         bg="#ffffff").grid(row=0, column=2, padx=(18, 5))
product_box = ttk.Combobox(analysis_frame, width=32, state="readonly")
product_box.grid(row=0, column=3, padx=5, pady=4)

tk.Button(analysis_frame, text="Analyse Product", width=18,
          command=product_analysis).grid(row=0, column=4, padx=5, pady=4)

# Search controls
search_frame = tk.LabelFrame(
    root, text="3. Search Customer",
    font=("Arial", 10, "bold"),
    padx=10, pady=8, bg="#ffffff"
)
search_frame.pack(fill="x", padx=14, pady=6)

tk.Label(search_frame, text="Username:", bg="#ffffff").grid(
    row=0, column=0, padx=5
)
search_box = tk.Entry(search_frame, width=35)
search_box.grid(row=0, column=1, padx=5, pady=4)
tk.Button(search_frame, text="Search", width=14,
          command=search).grid(row=0, column=2, padx=5)
tk.Button(search_frame, text="Clear Search / Show Records", width=25,
          command=show_data).grid(row=0, column=3, padx=5)

# Results
result_label = tk.Label(
    root,
    text="Load a CSV dataset to begin.",
    font=("Arial", 11, "bold"),
    bg="#f3f5f8",
    fg="#203047",
    wraplength=1000
)
result_label.pack(pady=8)

# Review table
table_frame = tk.LabelFrame(
    root, text="Customer Reviews",
    font=("Arial", 10, "bold"),
    padx=8, pady=8, bg="#ffffff"
)
table_frame.pack(fill="both", expand=True, padx=14, pady=6)

columns = ("Username", "Rating", "Review", "Sentiment")
table = ttk.Treeview(
    table_frame, columns=columns, show="headings", height=12
)

table.heading("Username", text="Username")
table.heading("Rating", text="Rating")
table.heading("Review", text="Review")
table.heading("Sentiment", text="Sentiment")

table.column("Username", width=160, anchor="w")
table.column("Rating", width=70, anchor="center")
table.column("Review", width=570, anchor="w")
table.column("Sentiment", width=120, anchor="center")

scrollbar = ttk.Scrollbar(table_frame, orient="vertical",
                          command=table.yview)
table.configure(yscrollcommand=scrollbar.set)

table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Status bar
status_label = tk.Label(
    root,
    text="Ready",
    anchor="w",
    bg="#e5eaf0",
    fg="#344054",
    padx=10
)
status_label.pack(fill="x", side="bottom")

root.protocol("WM_DELETE_WINDOW", close_app)
root.mainloop()
