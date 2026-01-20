import pandas as pd
import glob
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import os

# Suppress annoying warnings for cleaner output
warnings.filterwarnings('ignore')

# Set plot style for professional charts
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

print("Setup Complete. Libraries Loaded.")

# --- STEP 1: LOAD ENROLMENT (DEMAND) ---
print("Loading Enrolment Data...")
# 1. Find all enrolment files in the specific subdirectory
enrol_files = glob.glob(os.path.join("api_data_aadhar_enrolment", "api_data_aadhar_enrolment_*.csv"))

if not enrol_files:
    print("WARNING: No enrolment files found in 'api_data_aadhar_enrolment/'")

df_list = []

for f in enrol_files:
    # Read file
    temp = pd.read_csv(f)
    # Fix Date format - ensure dayfirst is True for DD-MM-YYYY
    temp['date'] = pd.to_datetime(temp['date'], dayfirst=True, errors='coerce')
    df_list.append(temp)

if df_list:
    # 2. Combine into one dataframe
    df_enrol = pd.concat(df_list, ignore_index=True)

    # 3. Filter for the "2020 Birth Cohort" -> PROXY: USE ALL AVAILABLE 2025 DATA
    # Since we only have 2025 data, we use identifying 5-year-olds from the current age_0_5 bucket.
    cohort_2020 = df_enrol.copy() # Use all loaded data (which corresponds to 2025)

    # 4. Aggregate by District
    # 'age_0_5' is a 5-year bucket. We divide by 5 to estimate a single-year cohort (Age 0-1, or Age 4-5).
    # We assume valid enrolments roughly equate to the population of that age.
    demand_df = cohort_2020.groupby(['state', 'district'])['age_0_5'].sum().reset_index()
    demand_df['expected_updates'] = (demand_df['age_0_5'] / 5).astype(int)

    print(f"Processed Demand for {len(demand_df)} Districts.")
    print(demand_df.head())
else:
    print("No Enrolment data found.")
    demand_df = pd.DataFrame(columns=['state', 'district', 'expected_updates'])


# --- STEP 2: LOAD BIOMETRIC (SUPPLY) ---
print("Loading Biometric Update Data...")
bio_files = glob.glob(os.path.join("api_data_aadhar_biometric", "api_data_aadhar_biometric_*.csv"))

if not bio_files:
    print("WARNING: No biometric files found in 'api_data_aadhar_biometric/'")

bio_list = []

for f in bio_files:
    temp = pd.read_csv(f)
    temp['date'] = pd.to_datetime(temp['date'], dayfirst=True, errors='coerce')
    
    # ESTIMATION LOGIC:
    # Data lacks 'bio_age_5'. We have 'bio_age_5_17'.
    # We estimate 5-year-olds as roughly 1/13th of the 5-17 bracket (13 years span).
    if 'bio_age_5_17' in temp.columns:
        temp['bio_age_5'] = (temp['bio_age_5_17'] / 13).astype(int)
    else:
        print(f"Warning: 'bio_age_5_17' column missing in {f}")
        temp['bio_age_5'] = 0
        
    bio_list.append(temp)

if bio_list:
    df_bio = pd.concat(bio_list, ignore_index=True)

    # Filter for the Current Year (2025)
    updates_2025 = df_bio[df_bio['date'].dt.year == 2025].copy()

    # Sum up the updates
    supply_df = updates_2025.groupby(['state', 'district'])['bio_age_5'].sum().reset_index()
    supply_df.rename(columns={'bio_age_5': 'actual_updates'}, inplace=True)

    print(f"Processed Updates for {len(supply_df)} Districts.")
    print(supply_df.head())
else:
    print("No Biometric data found.")
    supply_df = pd.DataFrame(columns=['state', 'district', 'actual_updates'])


# --- STEP 3: CALCULATE THE GAP ---
print("Analyzing Compliance Gaps...")

if not demand_df.empty and not supply_df.empty:
    # 1. Merge Demand (Left) with Supply (Right)
    analysis_df = pd.merge(demand_df, supply_df, on=['state', 'district'], how='left')

    # 2. Fill Missing Values (Districts with 0 updates get 0, not NaN)
    analysis_df['actual_updates'] = analysis_df['actual_updates'].fillna(0)

    # 3. Calculate Key Metrics
    analysis_df['gap'] = analysis_df['expected_updates'] - analysis_df['actual_updates']
    analysis_df['compliance_percentage'] = (analysis_df['actual_updates'] / analysis_df['expected_updates']) * 100
    
    # Handle division by zero edge case if expected_updates is 0
    analysis_df['compliance_percentage'] = analysis_df['compliance_percentage'].fillna(0)

    # 4. Identify Top 10 Crisis Districts (High Gap)
    crisis_districts = analysis_df.sort_values('gap', ascending=False).head(10)

    print("TOP 10 DISTRICTS WITH CRITICAL BACKLOG:")
    print(crisis_districts[['state', 'district', 'gap', 'compliance_percentage']])

    # --- STEP 4: GENERATE CHARTS ---

    # Chart 1: The "Crisis Watchlist"
    plt.figure(figsize=(12, 6))
    barplot = sns.barplot(
        data=crisis_districts,
        x='gap',
        y='district',
        hue='state',
        dodge=False,
        palette='Reds_r'
    )
    plt.title('FORECAST: Top 10 Districts Facing Mandatory Update Bottlenecks (2026)', fontsize=14, fontweight='bold')
    plt.xlabel('Estimated Pending Updates (Children Age 5)', fontsize=12)
    plt.ylabel('District', fontsize=12)
    plt.legend(title='State')
    plt.tight_layout()
    plt.savefig('chart1_crisis_forecast.png', dpi=300) 
    print("Saved chart1_crisis_forecast.png")
    # plt.show() # Commented out for non-interactive run

    # Chart 2: Compliance Distribution
    plt.figure(figsize=(10, 6))
    sns.histplot(analysis_df['compliance_percentage'], bins=20, kde=True, color='teal')
    plt.title('National Compliance Rate Distribution', fontsize=14)
    plt.xlabel('Compliance Percentage (%)', fontsize=12)
    plt.ylabel('Number of Districts', fontsize=12)
    plt.axvline(analysis_df['compliance_percentage'].mean(), color='red', linestyle='--', label='National Avg')
    plt.legend()
    plt.savefig('chart2_national_trend.png', dpi=300)
    print("Saved chart2_national_trend.png")
    # plt.show()

else:
    print("Insufficient data to perform calculations.")
