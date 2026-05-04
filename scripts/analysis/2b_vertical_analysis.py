#!/usr/bin/env python3
"""
CONTRIBUCIÓN 2b: ANÁLISIS VERTICAL (CORRELACIÓN ENTRE REGIONES)
¿Múltiples datacenters cambian simultáneamente o de forma independiente?
Análisis de correlación temporal entre regiones
"""

import pandas as pd
import numpy as np
from scipy import stats
from scipy.cluster.hierarchy import dendrogram, linkage
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# Configuración
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 10)

def load_data():
    """Carga y prepara los datos"""
    df = pd.read_csv('data/azure_bandwidth_continuous.csv')
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['speed_mbps'] = pd.to_numeric(df['upload_speed'].str.replace(' MB/S', ''), errors='coerce')
    df = df[df['filename'] != 'ERROR'].copy()
    return df

def create_time_series_matrix(df):
    """Crea matriz con series temporales por región (resampled cada hora)"""
    
    # Redondear timestamps a la hora más cercana para alinear mediciones
    df['timestamp_hour'] = df['timestamp'].dt.floor('H')
    
    # Pivot usando timestamp por hora
    pivot = df.pivot_table(
        values='speed_mbps',
        index='timestamp_hour',
        columns='region',
        aggfunc='mean'  # Si hay múltiples mediciones en la misma hora, promediar
    )
    
    # Rellenar huecos pequeños (máximo 2 horas) con interpolación lineal
    pivot = pivot.interpolate(method='linear', limit=2, limit_direction='both')
    
    # Eliminar filas con demasiados NaN (>50% de regiones sin datos)
    pivot = pivot.dropna(thresh=len(pivot.columns) * 0.5)
    
    print(f"\nMatriz de series temporales (alineada por hora):")
    print(f"  Horas únicas: {len(pivot)}")
    print(f"  Regiones: {len(pivot.columns)}")
    print(f"  Datos completos: {(~pivot.isna()).sum().sum()}/{pivot.size}")
    print(f"  Cobertura: {(1 - pivot.isna().sum().sum() / pivot.size) * 100:.1f}%")
    
    return pivot

def calculate_correlation_matrices(pivot):
    """Calcula matrices de correlación (Pearson y Spearman)"""
    
    # Correlación de Pearson (lineal)
    corr_pearson = pivot.corr(method='pearson')
    
    # Correlación de Spearman (no paramétrica)
    corr_spearman = pivot.corr(method='spearman')
    
    return corr_pearson, corr_spearman

def analyze_correlation_distribution(corr_matrix):
    """Analiza la distribución de correlaciones"""
    
    # Extraer triángulo superior (sin diagonal)
    mask = np.triu(np.ones_like(corr_matrix), k=1).astype(bool)
    correlations = corr_matrix.values[mask]
    correlations = correlations[~np.isnan(correlations)]
    
    if len(correlations) == 0:
        print("\nNo hay suficientes datos para calcular correlaciones")
        return None, None
    
    stats_dict = {
        'n_pairs': len(correlations),
        'mean': correlations.mean(),
        'median': np.median(correlations),
        'std': correlations.std(),
        'min': correlations.min(),
        'max': correlations.max(),
        'q25': np.percentile(correlations, 25),
        'q75': np.percentile(correlations, 75)
    }
    
    return stats_dict, correlations

def test_independence(corr_matrix, n_observations):
    """Test de hipótesis: ¿Las regiones son independientes?"""
    
    # Para cada par de regiones, test de correlación significativa
    results = []
    
    regions = corr_matrix.index.tolist()
    
    for i in range(len(regions)):
        for j in range(i+1, len(regions)):
            r = corr_matrix.iloc[i, j]
            
            if not np.isnan(r):
                # Test de significancia de correlación
                # H0: correlación = 0 (independientes)
                # Estadístico t
                t_stat = r * np.sqrt(n_observations - 2) / np.sqrt(1 - r**2)
                p_value = 2 * (1 - stats.t.cdf(abs(t_stat), n_observations - 2))
                
                results.append({
                    'region1': regions[i],
                    'region2': regions[j],
                    'correlation': r,
                    'p_value': p_value,
                    'significant': 'Sí' if p_value < 0.05 else 'No'
                })
    
    return pd.DataFrame(results)

def find_pairs_extremes(pairs_df):
    """Encuentra pares más y menos correlacionados"""
    
    pairs_sorted = pairs_df.sort_values('correlation', ascending=False)
    
    most_correlated = pairs_sorted.head(5)
    least_correlated = pairs_sorted.tail(5)
    
    return most_correlated, least_correlated

def plot_correlation_heatmap(corr_matrix, title, filename):
    """Heatmap de correlación"""
    
    plt.figure(figsize=(10, 8))
    
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    
    sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.3f',
               cmap='RdBu_r', center=0, vmin=-1, vmax=1,
               square=True, linewidths=1,
               cbar_kws={'label': 'Coeficiente de Correlación'})
    
    plt.title(title, fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(f'visualizations/results/{filename}', dpi=300, bbox_inches='tight')
    print(f"Gráfico guardado: visualizations/results/{filename}")
    plt.close()

def plot_correlation_distribution(correlations, stats_dict):
    """Histograma de distribución de correlaciones"""
    
    plt.figure(figsize=(10, 6))
    
    plt.hist(correlations, bins=20, edgecolor='black', alpha=0.7, color='steelblue')
    plt.axvline(stats_dict['mean'], color='red', linestyle='--', linewidth=2,
               label=f"Media: {stats_dict['mean']:.3f}")
    plt.axvline(stats_dict['median'], color='orange', linestyle='--', linewidth=2,
               label=f"Mediana: {stats_dict['median']:.3f}")
    
    plt.xlabel('Coeficiente de Correlación', fontsize=12)
    plt.ylabel('Frecuencia (Pares de Regiones)', fontsize=12)
    plt.title('Distribución de Correlaciones entre Regiones', fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3, axis='y')
    
    # Añadir interpretación
    mean_corr = stats_dict['mean']
    if mean_corr > 0.7:
        interpretation = "Correlación ALTA\n→ Regiones tienden a variar juntas\n→ Redundancia multinube limitada"
        color = 'red'
    elif mean_corr > 0.4:
        interpretation = "Correlación MODERADA\n→ Cierta sincronización\n→ Redundancia multinube parcial"
        color = 'orange'
    else:
        interpretation = "Correlación BAJA\n→ Variación independiente\n→ Redundancia multinube efectiva"
        color = 'green'
    
    plt.text(0.05, 0.95, interpretation, transform=plt.gca().transAxes,
            fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor=color, alpha=0.3))
    
    plt.tight_layout()
    plt.savefig('visualizations/results/2b_correlation_distribution.png', dpi=300, bbox_inches='tight')
    print("Gráfico guardado: visualizations/results/2b_correlation_distribution.png")
    plt.close()

def plot_clustering_dendrogram(corr_matrix):
    """Dendrograma de clustering jerárquico"""
    
    # Convertir correlación a distancia
    distance_matrix = 1 - corr_matrix.abs()
    
    # Clustering
    linkage_matrix = linkage(distance_matrix, method='average')
    
    plt.figure(figsize=(12, 6))
    dendrogram(linkage_matrix, labels=corr_matrix.index,
              leaf_font_size=11, color_threshold=0.5)
    
    plt.xlabel('Región', fontsize=12)
    plt.ylabel('Distancia (1 - |correlación|)', fontsize=12)
    plt.title('Clustering Jerárquico de Regiones por Similitud de Comportamiento',
             fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('visualizations/results/2b_clustering_dendrogram.png', dpi=300, bbox_inches='tight')
    print("Gráfico guardado: visualizations/results/2b_clustering_dendrogram.png")
    plt.close()

def plot_time_series_comparison(pivot):
    """Gráfico comparativo de series temporales"""
    
    # Normalizar series (Z-score) para comparar patrones
    pivot_normalized = (pivot - pivot.mean()) / pivot.std()
    
    # Tomar una muestra de 200 puntos para visualización clara
    sample = pivot_normalized.iloc[::max(1, len(pivot_normalized)//200)]
    
    plt.figure(figsize=(14, 8))
    
    for col in sample.columns:
        plt.plot(sample.index, sample[col], label=col, alpha=0.7, linewidth=1.5)
    
    plt.xlabel('Tiempo', fontsize=12)
    plt.ylabel('Velocidad Normalizada (Z-score)', fontsize=12)
    plt.title('Series Temporales Normalizadas - Comparación de Patrones', fontsize=14, fontweight='bold')
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True, alpha=0.3)
    plt.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    plt.tight_layout()
    plt.savefig('visualizations/results/2b_time_series_normalized.png', dpi=300, bbox_inches='tight')
    print("Gráfico guardado: visualizations/results/2b_time_series_normalized.png")
    plt.close()

def main():
    print("=" * 80)
    print("CONTRIBUCIÓN 2b: ANÁLISIS VERTICAL (CORRELACIÓN ENTRE REGIONES)")
    print("=" * 80)
    
    # Cargar datos
    print("\nCargando datos...")
    df = load_data()
    print(f"✓ {len(df)} mediciones cargadas")
    
    # Crear matriz de series temporales
    print("\n" + "=" * 80)
    print("1. CREANDO MATRIZ DE SERIES TEMPORALES")
    print("=" * 80)
    
    pivot = create_time_series_matrix(df)
    
    # Calcular correlaciones
    print("\n" + "=" * 80)
    print("2. CALCULANDO CORRELACIONES")
    print("=" * 80)
    
    corr_pearson, corr_spearman = calculate_correlation_matrices(pivot)
    
    # Guardar matrices
    corr_pearson.to_csv('data/results/2b_correlation_pearson.csv')
    corr_spearman.to_csv('data/results/2b_correlation_spearman.csv')
    print("\nMatrices guardadas:")
    print("  - data/results/2b_correlation_pearson.csv")
    print("  - data/results/2b_correlation_spearman.csv")
    
    # Analizar distribución de correlaciones
    print("\n" + "=" * 80)
    print("3. ANÁLISIS DE DISTRIBUCIÓN DE CORRELACIONES (Pearson)")
    print("=" * 80)
    
    result = analyze_correlation_distribution(corr_pearson)
    
    if result[0] is not None:
        stats_dict, correlations = result
        print(f"\nEstadísticas de {stats_dict['n_pairs']} pares de regiones:")
        print(f"  Media:          {stats_dict['mean']:.3f}")
        print(f"  Mediana:        {stats_dict['median']:.3f}")
        print(f"  Desv. estándar: {stats_dict['std']:.3f}")
        print(f"  Mínimo:         {stats_dict['min']:.3f}")
        print(f"  Máximo:         {stats_dict['max']:.3f}")
        print(f"  Q1-Q3:          [{stats_dict['q25']:.3f}, {stats_dict['q75']:.3f}]")
        
        # Interpretación
        print("\nInterpretación:")
        if stats_dict['mean'] > 0.7:
            print("  - CORRELACIÓN ALTA (>0.7)")
            print("  → Las regiones tienden a variar simultáneamente")
            print("  → La redundancia multinube tiene VENTAJA LIMITADA")
        elif stats_dict['mean'] > 0.4:
            print("  - CORRELACIÓN MODERADA (0.4-0.7)")
            print("  → Existe cierta sincronización entre regiones")
            print("  → La redundancia multinube aporta VENTAJA PARCIAL")
        else:
            print("  - CORRELACIÓN BAJA (<0.4)")
            print("  → Las regiones varían de forma mayormente independiente")
            print("  → La redundancia multinube aporta VENTAJA CLARA")
    
    # Test de independencia
    print("\n" + "=" * 80)
    print("4. TEST DE INDEPENDENCIA ENTRE REGIONES")
    print("=" * 80)
    print("\nH0: Las regiones son independientes (correlación = 0)")
    print("H1: Existe correlación significativa entre regiones\n")
    
    pairs_df = test_independence(corr_pearson, len(pivot))
    
    # Contar pares significativos
    n_significant = (pairs_df['significant'] == 'Sí').sum()
    n_total = len(pairs_df)
    pct_significant = (n_significant / n_total) * 100
    
    print(f"Resultado:")
    print(f"  {n_significant}/{n_total} pares ({pct_significant:.1f}%) con correlación SIGNIFICATIVA")
    print(f"  {n_total - n_significant}/{n_total} pares ({100-pct_significant:.1f}%) SIN correlación significativa")
    
    if pct_significant > 80:
        print("\n  - La mayoría de regiones están correlacionadas")
        print("  → Rechazamos H0: Las regiones NO son independientes")
    elif pct_significant > 50:
        print("\n  - Aproximadamente la mitad de pares están correlacionados")
        print("  → Independencia PARCIAL entre regiones")
    else:
        print("\n  - La mayoría de regiones NO están correlacionadas")
        print("  → Aceptamos H0: Las regiones son mayormente independientes")
    
    # Guardar tabla de pares
    pairs_df.to_csv('data/results/2b_correlation_pairs.csv', index=False)
    print("\nGuardado: data/results/2b_correlation_pairs.csv")
    
    # Pares extremos
    print("\n" + "=" * 80)
    print("5. PARES DE REGIONES EXTREMOS")
    print("=" * 80)
    
    most_corr, least_corr = find_pairs_extremes(pairs_df)
    
    print("\nPares MÁS CORRELACIONADOS (varían juntas):")
    for idx, row in most_corr.iterrows():
        sig = "✓" if row['significant'] == 'Sí' else "✗"
        print(f"  {sig} {row['region1']:20s} ↔ {row['region2']:20s}  r={row['correlation']:.3f}  (p={row['p_value']:.4f})")
    
    print("\nPares MENOS CORRELACIONADOS (varían independientemente):")
    for idx, row in least_corr.iterrows():
        sig = "✓" if row['significant'] == 'Sí' else "✗"
        print(f"  {sig} {row['region1']:20s} ↔ {row['region2']:20s}  r={row['correlation']:.3f}  (p={row['p_value']:.4f})")
    
    # Visualizaciones
    print("\n" + "=" * 80)
    print("6. GENERANDO VISUALIZACIONES")
    print("=" * 80)
    print()
    
    plot_correlation_heatmap(corr_pearson, 
                            'Matriz de Correlación entre Regiones (Pearson)',
                            '2b_correlation_heatmap_pearson.png')
    
    plot_correlation_heatmap(corr_spearman,
                            'Matriz de Correlación entre Regiones (Spearman)',
                            '2b_correlation_heatmap_spearman.png')
    
    plot_correlation_distribution(correlations, stats_dict)
    plot_clustering_dendrogram(corr_pearson)
    plot_time_series_comparison(pivot)
    
    # Conclusiones
    print("\n" + "=" * 80)
    print("ANÁLISIS VERTICAL COMPLETADO")
    print("=" * 80)
    
    print("\nArchivos generados:")
    print("  - data/results/2b_correlation_pearson.csv")
    print("  - data/results/2b_correlation_spearman.csv")
    print("  - data/results/2b_correlation_pairs.csv")
    print("  - visualizations/results/2b_correlation_heatmap_pearson.png")
    print("  - visualizations/results/2b_correlation_heatmap_spearman.png")
    print("  - visualizations/results/2b_correlation_distribution.png")
    print("  - visualizations/results/2b_clustering_dendrogram.png")
    print("  - visualizations/results/2b_time_series_normalized.png")

if __name__ == "__main__":
    main()