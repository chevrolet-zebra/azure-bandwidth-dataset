#!/usr/bin/env python3
"""
CONTRIBUCIÓN 1: ESTADÍSTICA DESCRIPTIVA
Medias, varianza, max-min por hora, por día, por región
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)

def load_data():
    """Carga y prepara los datos"""
    df = pd.read_csv('data/azure_bandwidth_continuous.csv')
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['speed_mbps'] = pd.to_numeric(df['upload_speed'].str.replace(' MB/S', ''), errors='coerce')
    
    # Filtrar solo mediciones válidas
    df_clean = df[df['filename'] != 'ERROR'].copy()
    
    # Extraer características temporales
    df_clean['hour'] = df_clean['timestamp'].dt.hour
    df_clean['day_of_week'] = df_clean['timestamp'].dt.dayofweek
    df_clean['day_name'] = df_clean['timestamp'].dt.day_name()
    df_clean['date'] = df_clean['timestamp'].dt.date
    df_clean['is_weekend'] = df_clean['day_of_week'].isin([5, 6])  # Sábado, Domingo
    
    return df_clean

def general_statistics(df):
    """Estadísticas generales del dataset"""
    print("\n" + "="*80)
    print("ESTADÍSTICAS GENERALES DEL DATASET")
    print("="*80)
    
    print(f"\nPeríodo de medición:")
    print(f"  Inicio: {df['timestamp'].min()}")
    print(f"  Fin: {df['timestamp'].max()}")
    print(f"  Duración: {(df['timestamp'].max() - df['timestamp'].min()).days} días")
    
    print(f"\nMediciones:")
    print(f"  Total: {len(df)}")
    print(f"  Por región: {len(df) // len(df['region'].unique())}")
    
    print(f"\nEstadísticas globales de velocidad (MB/s):")
    stats = df['speed_mbps'].describe()
    print(f"  Media: {stats['mean']:.2f}")
    print(f"  Mediana: {stats['50%']:.2f}")
    print(f"  Desviación estándar: {stats['std']:.2f}")
    print(f"  Mínimo: {stats['min']:.2f}")
    print(f"  Máximo: {stats['max']:.2f}")
    print(f"  Rango: {stats['max'] - stats['min']:.2f}")
    print(f"  Coeficiente de variación: {(stats['std']/stats['mean']*100):.2f}%")
    
    return stats

def statistics_by_region(df):
    """Estadísticas descriptivas por región"""
    print("\n" + "="*80)
    print("ESTADÍSTICAS POR REGIÓN")
    print("="*80)
    
    stats_region = df.groupby('region')['speed_mbps'].agg([
        ('count', 'count'),
        ('mean', 'mean'),
        ('median', 'median'),
        ('std', 'std'),
        ('min', 'min'),
        ('max', 'max'),
        ('range', lambda x: x.max() - x.min()),
        ('cv', lambda x: (x.std() / x.mean() * 100))
    ]).round(2)
    
    stats_region.columns = ['N', 'Media', 'Mediana', 'Std', 'Min', 'Max', 'Rango', 'CV(%)']
    
    print("\n", stats_region)
    
    # Guardar
    stats_region.to_csv('data/results/1_statistics_by_region.csv')
    print("\nGuardado: data/results/1_statistics_by_region.csv")
    
    return stats_region

def statistics_by_hour(df):
    """Estadísticas descriptivas por hora del día"""
    print("\n" + "="*80)
    print("ESTADÍSTICAS POR HORA DEL DÍA")
    print("="*80)
    
    stats_hour = df.groupby('hour')['speed_mbps'].agg([
        ('count', 'count'),
        ('mean', 'mean'),
        ('median', 'median'),
        ('std', 'std'),
        ('min', 'min'),
        ('max', 'max'),
        ('range', lambda x: x.max() - x.min())
    ]).round(2)
    
    stats_hour.columns = ['N', 'Media', 'Mediana', 'Std', 'Min', 'Max', 'Rango']
    
    print("\n", stats_hour)
    
    # Identificar hora pico y valle
    peak_hour = stats_hour['Media'].idxmax()
    valley_hour = stats_hour['Media'].idxmin()
    
    print(f"\nHora PICO: {peak_hour}:00 UTC (Media: {stats_hour.loc[peak_hour, 'Media']:.2f} MB/s)")
    print(f"Hora VALLE: {valley_hour}:00 UTC (Media: {stats_hour.loc[valley_hour, 'Media']:.2f} MB/s)")
    print(f"Variación pico-valle: {stats_hour.loc[peak_hour, 'Media'] - stats_hour.loc[valley_hour, 'Media']:.2f} MB/s")
    
    # Guardar
    stats_hour.to_csv('data/results/1_statistics_by_hour.csv')
    print("\n✓ Guardado: data/results/1_statistics_by_hour.csv")
    
    return stats_hour

def statistics_by_day(df):
    """Estadísticas descriptivas por día de la semana"""
    print("\n" + "="*80)
    print("ESTADÍSTICAS POR DÍA DE LA SEMANA")
    print("="*80)
    
    stats_day = df.groupby('day_name')['speed_mbps'].agg([
        ('count', 'count'),
        ('mean', 'mean'),
        ('median', 'median'),
        ('std', 'std'),
        ('min', 'min'),
        ('max', 'max')
    ]).round(2)
    
    # Ordenar días de la semana
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    stats_day = stats_day.reindex([d for d in day_order if d in stats_day.index])
    
    stats_day.columns = ['N', 'Media', 'Mediana', 'Std', 'Min', 'Max']
    
    print("\n", stats_day)
    
    # Guardar
    stats_day.to_csv('data/results/1_statistics_by_day.csv')
    print("\nGuardado: data/results/1_statistics_by_day.csv")
    
    return stats_day

def statistics_weekday_vs_weekend(df):
    """Comparación entre días laborables y fin de semana"""
    print("\n" + "="*80)
    print("COMPARACIÓN: DÍAS LABORABLES VS FIN DE SEMANA")
    print("="*80)
    
    stats_type = df.groupby('is_weekend')['speed_mbps'].agg([
        ('count', 'count'),
        ('mean', 'mean'),
        ('std', 'std'),
        ('min', 'min'),
        ('max', 'max')
    ]).round(2)
    
    stats_type.index = ['Laborables', 'Fin de semana']
    stats_type.columns = ['N', 'Media', 'Std', 'Min', 'Max']
    
    print("\n", stats_type)
    
    # Guardar
    stats_type.to_csv('data/results/1_statistics_weekday_weekend.csv')
    print("\nGuardado: data/results/1_statistics_weekday_weekend.csv")
    
    return stats_type

def plot_descriptive_visualizations(df, stats_region, stats_hour, stats_day):
    """Genera visualizaciones de estadísticas descriptivas"""
    
    # Figura 1: Resumen por región
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Subplot 1: Boxplot por región
    df.boxplot(column='speed_mbps', by='region', ax=axes[0,0])
    axes[0,0].set_xlabel('Región')
    axes[0,0].set_ylabel('Velocidad (MB/s)')
    axes[0,0].set_title('Distribución por Región')
    axes[0,0].set_xticklabels(axes[0,0].get_xticklabels(), rotation=45, ha='right')
    plt.sca(axes[0,0])
    plt.xticks(rotation=45, ha='right')
    
    # Subplot 2: Media y desviación por región
    x = range(len(stats_region))
    axes[0,1].bar(x, stats_region['Media'], yerr=stats_region['Std'], 
                   capsize=5, alpha=0.7, color='steelblue')
    axes[0,1].set_xticks(x)
    axes[0,1].set_xticklabels(stats_region.index, rotation=45, ha='right')
    axes[0,1].set_xlabel('Región')
    axes[0,1].set_ylabel('Velocidad Media (MB/s)')
    axes[0,1].set_title('Media ± Desviación Estándar por Región')
    axes[0,1].grid(axis='y', alpha=0.3)
    
    # Subplot 3: Tendencia por hora
    axes[1,0].plot(stats_hour.index, stats_hour['Media'], marker='o', linewidth=2, markersize=6)
    axes[1,0].fill_between(stats_hour.index, 
                           stats_hour['Media'] - stats_hour['Std'],
                           stats_hour['Media'] + stats_hour['Std'],
                           alpha=0.3)
    axes[1,0].set_xlabel('Hora del Día (UTC)')
    axes[1,0].set_ylabel('Velocidad Media (MB/s)')
    axes[1,0].set_title('Patrón Horario')
    axes[1,0].set_xticks(range(0, 24, 2))
    axes[1,0].grid(True, alpha=0.3)
    
    # Subplot 4: Comparación por día de la semana
    axes[1,1].bar(range(len(stats_day)), stats_day['Media'], 
                   yerr=stats_day['Std'], capsize=5, alpha=0.7, color='coral')
    axes[1,1].set_xticks(range(len(stats_day)))
    axes[1,1].set_xticklabels(stats_day.index, rotation=45, ha='right')
    axes[1,1].set_xlabel('Día de la Semana')
    axes[1,1].set_ylabel('Velocidad Media (MB/s)')
    axes[1,1].set_title('Patrón Semanal')
    axes[1,1].grid(axis='y', alpha=0.3)
    
    plt.suptitle('Estadísticas Descriptivas - Ancho de Banda Azure', 
                 fontsize=16, fontweight='bold', y=1.00)
    plt.tight_layout()
    plt.savefig('visualizations/results/1_descriptive_statistics.png', 
                dpi=300, bbox_inches='tight')
    print("\nGráfico guardado: visualizations/results/1_descriptive_statistics.png")
    plt.close()

def main():
    print("\n" + "="*80)
    print("CONTRIBUCIÓN 1: ANÁLISIS ESTADÍSTICO DESCRIPTIVO")
    print("="*80)
    
    # Crear carpetas de resultados
    import os
    os.makedirs('data/results', exist_ok=True)
    os.makedirs('visualizations/results', exist_ok=True)
    
    # Cargar datos
    print("\nCargando datos...")
    df = load_data()
    print(f"{len(df)} mediciones válidas cargadas")
    
    # Análisis
    general_statistics(df)
    stats_region = statistics_by_region(df)
    stats_hour = statistics_by_hour(df)
    stats_day = statistics_by_day(df)
    statistics_weekday_vs_weekend(df)
    
    # Visualizaciones
    print("\nGenerando visualizaciones...")
    plot_descriptive_visualizations(df, stats_region, stats_hour, stats_day)
    
    print("\n" + "="*80)
    print("ANÁLISIS DESCRIPTIVO COMPLETADO")
    print("="*80)
    print("\nArchivos generados:")
    print("  - data/results/1_statistics_by_region.csv")
    print("  - data/results/1_statistics_by_hour.csv")
    print("  - data/results/1_statistics_by_day.csv")
    print("  - data/results/1_statistics_weekday_weekend.csv")
    print("  - visualizations/results/1_descriptive_statistics.png")

if __name__ == "__main__":
    main()