# Efecto Leidenfrost en nitrógeno líquido

**[English version](README.md)**

Estudio experimental de cómo se enfría un cilindro macizo de cobre sumergido en nitrógeno líquido (77 K). Medimos la temperatura del cilindro con una termocupla y, a partir de cómo cambia en el tiempo, calculamos el flujo de calor. Con eso reconstruimos la **curva de ebullición** e identificamos los regímenes de transferencia de calor, entre ellos el **régimen de Leidenfrost**: una película de vapor aislante que frena el enfriamiento. Después estudiamos cómo cambia el proceso al cubrir la superficie con film plástico.

> Proyecto de *Laboratorio 4*, Licenciatura en Ciencias Físicas, Universidad de Buenos Aires (FCEN), septiembre de 2024.
> Trabajo en equipo de dos estudiantes; participé en todas las etapas: montaje, mediciones, análisis e informe.
> Este repositorio (2026) reorganiza y amplía el trabajo original. Ver [Qué hay de nuevo en este repositorio](#qué-hay-de-nuevo-en-este-repositorio).

![Curvas de ebullición medidas para la superficie natural y las recubiertas](figures/measured_boiling_curves.png)

## En pocas palabras

- **El fenómeno:** cuando se sumerge una pieza de metal a temperatura ambiente en nitrógeno líquido (−196 °C), al principio se enfría sorprendentemente lento. Alrededor se forma una capa de gas de nitrógeno que funciona como una manta aislante. Es el *efecto Leidenfrost*, lo mismo que hace que una gota de agua "patine" sobre una sartén muy caliente.
- **Qué hicimos:** armamos un montaje para registrar la temperatura de un cilindro de cobre mientras se enfriaba desde temperatura ambiente hasta −196 °C, repetimos la medición 10 veces y convertimos los datos en un mapa de qué tan rápido sale el calor del metal a cada temperatura.
- **Resultado principal:** envolver el metal en film plástico hizo que perdiera calor **hasta 5 veces más rápido** durante la mayor parte del enfriamiento, porque el plástico impide que se forme la manta de gas.
- **Qué agregué en 2026:** un modelo computacional del proceso que coincide con las mediciones, explica una falla en cómo se procesaron los datos originales y tiene tests y documentación.
- **Habilidades que muestra:** medición experimental, análisis de datos en Python, modelado y simulación, revisión crítica de resultados, trabajo en equipo, redacción técnica.

## Resultados principales

- **Regímenes de ebullición identificados** (ebullición en película, de transición y nucleada, convección natural) en la curva de ebullición del cobre en nitrógeno líquido, promediando **8 corridas**.
- **Punto de Leidenfrost** (mínimo del flujo de calor, donde colapsa la película de vapor) en **ΔT ≈ 39 K**, con q ≈ 3 × 10³ W/m². **Máximo del flujo de calor** en **ΔT ≈ 21 K**, con q ≈ 1,1 × 10⁴ W/m². Son valores leídos de la curva promedio.
- **Un recubrimiento plástico delgado acelera el enfriamiento.** Entre ΔT = 30 y 100 K, el flujo de calor con recubrimiento es **2 a 6 veces mayor** que con la superficie natural: el recubrimiento impide que se forme una película de vapor estable.
- **La radiación es despreciable** en este experimento. Incluso un cuerpo negro ideal a 300 K emitiría como mucho ~460 W/m², alrededor del 3 % del flujo medido al comienzo del enfriamiento.
- **Un modelo físico armado con correlaciones de la literatura** (agregado en 2026) reproduce la ebullición en película dentro de un factor ~1,5, sin parámetros ajustados. Muestra que suavizar los datos antes de derivar puede bajar varias veces el máximo medido del flujo de calor. También explica el efecto del recubrimiento como una superficie mojada detrás de una resistencia térmica (R ≈ 2 × 10⁻³ m²K/W con una capa, ajuste dentro del ~20 %).

## Por qué importa

Cada vez que una pieza caliente entra en contacto con un líquido mucho más frío, puede formarse una película de vapor que la aísla. Pasa al llenar tanques y líneas criogénicas (GNL, oxígeno y nitrógeno líquidos), en el enfriamiento previo de motores de cohete y en el templado de piezas metálicas en tratamientos térmicos. Saber cuándo se forma esa película y cómo romperla es clave para diseñar estos procesos.

## Montaje experimental

![Esquema del montaje](figures/setup_diagram.png)

- **Muestra:** cilindro macizo de cobre, área superficial total A = (0,038 ± 0,001) m², colgado de un hilo y sumergido en nitrógeno líquido.
- **Termometría:** termocupla tipo K fijada al cilindro, con la junta de referencia en un baño de agua con hielo a 273 K.
- **Adquisición:** multímetro digital Agilent que registra en una PC el voltaje de la termocupla (mV) en función del tiempo, durante 180 s por corrida.
- **Corridas:** 8 con la superficie de cobre natural, 1 con una capa de film plástico y 1 con tres capas.

## Método

1. Voltaje de la termocupla → temperatura, con el polinomio de calibración de la termocupla tipo K.
2. Suavizado de T(t) con un filtro de promedio móvil, para que la derivada numérica dT/dt no quede dominada por el ruido.
3. Flujo de calor por unidad de área, suponiendo que el cilindro tiene temperatura uniforme (modelo de capacidad concentrada):

$$\frac{\dot Q}{A} = -\frac{n\,C_p(T)}{A}\,\frac{dT}{dt}$$

4. Capacidad calorífica del cobre con un modelo de Einstein cuya temperatura de Einstein depende de T, ajustado a datos experimentales del cobre entre 77 y 300 K:

$$C_p \simeq 3R\left(\frac{\Theta_E}{T}\right)^2\frac{e^{\Theta_E/T}}{\left(e^{\Theta_E/T}-1\right)^2},\qquad \Theta_E = a\,\Theta_D + bT + c$$

con Θ_D = 315 K, a = 0,77, b = 0,26 y c = 9,17 K.

5. Promedio de las 8 corridas, graficado en escala log–log en función de ΔT = T − T_sat (T_sat = 77 K).

Todo el análisis se hizo en Python (NumPy, SciPy, Matplotlib) en Google Colab.

## Resultados

### Curva de enfriamiento de una corrida

![Temperatura y su derivada en función del tiempo](figures/temperature_and_derivative.png)

Mientras está cubierto por la película de vapor, el cilindro se enfría lento (unos −0,7 K/s). Cuando la película colapsa, la velocidad de enfriamiento salta a unos −4 K/s. En esta corrida el colapso ocurre en ΔT ≈ 90 K, más arriba que en la curva promedio (≈ 39 K), lo que muestra cuánto varían las corridas entre sí.

### Curva de ebullición y regímenes

![Flujo de calor vs ΔT: corridas individuales y promedio con los regímenes sombreados](figures/heat_flux_stages.png)

Siguiendo el enfriamiento (de derecha a izquierda en el gráfico):

| Régimen | ΔT aprox. | Qué pasa |
|---|---|---|
| Ebullición en película | ≳ 40 K | Una película de vapor continua rodea al cilindro y lo aísla. El flujo de calor baja lentamente a medida que se enfría. |
| Punto de Leidenfrost | ≈ 39 K | Mínimo del flujo de calor; la película de vapor se vuelve inestable. |
| Ebullición de transición | 21–39 K | La película se rompe y el líquido empieza a tocar la superficie; el flujo de calor sube rápido. |
| Máximo del flujo de calor | ≈ 21 K | Máxima extracción de calor. |
| Ebullición nucleada | unos pocos K – 21 K | Se forman burbujas en la superficie; el flujo de calor baja a medida que baja ΔT. |
| Convección natural | ≲ unos pocos K | Sin burbujas; el cilindro se acerca a la temperatura del baño. |

### Efecto de la superficie

![Flujo de calor vs ΔT para las tres condiciones de superficie (figura original)](figures/surface_film_comparison.png)

Con una capa de film (azul) desaparece el mínimo de la superficie natural. El flujo de calor entre 30 y 100 K es 5 a 6 veces mayor y el máximo se corre a ΔT ≈ 65 K. Con tres capas (rojo) el efecto es más débil (unas 2 veces), pero en el mismo sentido. Por debajo de ΔT ≈ 15 K, la superficie natural transfiere más calor.

La interpretación: el plástico conduce mal el calor, así que su superficie exterior está mucho más fría que el cobre. Esa superficie más fría no puede sostener la película de vapor, entonces el líquido la moja antes y la ebullición se vuelve eficiente cuando el cobre todavía está caliente.

## Simulación: modelo vs. mediciones

El notebook [`notebooks/simulation.ipynb`](notebooks/simulation.ipynb) arma la curva de ebullición del nitrógeno líquido con correlaciones estándar: Rohsenow (ebullición nucleada), Zuber (máximo y mínimo del flujo de calor), Bromley (ebullición en película) y radiación. Las propiedades del nitrógeno salen de CoolProp. El modelo está en [`src/cooling_model.py`](src/cooling_model.py) y tiene tests en [`tests/`](tests/). El notebook y las figuras nuevas están en inglés.

**Curva de ebullición.** En la ebullición en película (ΔT ≳ 100 K), modelo y medición coinciden dentro de un factor ~1,5, sin parámetros ajustados. A ΔT más bajos no coinciden: el máximo medido del flujo de calor es unas 15 veces menor que el predicho, 1,6 × 10⁵ W/m².

![Curva de ebullición: correlaciones vs. medición](figures/model_vs_measured_boiling_curve.png)

**Curva de enfriamiento.** Integrando el enfriamiento del cilindro, el modelo reproduce la parte de ebullición en película de una corrida medida (los dos llegan a 200 K en ≈ 70 s y a 170 K en ≈ 100–110 s). La masa térmica por unidad de área, que el informe no da, se infirió de los datos.

![Curva de enfriamiento: modelo vs. una corrida medida](figures/model_vs_measured_cooling.png)

**Por qué el máximo medido es tan bajo.** Si se aplica el análisis original (suavizado con promedio móvil y después derivada) a la curva de enfriamiento *simulada*, se ve el efecto. Una ventana de 10 s baja unas 4 veces el máximo recuperado y lo corre de ΔT ≈ 9 K a ≈ 35 K. El suavizado explica una parte de la diferencia. El tiempo de respuesta de la termocupla y los gradientes de temperatura dentro del cilindro probablemente explican el resto, pero no se cuantificaron. Lección práctica: para captar eventos rápidos, medir con alta frecuencia y usar una ventana de suavizado más corta que el evento.

![Efecto del suavizado sobre el flujo de calor recuperado](figures/smoothing_effect.png)

**Por qué el recubrimiento acelera el enfriamiento.** Si la superficie recubierta se mantiene mojada y el recubrimiento funciona como una resistencia térmica en serie, una sola resistencia ajustada (R ≈ 2,1 × 10⁻³ m²K/W) reproduce la curva de una capa entre ΔT ≈ 1 y 55 K, dentro del ~20 %. Ese valor es mucho mayor que el del film plástico solo, lo que sugiere que domina el gas atrapado entre el film y el cobre. Es una interpretación, no una medición. El modelo no describe la vuelta a la ebullición en película por encima de ≈ 65 K.

![Superficies recubiertas: modelo con una resistencia térmica en serie](figures/coating_model.png)

## Qué hay de nuevo en este repositorio

Los datos crudos originales no se conservaron. Para este repositorio:

- **Digitalicé** las curvas de las figuras del informe ([`tools/digitize.py`](tools/digitize.py)) y las guardé en [`data/digitized/`](data/digitized/). Cada archivo indica que proviene de una figura; la precisión está limitada por la imagen.
- **Revisé la física** con esos datos y corregí dos interpretaciones del informe original:
  - El informe atribuía la etapa de ΔT alto a la **radiación**. Una estimación de cuerpo negro muestra que la radiación es como mucho ~3 % del flujo medido, así que esa etapa forma parte de la ebullición en película.
  - El informe concluía que el recubrimiento **disminuía** el flujo de calor. Su propia figura muestra lo contrario en el rango de Leidenfrost: el recubrimiento lo aumenta entre 2 y 6 veces.
  - Las temperaturas de cada etapa ahora salen de la curva promedio (punto de Leidenfrost ≈ 39 K) y no de los valores del texto original.
- **Armé una simulación** de la curva de ebullición y del enfriamiento, la comparé con las mediciones y la usé para explicar el máximo bajo y el efecto del recubrimiento (ver [Simulación](#simulación-modelo-vs-mediciones)).
- **Rehice las figuras principales en inglés** a partir de los datos digitalizados.
- **Revisé el informe** con estas correcciones: [`report/informe.pdf`](report/informe.pdf) (con resumen en inglés).

## Habilidades que demuestra

- **Trabajo experimental:** manejo de líquidos criogénicos, termometría con termocupla y junta de referencia, adquisición de datos, repetición de corridas para promediar la variabilidad.
- **Análisis de datos:** suavizado y derivación numérica de señales ruidosas, modelado físico (capacidad calorífica de Einstein), análisis en escala log–log, promedio entre corridas, recuperación de datos digitalizando figuras.
- **Modelado y simulación:** armar un modelo con correlaciones de ingeniería, integrar ecuaciones diferenciales (SciPy), ajustar un parámetro, validar contra datos y usar el modelo para diagnosticar un artefacto de la medición.
- **Buenas prácticas de software:** módulo de Python reutilizable, tests unitarios (pytest), notebook reproducible, control de versiones.
- **Diseño experimental:** cambiar una sola variable por vez (la condición de la superficie) para poner a prueba una hipótesis.
- **Revisión crítica:** volver sobre mis propias conclusiones, contrastarlas con los datos y corregirlas de forma explícita.
- **Comunicación y trabajo en equipo:** proyecto de dos personas, informe técnico en LaTeX, documentación para un público no especializado.

## Estructura del repositorio

```
├── README.md / README.es.md
├── report/        informe revisado (LaTeX + PDF, en español con resumen en inglés)
├── figures/       figuras nuevas (en inglés) y figuras del informe original (en español)
├── data/digitized curvas extraídas de las figuras (CSV)
├── tools/         digitize.py, el script de extracción
├── src/           cooling_model.py: curva de ebullición y simulación del enfriamiento
├── notebooks/     simulation.ipynb: modelo vs. mediciones
└── tests/         tests unitarios (python -m pytest)
```

## Limitaciones

- No hay datos crudos; todos los números de este repositorio salen de curvas digitalizadas de las figuras.
- El área del cilindro es la informada en 2024; no se pudieron volver a medir sus dimensiones.
- El modelo de capacidad concentrada supone temperatura uniforme dentro del cilindro. Es razonable para el cobre, pero menos preciso durante el enfriamiento más rápido.
- Los valores del flujo de calor dependen del suavizado aplicado antes de derivar (se cuantifica en la simulación).
- Parámetros del modelo que no se midieron: diámetro del cilindro (se exploró entre 1 y 4 cm), constante de Rohsenow C_sf = 0,013 y emisividad 0,1.

## Referencias

1. F. L. Curzon, *The Leidenfrost phenomenon*, Am. J. Phys. **46**, 825 (1978).
2. T. W. Listerman, T. A. Boshinski y L. F. Knese, *Cooling by immersion in liquid nitrogen*, Am. J. Phys. **54**, 554 (1986).
3. M. W. Zemansky y R. H. Dittman, *Heat and Thermodynamics*, 6.ª ed., McGraw-Hill (1981).
4. F. P. Incropera, D. P. DeWitt, T. L. Bergman y A. S. Lavine, *Fundamentals of Heat and Mass Transfer*, Wiley, cap. 10 (correlaciones de ebullición).
5. I. H. Bell, J. Wronski, S. Quoilin y V. Lemort, *Pure and pseudo-pure fluid thermophysical property evaluation and the open-source thermophysical property library CoolProp*, Ind. Eng. Chem. Res. **53**, 2498 (2014).

## Autor y licencia

Santino Viviani · [LinkedIn](https://www.linkedin.com/in/santino-viviani-33233a379/) · [GitHub](https://github.com/santinoviviani)

La reorganización del código y la documentación de este repositorio se prepararon con ayuda de un asistente de IA (Claude) y fueron revisadas por mí.

Código: licencia MIT. Textos y figuras: CC BY 4.0.
