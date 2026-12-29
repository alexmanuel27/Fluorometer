# Geometría óptica y pendiente de fluorescencia a 680 nm

Búsqueda dirigida del 25 de noviembre de 2026 sobre fluorómetros de clorofila con excitación azul, detección lateral y en el eje de la fuente, rechazo de luz de excitación y efecto de filtro interno. Se priorizaron estudios de instrumentación y trabajos experimentales de espectroscopía.

La detección a 90° tiene un precedente directo en fluorómetros de clorofila con longitudes de onda similares a las del prototipo. La literatura identifica dos mecanismos que pueden modificar la pendiente medida al cambiar la geometría. Uno es el fondo óptico que llega al detector y que la muestra puede atenuar. El otro es la fracción de fluorescencia que el montaje recoge después de atravesar la muestra. Los trabajos consultados no reproducen la comparación 90°/180° con el mismo LED, sensor y serie de extracto, así que el factor 1,81 es un resultado de este prototipo.

## Referencias para la discusión

| Fuente | Hallazgo aplicable |
|---|---|
| [Marcelli et al., 2014, *Sensors*, §3.2 y Figs. 3–4](https://doi.org/10.3390/s141223348) | Fluorómetro de clorofila con LED de 430–470 nm, detector ortogonal y filtro de emisión para el pico de 682–685 nm. Los autores emplean 90° para reducir la luz de excitación dispersada que alcanza al detector. |
| [Leeuw, Boss y Wright, 2013, *Sensors*, §2 y Figs. 1–2](https://doi.org/10.3390/s130607872) | Prototipo con LED de 425 nm, ejes aproximadamente a 90° y filtro rojo que resguarda el fotodiodo de la excitación. Ensayaron por separado extracto de espinaca, células vivas y controles de turbidez con bentonita. |
| [Friedrichs et al., 2017, *Sensors*, §2 y Fig. 1b](https://doi.org/10.3390/s17040678) | SmartFluo combina una cubeta, una cámara de teléfono y excitación LED a 90° respecto a la detección, con filtros para reducir interferencias por dispersión. |
| [DeRose, NISTIR 7457, Fig. 2 y §3.2](https://www.nist.gov/publications/recommendations-and-guidelines-standardization-fluorescence-spectroscopy) | Distingue la medida lateral 0°/90°, la detección por reflexión frontal y la medida en transmisión 0°/180°. El 180° del prototipo corresponde a la última, con la fuente y el detector en lados opuestos. |
| [Kubista et al., 1994, *Analyst*, Fig. 1 y ecuaciones 1–2](https://doi.org/10.1039/AN9941900417) | El efecto de filtro interno depende de la absorción de la excitación, la reabsorción de la emisión y los recorridos ópticos. Su magnitud depende del montaje y de las absorbancias medidas. |
| [Li et al., 2025, *Measurement*](https://doi.org/10.1016/j.measurement.2025.118467) | Su modelo experimental de filtro interno incorpora el ángulo de salida de los fotones dentro del campo de detección. Sirve para justificar la importancia de los recorridos, sin aportar un cociente de pendientes 90°/180° para clorofila. |
| [Heusinkveld et al., 2023, *Atmospheric Measurement Techniques*, §3.1 y Figs. 5–7](https://doi.org/10.5194/amt-16-3767-2023) | Caracterizaron la respuesta fuera de banda del AS7265x, con ensayos específicos de interferencia infrarroja. Para este prototipo, el rechazo de 430 nm en el canal de 680 nm es una propiedad que habría que verificar en el montaje. |

## Interpretación de las pendientes medidas

La señal registrada puede representarse como la suma de la fluorescencia recogida y un fondo que depende de la muestra. Si el fondo disminuye al añadir extracto, su contribución a la pendiente es negativa y compensa parte del incremento asociado a la fluorescencia. Restar un blanco fijo a las 20 muestras desplaza las lecturas por igual y deja intacta la pendiente de un ajuste con intercepto libre. La detección lateral a 90° reduce el acoplamiento con el haz directo. El volumen iluminado que ve el sensor y el recorrido de los fotones azules y rojos pueden seguir siendo distintos entre montajes. [Marcelli et al., 2014](https://doi.org/10.3390/s141223348) · [Kubista et al., 1994](https://doi.org/10.1039/AN9941900417)

En los extractos, el ajuste de intensidad original frente a concentración en 0,15–3,00 µg/mL dio **38,25 u. a./(µg/mL) a 90° y 21,09 a 180°**, con 20 medias por geometría e intercepto libre. En un ensayo separado con etanol y caolín sin clorofila, el canal de 680 nm a 180° bajó de 45,20 a 6,00 y 3,18 u. a., mientras a 90° quedó entre 1,76 y 2,12 u. a. El control establece que el fondo del canal rojo en el montaje axial es sensible a la composición de la muestra. Una disminución del fondo con el extracto es una hipótesis compatible con la pendiente menor. Su contribución específica y la eficiencia de colección de ambos montajes quedan por separar. [Intensidades originales](20_muestras_raw_680.csv) · [Ensayo con caolín](../kaolin/resultados/informe.md)

Un filtro delante del detector con rechazo comprobado a 430 nm y transmisión conocida a 680 nm permitiría contrastar ambas hipótesis. Si la diferencia de pendientes se reduce después de tener en cuenta la transmisión del filtro en rojo, el resultado apoyaría un papel de la luz azul parásita. Si persiste, la geometría de colección y el filtro interno se pueden investigar con las absorbancias a 430 y 680 nm y los recorridos ópticos del montaje.

El [protocolo de validación física](protocolo_hipotesis_pendiente.md) cuantifica el fondo necesario a 180° bajo el supuesto de igual fluorescencia recogida y propone tres ensayos emparejados para distinguir estos mecanismos.

## Texto para la discusión del artículo

> Across the same 20 extract concentrations (0.15–3.00 µg mL⁻¹), the slope of the raw 680 nm signal at 90° was 1.81 times that measured at 180°. Orthogonal detection is commonly used in chlorophyll fluorometers to reduce excitation light reaching the detector, as illustrated by Leeuw et al. (2013) and Marcelli et al. (2014). The response of the ethanol–kaolin controls indicates that the optical background at 180° was sensitive to sample composition. A concentration-dependent background could therefore contribute to the lower observed slope, alongside differences in fluorescence collection and inner-filter effects (Kubista et al., 1994).
