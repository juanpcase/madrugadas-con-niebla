# Madrugadas con niebla: cuándo y dónde proteger la operación de El Dorado

Análisis de 9,5 años de reportes meteorológicos, operaciones aéreas y pasajeros de **10 aeropuertos de Colombia** para responder una pregunta de negocio: ¿en qué meses y horas la niebla pone en riesgo la operación del aeropuerto El Dorado, y qué se debe hacer al respecto?

**Python · pandas · SciPy · matplotlib · Power BI · DAX**

![Vista principal del dashboard](figures/dashboard/D1_vista_principal.jpg)

> **In short:** end-to-end data project on low-visibility risk at Bogotá's El Dorado airport. It integrates about 738,000 weather reports with flight, passenger and ENSO data for 10 Colombian airports, and ends in a Power BI dashboard with three recommended actions.

## El problema

Cuando la visibilidad baja de 1 milla o el techo de nubes de 500 pies (condición **LIFR**), un aeropuerto pierde capacidad y aumentan las demoras y los desvíos. Si no se sabe cuándo se concentra ese riesgo, la respuesta llega tarde.

El caso se plantea para *Altiplano Aeroportuario S.A.S.*, una **empresa ficticia**. Los datos son reales y públicos.

## Hallazgos

| Pregunta | Respuesta |
|---|---|
| ¿Cuándo supera El Dorado su nivel normal de LIFR? | De octubre a enero, en la madrugada. El pico es noviembre a las 6 a. m.: **8,5 %** de las horas, frente a una línea base de **0,55 %** |
| ¿Cuánta operación queda expuesta? | Unas **1.930 operaciones** y **186.000 pasajeros** al año |
| ¿Dónde coinciden riesgo y volumen? | Solo en **Rionegro**, el único aeropuerto por encima del promedio de la red en ambos |
| ¿El índice ONI de 1 a 3 meses antes anticipa la niebla? | **No**: las correlaciones de Spearman están entre −0,08 y 0, todas dentro de la banda de azar |
| ¿Cambia la niebla con El Niño o La Niña? | En la temporada seca de El Dorado pasa de 2,6 % (neutral) a **4,8 %** con La Niña (Kruskal-Wallis, p = 0,014) |

![Heatmap de LIFR por mes y hora](figures/G1_focal_heatmap_SKBO.png)

## Recomendaciones

1. **Plan estacional de baja visibilidad** en El Dorado, de octubre a enero, de 4 a 9 a. m.
2. **Protocolo «alerta La Niña»** para extender el plan a la temporada seca.
3. **Prioridad a Rionegro y El Dorado** en alertas a pasajeros e inversión: suman el 74 % de los pasajeros expuestos de la red.

## Datos

| Fuente | Contenido | Período |
|---|---|---|
| [Iowa Environmental Mesonet](https://mesonet.agron.iastate.edu/) | Reportes METAR de 10 aeropuertos (737.762) | 2017–2026 |
| [Aerocivil, datos.gov.co](https://www.datos.gov.co/resource/jh8x-n6h6) | Operaciones aéreas mensuales | 2017–2026 |
| [Aerocivil, datos.gov.co](https://www.datos.gov.co/resource/gb6w-ynu4) | Pasajeros por origen y destino | 2020–2026 |
| [NOAA CPC](https://www.cpc.ncep.noaa.gov/) | Índice Oceánico El Niño (ONI) | 1950–2026 |

## Cómo se hizo

1. **Extracción:** descarga de las fuentes públicas con registro de URL y fecha.
2. **Calidad:** exclusión de reportes automáticos, conversión de UTC a hora local y una fila por hora con la condición más severa.
3. **Integración:** uniones `left` con validación de cardinalidad. Resultado: 1.150 filas (10 aeropuertos × 115 meses) sin llaves duplicadas.
4. **Análisis:** línea base, exposición, rezagos, anomalía estacional y pruebas no paramétricas.
5. **Modelo y dashboard:** dos tablas de hechos con dimensiones compartidas, 30 medidas DAX y tres páginas en Power BI.

![Modelo de datos](figures/modelo_de_datos.png)

<details>
<summary><b>Ver las otras páginas del dashboard</b></summary>

![Red nacional](figures/dashboard/D2_red_nacional.jpg)
![Clima y ENSO](figures/dashboard/D3_clima_enso.jpg)

</details>

## Estructura

```
notebooks/   Descarga, transformación e integración, gráficas y modelo de datos
data/clean/  Dataset analítico, tablas del modelo y diccionario de datos
data/raw/    ONI y registro de descargas (los demás crudos se descargan)
figures/     Gráficas, evidencias y capturas del dashboard
bi/          Dashboard (.pbix), proyecto .pbip, medidas DAX y branding
```

## Cómo reproducirlo

Para explorar el dashboard basta con abrir `bi/AE4_dashboard_altiplano_v3.pbix` en Power BI Desktop: ya trae los datos.

Para rehacer el análisis (probado con Python 3.14):

```bash
pip install -r requirements.txt
python notebooks/00_descargar_fuentes.py
```

Después, ejecutar en orden los notebooks 01, 02 y 03 desde la carpeta `notebooks/`. Los datos crudos ocupan cerca de 290 MB y no están en el repositorio. Las fuentes se actualizan, así que una descarga nueva puede cambiar algunas cifras.

Para actualizar los datos en Power BI hay que cambiar el parámetro `RutaDatos` por la ruta local de `data/clean`.

## Limitaciones

- La exposición es **potencial**: los datos públicos no incluyen demoras ni desvíos reales.
- Se supone que los vuelos se reparten por igual en el día, lo que sobreestima la exposición de madrugada.
- Los pasajeros solo están disponibles desde 2020.
- La exposición excluye marzo de 2020 a diciembre de 2021 por la pandemia.
- La relación con La Niña es una asociación con pocos meses por grupo (15 a 28), no una prueba de causalidad. Con una corrección por las cuatro pruebas hechas, quedaría en el límite de la significancia.

## Autores

**Juan Pablo Cañas Sepúlveda** ([@juanpcase](https://github.com/juanpcase)) y **Owen David Pérez Sánchez**

Proyecto final de Visualización de Datos, Ingeniería en Ciencia de Datos, ITM (Medellín, 2026).
