
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# STUDENT ACADEMIC PERFORMANCE ANALYTICS
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "analytics_data")
REPORT_DIR = os.path.join(BASE_DIR, "reports")
CHART_DIR = os.path.join(REPORT_DIR, "charts")

RAW_FILE = os.path.join(DATA_DIR, "raw_student_records.csv")
CLEAN_FILE = os.path.join(DATA_DIR, "cleaned_student_records.csv")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(CHART_DIR, exist_ok=True)

SUBJECTS = ["Python", "DSA", "ML_Stats", "DBMS"]

sns.set_theme(style="whitegrid")


# ==========================================
# 1. LOAD DATASET
# ==========================================

def load_dataset():
    print("\nLoading Student Dataset...")

    if not os.path.exists(RAW_FILE):
        print("\nERROR: Dataset not found!")
        print("Create this file:")
        print(RAW_FILE)
        print("\nRequired columns:")
        print("Roll_No, Name, Python, DSA, ML_Stats, DBMS,")
        print("Attended, Total_Classes, Semester")
        return None

    df = pd.read_csv(RAW_FILE)

    print("Dataset loaded successfully!")
    print("Original dataset shape:", df.shape)

    print("\nMissing Values:")
    print(df.isnull().sum())

    return df


# ==========================================
# 2. DATA CLEANING
# ==========================================

def clean_dataset(df):

    print("\nCleaning Student Records...")

    required = [
        "Roll_No", "Name", "Python", "DSA",
        "ML_Stats", "DBMS", "Attended",
        "Total_Classes", "Semester"
    ]

    missing_columns = [
        col for col in required if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df = df.copy()

    # Remove duplicate Roll Numbers
    before = len(df)

    df = df.drop_duplicates(
        subset=["Roll_No"],
        keep="first"
    ).copy()

    print("Duplicate rows removed:", before - len(df))

    # Clean subject marks
    for col in SUBJECTS:

        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

        df.loc[
            (df[col] < 0) | (df[col] > 100),
            col
        ] = np.nan

        median_value = df[col].median()

        if pd.isna(median_value):
            median_value = 0

        df[col] = df[col].fillna(
            round(float(median_value), 1)
        )

    # Clean attendance columns
    df["Attended"] = pd.to_numeric(
        df["Attended"], errors="coerce"
    )

    df["Total_Classes"] = pd.to_numeric(
        df["Total_Classes"], errors="coerce"
    )

    df["Attended"] = df["Attended"].fillna(0)
    df["Total_Classes"] = df["Total_Classes"].fillna(0)

    df["Total_Classes"] = df["Total_Classes"].clip(lower=0)

    df["Attended"] = np.minimum(
        df["Attended"].clip(lower=0),
        df["Total_Classes"]
    )

    # Calculate attendance percentage
    df["Attendance_Pct"] = np.where(
        df["Total_Classes"] > 0,
        (df["Attended"] / df["Total_Classes"]) * 100,
        0
    )

    df["Attendance_Pct"] = df["Attendance_Pct"].clip(
        0, 100
    ).round(2)

    print("Data cleaning completed!")

    return df


# ==========================================
# 3. NUMPY STATISTICAL CALCULATIONS
# ==========================================

def calculate_statistics(df):

    print("\nCalculating Academic Statistics...")

    marks_array = df[SUBJECTS].to_numpy(dtype=float)

    # Student-wise average
    df["Average_Marks"] = np.round(
        np.mean(marks_array, axis=1), 2
    )

    # Total marks
    df["Total_Marks"] = np.round(
        np.sum(marks_array, axis=1), 2
    )

    # Overall statistics
    print("\n========== OVERALL STATISTICS ==========")

    print("Mean:", round(np.mean(marks_array), 2))
    print("Median:", round(np.median(marks_array), 2))

    if marks_array.size > 1:
        print(
            "Standard Deviation:",
            round(np.std(marks_array, ddof=1), 2)
        )
    else:
        print("Standard Deviation: Not available")

    print("Maximum Marks:", np.max(marks_array))
    print("Minimum Marks:", np.min(marks_array))

    print("========================================")

    return df


# ==========================================
# 4. GRADE CALCULATION
# ==========================================

def grade_from_avg(score):

    if score >= 90:
        return "A+"
    elif score >= 80:
        return "A"
    elif score >= 70:
        return "B"
    elif score >= 60:
        return "C"
    elif score >= 50:
        return "D"
    else:
        return "F"


def calculate_grades(df):

    df["Grade"] = df["Average_Marks"].apply(
        grade_from_avg
    )

    print("\nGrade Calculation Completed!")

    return df


# ==========================================
# 5. TOP 3 STUDENTS
# ==========================================

def find_toppers(df):

    print("\n========== TOP 3 STUDENTS ==========")

    top_3 = df.sort_values(
        by="Average_Marks",
        ascending=False
    ).head(3)

    print(
        top_3[
            ["Roll_No", "Name", "Average_Marks", "Grade"]
        ].to_string(index=False)
    )

    return top_3


# ==========================================
# 6. STUDENTS REQUIRING ACADEMIC SUPPORT
# ==========================================

def find_support_students(df):

    print("\n========== ACADEMIC SUPPORT STUDENTS ==========")

    support = df[
        (df["Average_Marks"] < 60) |
        (df["Attendance_Pct"] < 75)
    ]

    if support.empty:
        print("No students require academic support.")
    else:
        print(
            support[
                [
                    "Roll_No",
                    "Name",
                    "Average_Marks",
                    "Attendance_Pct"
                ]
            ].to_string(index=False)
        )

    return support


# ==========================================
# 7. SUBJECT-WISE ANALYSIS
# ==========================================

def subject_analysis(df):

    print("\n========== SUBJECT ANALYSIS ==========")

    subject_means = df[SUBJECTS].mean()

    print(subject_means.round(2))

    highest = subject_means.idxmax()
    lowest = subject_means.idxmin()

    print("\nHighest Average Subject:", highest)
    print("Lowest Average Subject:", lowest)

    return subject_means


# ==========================================
# 8. SEMESTER ANALYSIS
# ==========================================

def semester_analysis(df):

    print("\n========== SEMESTER ANALYSIS ==========")

    summary = df.groupby("Semester").agg(
        Students=("Roll_No", "count"),
        Mean_Score=("Average_Marks", "mean"),
        Avg_Attendance=("Attendance_Pct", "mean")
    ).round(2)

    print(summary)

    return summary


# ==========================================
# 9. DATA EXPORT
# ==========================================

def export_data(df):

    df.to_csv(CLEAN_FILE, index=False)

    print("\nCleaned Dataset Exported Successfully!")
    print("Location:", CLEAN_FILE)


# ==========================================
# 10. VISUALIZATION 1 - BAR GRAPH
# Subject-wise Average Marks
# ==========================================

def subject_bar_chart(df):

    plt.figure(figsize=(9, 5))

    averages = df[SUBJECTS].mean()

    sns.barplot(
        x=averages.index,
        y=averages.values
    )

    plt.title("Subject-Wise Average Marks")
    plt.xlabel("Subjects")
    plt.ylabel("Average Marks")
    plt.ylim(0, 100)

    for i, value in enumerate(averages.values):
        plt.text(i, value + 1, f"{value:.1f}", ha="center")

    plt.tight_layout()

    plt.savefig(
        os.path.join(CHART_DIR, "subject_average.png")
    )
    plt.close()


# ==========================================
# 11. VISUALIZATION 2 - PIE CHART
# Grade Distribution
# ==========================================

def grade_pie_chart(df):

    plt.figure(figsize=(7, 7))

    grade_counts = (
        df["Grade"]
        .value_counts()
        .reindex(["A+", "A", "B", "C", "D", "F"], fill_value=0)
    )

    grade_counts = grade_counts[grade_counts > 0]

    plt.pie(
        grade_counts,
        labels=grade_counts.index,
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Grade Distribution Across Students")

    plt.tight_layout()

    plt.savefig(
        os.path.join(CHART_DIR, "grade_distribution.png")
    )
    plt.close()


# ==========================================
# 12. VISUALIZATION 3 - LINE GRAPH
# Semester Performance
# ==========================================

def semester_line_chart(df):

    summary = df.groupby("Semester")[
        "Average_Marks"
    ].mean()

    plt.figure(figsize=(9, 5))

    plt.plot(
        summary.index.astype(str),
        summary.values,
        marker="o",
        linewidth=2
    )

    plt.title("Semester Average Performance Trend")
    plt.xlabel("Semester")
    plt.ylabel("Average Marks")
    plt.ylim(0, 100)
    plt.grid(True)

    plt.tight_layout()

    plt.savefig(
        os.path.join(CHART_DIR, "semester_trend.png")
    )
    plt.close()


# ==========================================
# 13. VISUALIZATION 4 - HISTOGRAM
# Student Average Distribution
# ==========================================

def histogram_chart(df):

    plt.figure(figsize=(9, 5))

    sns.histplot(
        df["Average_Marks"],
        bins=10,
        kde=True
    )

    plt.title("Student Average Marks Distribution")
    plt.xlabel("Average Marks")
    plt.ylabel("Number of Students")

    plt.tight_layout()

    plt.savefig(
        os.path.join(CHART_DIR, "average_histogram.png")
    )
    plt.close()


# ==========================================
# 14. VISUALIZATION 5 - BOX PLOT
# Subject Score Spread
# ==========================================

def boxplot_chart(df):

    plt.figure(figsize=(9, 5))

    sns.boxplot(data=df[SUBJECTS])

    plt.title("Subject-Wise Marks Distribution")
    plt.xlabel("Subjects")
    plt.ylabel("Marks")

    plt.tight_layout()

    plt.savefig(
        os.path.join(CHART_DIR, "subject_boxplot.png")
    )
    plt.close()


# ==========================================
# 15. VISUALIZATION 6 - CORRELATION HEATMAP
# ==========================================

def heatmap_chart(df):

    plt.figure(figsize=(9, 6))

    correlation_columns = SUBJECTS + [
        "Attendance_Pct",
        "Average_Marks"
    ]

    correlation = df[
        correlation_columns
    ].corr()

    sns.heatmap(
        correlation,
        annot=True,
        cmap="Blues",
        fmt=".2f",
        linewidths=0.5
    )

    plt.title("Subject and Attendance Correlation")

    plt.tight_layout()

    plt.savefig(
        os.path.join(CHART_DIR, "correlation_heatmap.png")
    )
    plt.close()


# ==========================================
# 16. VISUALIZATION 7 - COUNT PLOT
# Academic Support by Semester
# ==========================================

def support_count_chart(df):

    chart_data = df.copy()

    chart_data["Academic_Status"] = np.where(
        (chart_data["Average_Marks"] < 60) |
        (chart_data["Attendance_Pct"] < 75),
        "Needs Support",
        "On Track"
    )

    plt.figure(figsize=(9, 5))

    sns.countplot(
        data=chart_data,
        x="Academic_Status",
        hue="Semester"
    )

    plt.title("Support Status Count by Semester")
    plt.xlabel("Academic Status")
    plt.ylabel("Student Count")

    plt.tight_layout()

    plt.savefig(
        os.path.join(CHART_DIR, "support_count.png")
    )
    plt.close()


# ==========================================
# 17. EXECUTIVE DASHBOARD
# ==========================================

def create_dashboard(df, top_3):

    fig = plt.figure(figsize=(16, 10))

    fig.suptitle(
        "STUDENT ACADEMIC PERFORMANCE ANALYTICS DASHBOARD",
        fontsize=17,
        fontweight="bold"
    )

    total_students = len(df)
    class_average = df["Average_Marks"].mean()
    highest_score = df["Average_Marks"].max()
    attendance = df["Attendance_Pct"].mean()

    # KPI section
    kpis = [
        ("TOTAL STUDENTS", f"{total_students}"),
        ("CLASS MEAN", f"{class_average:.2f}/100"),
        ("HIGHEST SCORE", f"{highest_score:.2f}"),
        ("AVG ATTENDANCE", f"{attendance:.2f}%")
    ]

    for i, (label, value) in enumerate(kpis):

        ax = fig.add_axes([
            0.05 + i * 0.235,
            0.79,
            0.21,
            0.12
        ])

        ax.axis("off")

        ax.text(
            0.5, 0.7, label,
            ha="center",
            fontsize=10,
            fontweight="bold"
        )

        ax.text(
            0.5, 0.25, value,
            ha="center",
            fontsize=17,
            color="darkblue",
            fontweight="bold"
        )

    # Subject performance
    ax1 = fig.add_subplot(2, 2, 1)

    sns.barplot(
        x=SUBJECTS,
        y=[df[s].mean() for s in SUBJECTS],
        ax=ax1
    )

    ax1.set_title("Subject-Wise Average Performance")
    ax1.set_ylim(0, 100)
    ax1.set_ylabel("Average Marks")

    # Semester trend
    ax2 = fig.add_subplot(2, 2, 2)

    semester_avg = df.groupby("Semester")[
        "Average_Marks"
    ].mean()

    ax2.plot(
        semester_avg.index.astype(str),
        semester_avg.values,
        marker="o"
    )

    ax2.set_title("Semester Performance Trend")
    ax2.set_ylabel("Average Marks")
    ax2.set_ylim(0, 100)

    # Grade distribution
    ax3 = fig.add_subplot(2, 2, 3)

    grade_counts = (
        df["Grade"]
        .value_counts()
        .reindex(["A+", "A", "B", "C", "D", "F"], fill_value=0)
    )

    ax3.bar(
        grade_counts.index,
        grade_counts.values
    )

    ax3.set_title("Grade Distribution")
    ax3.set_xlabel("Grades")
    ax3.set_ylabel("Students")

    # Attendance distribution
    ax4 = fig.add_subplot(2, 2, 4)

    sns.histplot(
        df["Attendance_Pct"],
        bins=10,
        kde=True,
        ax=ax4
    )

    ax4.set_title("Attendance Distribution")
    ax4.set_xlabel("Attendance Percentage")

    plt.tight_layout(rect=[0, 0, 1, 0.92])

    dashboard_path = os.path.join(
        REPORT_DIR,
        "academic_dashboard.png"
    )

    plt.savefig(
        dashboard_path,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()

    print("\nExecutive Dashboard Created!")
    print(dashboard_path)


# ==========================================
# 18. GENERATE ANALYTICS REPORT
# ==========================================

def generate_report(
    df, top_3, support, subject_means, semester_summary
):

    report_path = os.path.join(
        REPORT_DIR,
        "academic_analytics_report.txt"
    )

    with open(report_path, "w", encoding="utf-8") as file:

        file.write(
            "STUDENT ACADEMIC PERFORMANCE ANALYTICS REPORT\n"
        )

        file.write("=" * 55 + "\n\n")

        file.write(
            f"Total Students: {len(df)}\n"
        )

        file.write(
            f"Overall Mean: {df['Average_Marks'].mean():.2f}\n"
        )

        file.write(
            f"Overall Median: {df['Average_Marks'].median():.2f}\n"
        )

        file.write(
            f"Average Attendance: {df['Attendance_Pct'].mean():.2f}%\n\n"
        )

        file.write("TOP 3 STUDENTS\n")
        file.write("-" * 40 + "\n")

        file.write(
            top_3[
                ["Roll_No", "Name", "Average_Marks", "Grade"]
            ].to_string(index=False)
        )

        file.write("\n\nACADEMIC SUPPORT STUDENTS\n")
        file.write("-" * 40 + "\n")

        if support.empty:
            file.write("No students require support.\n")
        else:
            file.write(
                support[
                    [
                        "Roll_No",
                        "Name",
                        "Average_Marks",
                        "Attendance_Pct"
                    ]
                ].to_string(index=False)
            )

        file.write("\n\nSUBJECT-WISE AVERAGES\n")
        file.write("-" * 40 + "\n")

        file.write(subject_means.to_string())

        file.write("\n\nSEMESTER ANALYSIS\n")
        file.write("-" * 40 + "\n")

        file.write(semester_summary.to_string())

        file.write("\n\nGRADE DISTRIBUTION\n")
        file.write("-" * 40 + "\n")

        file.write(
            df["Grade"].value_counts().to_string()
        )

        file.write("\n\nREPORT GENERATED SUCCESSFULLY\n")

    print("\nAnalytics Report Generated!")
    print(report_path)


# ==========================================
# 19. MAIN ANALYTICS PIPELINE
# ==========================================

def main():

    print("\n")
    print("=" * 55)
    print(" STUDENT ACADEMIC PERFORMANCE ANALYTICS")
    print("=" * 55)

    # Load
    df = load_dataset()

    if df is None:
        return

    try:
        # Clean records
        df = clean_dataset(df)

        # NumPy calculations
        df = calculate_statistics(df)

        # Grades
        df = calculate_grades(df)

        # Analysis
        top_3 = find_toppers(df)

        support = find_support_students(df)

        subject_means = subject_analysis(df)

        semester_summary = semester_analysis(df)

        # Export cleaned CSV
        export_data(df)

        # Generate seven charts
        print("\nGenerating Visualizations...")

        subject_bar_chart(df)
        grade_pie_chart(df)
        semester_line_chart(df)
        histogram_chart(df)
        boxplot_chart(df)
        heatmap_chart(df)
        support_count_chart(df)

        print("Seven visualization charts generated!")

        # Executive dashboard
        create_dashboard(df, top_3)

        # Text report
        generate_report(
            df,
            top_3,
            support,
            subject_means,
            semester_summary
        )

        print("\n")
        print("=" * 55)
        print(" ANALYTICS PROCESS COMPLETED SUCCESSFULLY!")
        print("=" * 55)

        print("\nGenerated Files:")
        print("1. Cleaned Student CSV")
        print("2. Seven Visualization Charts")
        print("3. Executive Dashboard")
        print("4. Academic Analytics Report")

    except Exception as error:
        print("\nAn error occurred:", error)


# ==========================================
# RUN PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
