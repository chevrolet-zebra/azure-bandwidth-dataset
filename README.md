# Azure Bandwidth Monitoring Dataset

## Descripción

Dataset de mediciones de ancho de banda entre datacenters de Microsoft Azure en Europa, recopilado como parte de un Trabajo de Fin de Grado sobre **resiliencia en entornos multinube**.

**Período de medición:** 2026-02-18 - 2026-03-18  
**Mediciones válidas:** 5,111  
**Frecuencia:** Cada hora  
**Regiones monitorizadas:** 8 datacenters Azure en Europa

---

## Objetivo del Estudio

Analizar si las variaciones de ancho de banda entre diferentes datacenters Azure ocurren de forma **independiente** o **correlacionada**, para evaluar la efectividad de estrategias multinube en términos de resiliencia.

### Pregunta de investigación

> ¿Cuando un datacenter experimenta degradación de rendimiento, los demás también lo hacen simultáneamente, o permanecen independientes?

---

## Regiones Monitorizadas

| Región | Ciudad | País | Mediciones |
|--------|--------|------|------------|
| France Central | París | Francia | 640 |
| UK South | Londres | Reino Unido | 640 |
| Germany West Central | Frankfurt | Alemania | 640 |
| Italy North | Milán | Italia | 640 |
| Spain Central | Madrid | España | 667 |
| Switzerland North | Zúrich | Suiza | 635 |
| Poland Central | Varsovia | Polonia | 640 |
| Sweden Central | Gävle | Suecia | 609 |

**Punto de medición:** VM en France Central (para garantizar mediciones dentro de la infraestructura Azure)

---

## Estructura del Repositorio
```
.
├── README.md                          # Este archivo
├── DATASET.md                         # Documentación detallada del dataset
├── LICENSE                            # Licencia de uso
├── data/
│   └── azure_bandwidth_dataset_2026.csv      # Dataset principal
├── scripts/
│   ├── collection/
│   │   └── collect_bandwidth_data.py         # Script de recolección
│   └── analysis/
│       ├── 1_descriptive_statistics.py       # Análisis descriptivo
│       ├── 2a_horizontal_analysis.py         # Análisis temporal
│       └── 2b_vertical_analysis.py           # Análisis de correlación
└── results/
   └── *.csv                          # Resultados de análisis
```

---

## Principales Hallazgos

### 1. Estadísticas Descriptivas

- **Velocidad media global:** 103.97 MB/s
- **Variabilidad:** CV = 20.6%
- **Datacenter más rápido:** France Central (130.13 MB/s)
- **Datacenter más lento:** Sweden Central (68.91 MB/s)

### 2. Patrones Temporales (Análisis Horizontal)

- **6/8 regiones** muestran patrones horarios significativos
- **7/8 regiones** muestran patrones semanales significativos
- **Fin de semana más rápido:** +2.46 MB/s en promedio (p<0.001)

### 3. Correlación entre Regiones (Análisis Vertical)

**Resultado principal:**
- **Correlación media:** 0.184 (BAJA)
- **Conclusión:** Las regiones varían de forma **mayormente independiente**
- **Implicación:** La estrategia multinube **SÍ aporta ventaja** para resiliencia

**Pares más correlacionados:**
- France Central ↔ Italy North (r=0.602)
- Italy North ↔ UK South (r=0.548)

**Regiones más independientes:**
- Sweden Central (correlaciones ~0.02-0.04)
- Poland Central

---

## Uso del Dataset

### Requisitos
```bash
python >= 3.8
pandas
numpy
scipy
matplotlib
seaborn
```

### Instalación
```bash
git clone https://github.com/chevrolet-zebra/azure-bandwidth-dataset
cd azure-bandwidth-dataset
pip install -r requirements.txt
```

### Cargar el dataset
```python
import pandas as pd

# Cargar datos
df = pd.read_csv('data/azure_bandwidth_dataset_2026.csv')
df['timestamp'] = pd.to_datetime(df['timestamp'])
df['speed_mbps'] = pd.to_numeric(
    df['upload_speed'].str.replace(' MB/S', ''),
    errors='coerce'
)

# Filtrar errores
df_clean = df[df['filename'] != 'ERROR']

print(f"Mediciones válidas: {len(df_clean)}")
```

### Ejecutar análisis
```bash
# Estadísticas descriptivas
python scripts/analysis/1_descriptive_statistics.py

# Análisis temporal
python scripts/analysis/2a_horizontal_analysis.py

# Análisis de correlación
python scripts/analysis/2b_vertical_analysis.py
```

---

## Metodología

### Herramienta de Medición

- **Plataforma:** [AzureSpeed](https://www.azurespeed.com) (Large File Upload Test)
- **Tamaño de archivo:** 100 MB
- **Block size:** 4 MB
- **Concurrencia:** 4 conexiones
- **Automatización:** Playwright (Python)

### Frecuencia de Medición

- **Cada hora** durante 28 días consecutivos
- Ejecución automática vía cron
- Registro de errores y fallos

Para más detalles, ver [docs/methodology.md](docs/methodology.md)

---

## Citación

Si utilizas este dataset en tu investigación, por favor cita:
```bibtex
@misc{azure_bandwidth_2026,
  title={Azure Bandwidth Monitoring Dataset: Multi-datacenter Performance Analysis},
  author={Jaime de Domingo},
  year={2026},
  publisher={GitHub},
  url={https://github.com/chevrolet-zebra/azure-bandwidth-dataset}
}
```

---

## Licencia

Este dataset se publica bajo licencia **Creative Commons Attribution 4.0 International (CC BY 4.0)**.

Eres libre de:
- Compartir — copiar y redistribuir el material
- Adaptar — remezclar, transformar y construir sobre el material

Bajo los siguientes términos:
- Atribución — Debes dar crédito apropiado

---

## Autor

**Jaime de Domingo Miralles**  
Trabajo de Fin de Grado - Universidad Autónoma de Madrid  
Tutor: José Luis García Dorado

Contacto: jaime.dedomingo@estudiante.uam.es  
LinkedIn: https://www.linkedin.com/in/jaime-de-domingo-miralles-ab77aa351/

---

## Estadísticas del Repositorio

![Dataset](https://img.shields.io/badge/measurements-5111-blue)
![Duration](https://img.shields.io/badge/duration-28_days-green)
![Regions](https://img.shields.io/badge/regions-8-orange)
![License](https://img.shields.io/badge/license-CC_BY_4.0-yellow)

**Última actualización:** 2026-05-04
