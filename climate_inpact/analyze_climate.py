import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as plt_sns
import os
from sklearn.linear_model import LinearRegression
import warnings

# Suppress annoying plot warnings if any
warnings.filterwarnings('ignore')

def clean_data(file_path):
    # 1. Load data
    df = pd.read_csv(file_path)
    
    # 2. Remove duplicates
    df = df.drop_duplicates().reset_index(drop=True)
    
    # 3. Standardize 'country' col (Rwnda, RWANDA -> Rwanda)
    df['country'] = df['country'].str.strip().str.capitalize()
    df['country'] = df['country'].replace({'Rwnda': 'Rwanda'})
    
    # 4. Standardize 'date'
    # Mixed formats: use inferred datetime format
    df['date'] = pd.to_datetime(df['date'], format='mixed', dayfirst=False)
    
    # Sort by date
    df = df.sort_values(by='date').reset_index(drop=True)
    
    # 5. Clean 'temperature'
    # convert 31C -> 31
    if df['temperature'].dtype == object:
        df['temperature'] = df['temperature'].str.replace('C', '', regex=False)
    df['temperature'] = pd.to_numeric(df['temperature'], errors='coerce')
    
    # Remove outlier 100
    df = df[df['temperature'] != 100].copy()
    
    # 6. Clean 'rainfall_mm'
    if df['rainfall_mm'].dtype == object:
        df['rainfall_mm'] = df['rainfall_mm'].replace('ten', '10')
    df['rainfall_mm'] = pd.to_numeric(df['rainfall_mm'], errors='coerce')
    # Fix negative rainfall
    df.loc[df['rainfall_mm'] < 0, 'rainfall_mm'] = 0
    
    # 7. Convert AQI and CO2 to numeric
    df['aqi'] = pd.to_numeric(df['aqi'], errors='coerce')
    df['co2_ppm'] = pd.to_numeric(df['co2_ppm'], errors='coerce')

    # 8. Handle missing values using interpolation for time series
    df = df.set_index('date')
    df[['temperature', 'rainfall_mm', 'aqi', 'co2_ppm']] = df[['temperature', 'rainfall_mm', 'aqi', 'co2_ppm']].interpolate(method='time')
    
    # Fill any remaining NaNs at the strictly first or last positions with forward/backward fill
    df[['temperature', 'rainfall_mm', 'aqi', 'co2_ppm']] = df[['temperature', 'rainfall_mm', 'aqi', 'co2_ppm']].bfill().ffill()
    df = df.reset_index()
    
    return df

def generate_insights(df):
    hottest_day = df.loc[df['temperature'].idxmax()]
    worst_aqi = df.loc[df['aqi'].idxmax()]
    total_rainfall = df['rainfall_mm'].sum()
    max_rainfall_day = df.loc[df['rainfall_mm'].idxmax()]
    
    pollution_spikes = df[df['aqi'] >= 45] # threshold for poor air quality in this dataset
    
    print("--- INSIGHTS & EXPLORATION ---")
    print(f"Hottest Day: {hottest_day['date'].date()} with {hottest_day['temperature']} C")
    print(f"Worst Air Quality: {worst_aqi['date'].date()} with AQI {worst_aqi['aqi']:.1f}")
    print(f"Rainfall Pattern: {total_rainfall:.1f} mm total. Max rainfall on {max_rainfall_day['date'].date()} ({max_rainfall_day['rainfall_mm']:.1f} mm)")
    
    print(f"Pollution Spikes (AQI >= 45): {len(pollution_spikes)} days")
    for _, row in pollution_spikes.iterrows():
        print(f"   - {row['date'].date()}: AQI {row['aqi']:.1f}")
    
    return hottest_day, worst_aqi

def advanced_analysis(df):
    print("\n--- ADVANCED ANALYSIS ---")
    # Moving Average
    df['temp_7d_ma'] = df['temperature'].rolling(window=7, min_periods=1).mean()
    print("7-Day Moving Average calculated for temperature.")
    
    # Anomaly Detection (Z-score on AQI) (std dev might be 0 if all points same, so add tiny eps)
    mean_aqi = df['aqi'].mean()
    std_aqi = df['aqi'].std() + 1e-9
    df['aqi_zscore'] = (df['aqi'] - mean_aqi) / std_aqi
    anomalies = df[df['aqi_zscore'].abs() > 2] # simple Z-score > 2 threshold
    if not anomalies.empty:
        print("Anomalies Detected in AQI:")
        for _, row in anomalies.iterrows():
            print(f"   - {row['date'].date()}: AQI {row['aqi']:.1f} (Z-score: {row['aqi_zscore']:.2f})")
    else:
        print("No major anomalies detected in AQI.")
        
    # Time Series Prediction (Future 3 days Temperature)
    # Convert dates to ordinal mapping for simple Linear Regression
    df['days_since_start'] = (df['date'] - df['date'].min()).dt.days
    
    X = df[['days_since_start']].values
    y = df['temperature'].values
    
    model = LinearRegression()
    model.fit(X, y)
    
    last_day = df['days_since_start'].max()
    future_X = np.array([[last_day + 1], [last_day + 2], [last_day + 3]])
    forecast = model.predict(future_X)
    
    print("Temperature Forecast (Next 3 Days):")
    for i, temp_f in enumerate(forecast, 1):
        future_date = df['date'].max() + pd.Timedelta(days=i)
        print(f"   - {future_date.date()}: {temp_f:.1f} C")
        
    return df

def visualize_data(df):
    plt_sns.set_theme(style="darkgrid", palette="deep")
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Climate Impact Analysis Dashboard', fontsize=20, fontweight='bold')
    
    # 1. Temperature Trend
    axes[0, 0].plot(df['date'], df['temperature'], color='red', marker='o', label='Daily Temp')
    axes[0, 0].plot(df['date'], df['temp_7d_ma'], color='orange', linestyle='--', label='7D Moving Avg')
    axes[0, 0].set_title('Temperature Trend (°C)', fontsize=14)
    axes[0, 0].set_ylabel('Temperature (°C)')
    axes[0, 0].tick_params(axis='x', rotation=45)
    axes[0, 0].legend()
    
    # 2. AQI Chart (Area)
    axes[0, 1].fill_between(df['date'], df['aqi'], color="purple", alpha=0.3)
    axes[0, 1].plot(df['date'], df['aqi'], color="purple", marker='.')
    axes[0, 1].axhline(y=45, color='r', linestyle='--', label='High Pollution Threshold')
    axes[0, 1].set_title('Air Quality Index (AQI)', fontsize=14)
    axes[0, 1].set_ylabel('AQI Score')
    axes[0, 1].tick_params(axis='x', rotation=45)
    axes[0, 1].legend()
    
    # 3. Rainfall Bar Chart
    axes[1, 0].bar(df['date'], df['rainfall_mm'], color='blue', alpha=0.7)
    axes[1, 0].set_title('Daily Rainfall (mm)', fontsize=14)
    axes[1, 0].set_ylabel('Rainfall (mm)')
    axes[1, 0].tick_params(axis='x', rotation=45)
    
    # 4. CO2 Trend
    axes[1, 1].plot(df['date'], df['co2_ppm'], color='gray', linewidth=2)
    axes[1, 1].set_title('CO₂ Concentration (ppm)', fontsize=14)
    axes[1, 1].set_ylabel('CO₂ (ppm)')
    axes[1, 1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    
    # Save the figure
    save_path = os.path.join(os.path.dirname(__file__), 'dashboard.png')
    plt.savefig(save_path, dpi=300)
    print(f"\nVisualizations saved as: {save_path}")
    
    # Print KPI Cards
    avg_temp = df['temperature'].mean()
    max_aqi = df['aqi'].max()
    print("\n--- KPI CARDS ---")
    print(f"Average Temperature: {avg_temp:.1f} C")
    print(f"Maximum AQI: {max_aqi:.1f}")

def main():
    file_path = os.path.join(os.path.dirname(__file__), 'climate_impact_raw.csv')
    
    print("Starting Climate Impact Analysis...\n")
    df_clean = clean_data(file_path)
    
    # Save the cleaned data to CSV
    clean_file_path = os.path.join(os.path.dirname(__file__), 'climate_impact_clean.csv')
    try:
        df_clean.to_csv(clean_file_path, index=False)
        print(f"Clean dataset saved to: {clean_file_path}\n")
    except PermissionError:
        print(f"Warning: Permission denied when attempting to overwrite '{clean_file_path}'.")
        print("Please ensure the file is not open in another program (like Excel) and try again.")
        fallback_path = os.path.join(os.path.dirname(__file__), 'climate_impact_clean_v2.csv')
        df_clean.to_csv(fallback_path, index=False)
        print(f"As a fallback, clean dataset saved to: {fallback_path}\n")
    
    # Insights
    generate_insights(df_clean)
    
    # Advanced
    df_clean = advanced_analysis(df_clean)
    
    # Visualize
    visualize_data(df_clean)
    
if __name__ == "__main__":
    main()
