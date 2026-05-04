#!/usr/bin/env python3
"""
CONTRIBUCIÓN 2a: ANÁLISIS HORIZONTAL (TEMPORAL)
Mismo datacenter comparado consigo mismo en el tiempo
Tests estadísticos: ANOVA, Kruskal-Wallis
Comparaciones: por hora, por día, laborables vs festivos
"""

import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# Configuración
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 10)

def load_data():
    """Carga y prepara los datos"""
    df = pd.read_csv('data/azure_bandwidth_continuous.csv')
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['speed_mbps'] = pd.to_numeric(df['upload_speed'].str.replace(' MB/S', ''), errors='coerce')
    df = df[df['filename'] != 'ERROR'].copy()
    
    # Características temporales
    df['hour'] = df['timestamp'].dt.hour
    df['day_of_week'] = df['timestamp'].dt.dayofweek
    df['day_name'] = df['timestamp'].dt.day_name()
    df['is_weekend'] = df['day_of_week'].isin([5, 6])
    
    return df

def test_by_hour(df, region):
    """Test ANOVA/Kruskal-Wallis por hora del día para una región"""
    
    region_data = df[df['region'] == region].copy()
    
    # Agrupar por hora
    groups = [region_data[region_data['hour'] == h]['speed_mbps'].dropna() 
              for h in range(24)]
    
    # Filtrar grupos vacíos
    groups = [g for g in groups if len(g) > 0]
    
    if len(groups) < 2:
        return None, None, None, None
    
    # Test de normalidad (Shapiro-Wilk en muestra combinada)
    all_data = region_data['speed_mbps'].dropna()
    if len(all_data) > 3:
        _, p_normal = stats.shapiro(all_data[:5000])  # Máximo 5000 muestras
    else:
        p_normal = 0
    
    # Si p > 0.05, datos son normales --> ANOVA
    # Si p < 0.05, datos no normales --> Kruskal-Wallis
    if p_normal > 0.05:
        test_name = "ANOVA"
        statistic, p_value = stats.f_oneway(*groups)
    else:
        test_name = "Kruskal-Wallis"
        statistic, p_value = stats.kruskal(*groups)
    
    return test_name, statistic, p_value, p_normal

def test_by_day(df, region):
    """Test por día de la semana para una región"""
    
    region_data = df[df['region'] == region].copy()
    
    # Agrupar por día
    days = region_data['day_name'].unique()
    groups = [region_data[region_data['day_name'] == day]['speed_mbps'].dropna() 
              for day in days]
    
    groups = [g for g in groups if len(g) > 0]
    
    if len(groups) < 2:
        return None, None, None
    
    # Test de normalidad
    all_data = region_data['speed_mbps'].dropna()
    if len(all_data) > 3:
        _, p_normal = stats.shapiro(all_data[:5000])
    else:
        p_normal = 0
    
    if p_normal > 0.05:
        test_name = "ANOVA"
        statistic, p_value = stats.f_oneway(*groups)
    else:
        test_name = "Kruskal-Wallis"
        statistic, p_value = stats.kruskal(*groups)
    
    return test_name, statistic, p_value

def test_weekday_weekend(df, region):
    """Test laborables vs fin de semana para una región"""
    
    region_data = df[df['region'] == region].copy()
    
    weekday = region_data[~region_data['is_weekend']]['speed_mbps'].dropna()
    weekend = region_data[region_data['is_weekend']]['speed_mbps'].dropna()
    
    if len(weekday) < 2 or len(weekend) < 2:
        return None, None, None
    
    # Test de normalidad en ambos grupos
    _, p_weekday = stats.shapiro(weekday[:5000]) if len(weekday) > 3 else (None, 0)
    _, p_weekend = stats.shapiro(weekend[:5000]) if len(weekend) > 3 else (None, 0)
    
    # Si ambos normales --> t-test, si no --> Mann-Whitney U
    if p_weekday > 0.05 and p_weekend > 0.05:
        test_name = "t-test"
        statistic, p_value = stats.ttest_ind(weekday, weekend)
    else:
        test_name = "Mann-Whitney U"
        statistic, p_value = stats.mannwhitneyu(weekday, weekend, alternative='two-sided')
    
    mean_weekday = weekday.mean()
    mean_weekend = weekend.mean()
    diff = mean_weekend - mean_weekday
    
    return test_name, statistic, p_value, mean_weekday, mean_weekend, diff

def plot_hourly_boxplots(df):
    """Gráfico de boxplots por hora para cada región"""
    
    regions = sorted(df['region'].unique())
    
    fig, axes = plt.subplots(4, 2, figsize=(16, 16))
    axes = axes.flatten()
    
    for idx, region in enumerate(regions):
        region_data = df[df['region'] == region]
        
        # Preparar datos para boxplot
        hourly_data = [region_data[region_data['hour'] == h]['speed_mbps'].dropna().values 
                      for h in range(24)]
        
        axes[idx].boxplot(hourly_data, labels=range(24))
        axes[idx].set_xlabel('Hora del Día (UTC)', fontsize=10)
        axes[idx].set_ylabel('Velocidad (MB/s)', fontsize=10)
        axes[idx].set_title(f'{region}', fontsize=11, fontweight='bold')
        axes[idx].grid(True, alpha=0.3, axis='y')
        axes[idx].tick_params(axis='x', labelsize=8)
    
    plt.tight_layout()
    plt.savefig('visualizations/results/2a_hourly_boxplots.png', dpi=300, bbox_inches='tight')
    print("Gráfico guardado: visualizations/results/2a_hourly_boxplots.png")
    plt.close()

def plot_weekly_boxplots(df):
    """Gráfico de boxplots por día de la semana para cada región"""
    
    regions = sorted(df['region'].unique())
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    fig, axes = plt.subplots(4, 2, figsize=(16, 16))
    axes = axes.flatten()
    
    for idx, region in enumerate(regions):
        region_data = df[df['region'] == region]
        
        # Preparar datos para boxplot
        daily_data = [region_data[region_data['day_name'] == day]['speed_mbps'].dropna().values 
                     for day in day_order if day in region_data['day_name'].unique()]
        
        available_days = [day for day in day_order if day in region_data['day_name'].unique()]
        
        axes[idx].boxplot(daily_data, labels=[d[:3] for d in available_days])
        
        axes[idx].set_xlabel('Día de la Semana', fontsize=10)
        axes[idx].set_ylabel('Velocidad (MB/s)', fontsize=10)
        axes[idx].set_title(f'{region}', fontsize=11, fontweight='bold')
        axes[idx].grid(True, alpha=0.3, axis='y')
        axes[idx].tick_params(axis='x', rotation=45, labelsize=9)
        
        # Colorear fondo del fin de semana
        for i, day in enumerate(available_days):
            if day in ['Saturday', 'Sunday']:
                axes[idx].axvspan(i+0.5, i+1.5, alpha=0.1, color='red')
    
    plt.tight_layout()
    plt.savefig('visualizations/results/2a_weekly_boxplots.png', dpi=300, bbox_inches='tight')
    print("Gráfico guardado: visualizations/results/2a_weekly_boxplots.png")
    plt.close()

def main():
    print("=" * 80)
    print("CONTRIBUCIÓN 2a: ANÁLISIS HORIZONTAL (TEMPORAL)")
    print("=" * 80)
    
    # Cargar datos
    print("\nCargando datos...")
    df = load_data()
    print(f"✓ {len(df)} mediciones cargadas\n")
    
    regions = sorted(df['region'].unique())
    
    # ========================================================================
    # TEST POR HORA DEL DÍA
    # ========================================================================
    print("=" * 80)
    print("TEST ESTADÍSTICO: DIFERENCIAS POR HORA DEL DÍA")
    print("=" * 80)
    print("\nH0: No hay diferencias significativas entre horas")
    print("H1: Al menos una hora difiere significativamente\n")
    
    results_hour = []
    
    for region in regions:
        test_name, statistic, p_value, p_normal = test_by_hour(df, region)
        
        if test_name:
            results_hour.append({
                'region': region,
                'test': test_name,
                'statistic': statistic,
                'p_value': p_value,
                'significant': 'Sí' if p_value < 0.05 else 'No',
                'normality_p': p_normal
            })
            
            sig = "✓ SÍ" if p_value < 0.05 else "✗ NO"
            print(f"{region:20s} | {test_name:15s} | p={p_value:.4f} | {sig}")
    
    results_hour_df = pd.DataFrame(results_hour)
    results_hour_df.to_csv('data/results/2a_test_by_hour.csv', index=False)
    print("\nGuardado: data/results/2a_test_by_hour.csv")
    
    # Resumen
    n_significant = results_hour_df['significant'].value_counts().get('Sí', 0)
    print(f"\nResumen: {n_significant}/{len(regions)} regiones con diferencias significativas por hora")
    
    # ========================================================================
    # TEST POR DÍA DE LA SEMANA
    # ========================================================================
    print("\n" + "=" * 80)
    print("TEST ESTADÍSTICO: DIFERENCIAS POR DÍA DE LA SEMANA")
    print("=" * 80)
    print("\nH0: No hay diferencias significativas entre días")
    print("H1: Al menos un día difiere significativamente\n")
    
    results_day = []
    
    for region in regions:
        test_name, statistic, p_value = test_by_day(df, region)
        
        if test_name:
            results_day.append({
                'region': region,
                'test': test_name,
                'statistic': statistic,
                'p_value': p_value,
                'significant': 'Sí' if p_value < 0.05 else 'No'
            })
            
            sig = "SÍ" if p_value < 0.05 else "NO"
            print(f"{region:20s} | {test_name:15s} | p={p_value:.4f} | {sig}")
    
    results_day_df = pd.DataFrame(results_day)
    results_day_df.to_csv('data/results/2a_test_by_day.csv', index=False)
    print("\nGuardado: data/results/2a_test_by_day.csv")
    
    n_significant = results_day_df['significant'].value_counts().get('Sí', 0)
    print(f"\nResumen: {n_significant}/{len(regions)} regiones con diferencias significativas por día")
    
    # ========================================================================
    # TEST LABORABLES VS FIN DE SEMANA
    # ========================================================================
    print("\n" + "=" * 80)
    print("TEST ESTADÍSTICO: LABORABLES VS FIN DE SEMANA")
    print("=" * 80)
    print("\nH0: No hay diferencias entre laborables y fin de semana")
    print("H1: Hay diferencias significativas\n")
    
    results_weekend = []
    
    for region in regions:
        result = test_weekday_weekend(df, region)
        
        if result[0]:
            test_name, statistic, p_value, mean_weekday, mean_weekend, diff = result
            
            results_weekend.append({
                'region': region,
                'test': test_name,
                'mean_weekday': mean_weekday,
                'mean_weekend': mean_weekend,
                'difference': diff,
                'p_value': p_value,
                'significant': 'Sí' if p_value < 0.05 else 'No'
            })
            
            sig = "SÍ" if p_value < 0.05 else "NO"
            direction = "↑" if diff > 0 else "↓"
            print(f"{region:20s} | {test_name:15s} | Δ={diff:+6.2f} MB/s {direction} | p={p_value:.4f} | {sig}")
    
    results_weekend_df = pd.DataFrame(results_weekend)
    results_weekend_df.to_csv('data/results/2a_test_weekday_weekend.csv', index=False)
    print("\nGuardado: data/results/2a_test_weekday_weekend.csv")
    
    n_significant = results_weekend_df['significant'].value_counts().get('Sí', 0)
    print(f"\nResumen: {n_significant}/{len(regions)} regiones con diferencias significativas")
    
    # ========================================================================
    # VISUALIZACIONES
    # ========================================================================
    print("\n" + "=" * 80)
    print("GENERANDO VISUALIZACIONES")
    print("=" * 80)
    
    plot_hourly_boxplots(df)
    plot_weekly_boxplots(df)
    
    # ========================================================================
    # CONCLUSIONES
    # ========================================================================
    print("\n" + "=" * 80)
    print("ANÁLISIS HORIZONTAL COMPLETADO")
    print("=" * 80)
    
    print("\nArchivos generados:")
    print("  - data/results/2a_test_by_hour.csv")
    print("  - data/results/2a_test_by_day.csv")
    print("  - data/results/2a_test_weekday_weekend.csv")
    print("  - visualizations/results/2a_hourly_boxplots.png")
    print("  - visualizations/results/2a_weekly_boxplots.png")

if __name__ == "__main__":
    main()