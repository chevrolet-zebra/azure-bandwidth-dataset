# Documentación del Dataset

## Estructura de Datos

### Archivo: `azure_bandwidth_dataset_2026.csv`

**Formato:** CSV (UTF-8)  
**Separador:** Coma (`,`)  
**Tamaño aproximado:** 500 KB

### Columnas

| Columna | Tipo | Descripción | Ejemplo |
|---------|------|-------------|---------|
| `timestamp` | datetime | Fecha y hora de finalización del test (ISO 8601) | `2026-02-18T12:34:28.397116` |
| `filename` | string | Nombre del archivo de prueba o "ERROR" si falló | `test100mb.bin` |
| `region` | string | Identificador de la región Azure destino | `francecentral` |
| `block_size` | string | Tamaño de bloque usado en la transferencia | `4096 KB` |
| `concurrency` | string | Nivel de paralelización | `4` |
| `file_size_mb` | float | Tamaño del archivo transferido en MB | `100.0` |
| `upload_time` | string | Tiempo total de transferencia | `1.04 S` |
| `upload_speed` | string | **Velocidad medida (variable principal)** | `96.34 MB/S` |

### Notas Importantes

1. **Filas con ERROR:** Representan intentos fallidos de medición (timeouts, errores de red). Estos deben filtrarse para análisis.

2. **Conversión de velocidad:** La columna `upload_speed` está en formato string. Convertir a numérico:
```python
   df['speed_mbps'] = pd.to_numeric(
       df['upload_speed'].str.replace(' MB/S', ''),
       errors='coerce'
   )
```

3. **Timestamp:** En UTC. Convertir a datetime:
```python
   df['timestamp'] = pd.to_datetime(df['timestamp'])
```

---

## Metodología de Recolección

### Configuración

- **Origen:** VM Standard_B2ats_v2 en France Central
- **Destinos:** 8 datacenters Azure en Europa
- **Test:** Large File Upload (100 MB)
- **Protocolo:** HTTPS a Azure Blob Storage
- **Frecuencia:** Cada hora en punto (cron: `0 * * * *`)

### Parámetros del Test

- **Archivo:** 100 MB de datos (generado en memoria)
- **Block size:** 4 MB
- **Concurrencia:** 4 conexiones paralelas
- **Timeout:** 3 minutos por test

### Automatización

Script Python con Playwright para:
1. Navegar a AzureSpeed.com
2. Seleccionar región destino
3. Ejecutar test de subida
4. Extraer resultados de la interfaz web
5. Guardar en CSV con timestamp

---

## Calidad de los Datos

### Tasa de Éxito

- **Mediciones totales:** 5,331
- **Mediciones válidas:** 5,111 (95.9%)
- **Errores:** 220 (4.1%)

### Causas de Errores

- Timeouts de red (la mayoría)
- Problemas temporales de AzureSpeed.com
- Cambios en la interfaz web

### Cobertura Temporal

- **Sin gaps largos:** Máximo 2-3 horas consecutivas sin datos
- **Distribución uniforme:** ~24 mediciones/día por región
- **Todos los días de la semana** representados

---

## Casos de Uso

### Para Investigadores

- **Análisis de rendimiento cloud:** Benchmarking de datacenters
- **Estudios de correlación espacial:** Geografía vs rendimiento
- **Patrones temporales:** Variaciones por hora/día
- **Modelado predictivo:** Machine learning sobre series temporales

### Para Ingenieros

- **Diseño de arquitecturas multinube:** Selección de regiones
- **Estrategias de failover:** Identificar pares independientes
- **Optimización de CDN:** Patrones de tráfico
- **Monitoreo de SLA:** Variabilidad esperada

### Para Docencia

- **Análisis estadístico:** Datasets reales para prácticas
- **Visualización de datos:** Series temporales complejas
- **Infraestructura cloud:** Conceptos de multinube
- **Metodología científica:** Reproducibilidad

---

## Limitaciones

1. **Punto único de medición:** Solo desde France Central
2. **Proveedor único:** Solo Azure (no AWS, GCP)
3. **Período limitado:** 28 días (no captura estacionalidad anual)
4. **Protocolo único:** Solo upload HTTPS, no latencia ICMP
5. **Horario:** Solo 1 medición/hora (no sub-horaria)

---

## Extensiones Futuras

Posibles mejoras del dataset:
- Múltiples puntos de origen
- Más proveedores cloud (AWS, GCP)
- Mayor frecuencia (cada 15 min)
- Métricas adicionales (latencia, jitter)
- Período más largo (1 año)

---

## Contacto y Contribuciones

¿Encontraste un error? ¿Tienes sugerencias?

- **Issues:** [GitHub Issues](https://github.com/chevrolet-zebra/azure-bandwidth-dataset/issues)
- **Email:** jaime.dedomingo@estudiante.uam.es

---

**Versión del dataset:** 1.0  
**Última actualización:** 2026-05-04