# Efecto Leidenfrost en nitrógeno líquido

[English version](README.md)

Si se sumerge una pieza de cobre a temperatura ambiente en nitrógeno líquido, al principio se enfría sorprendentemente lento. El nitrógeno que toca el metal hierve de inmediato y lo envuelve en una capa delgada de gas que lo aísla, lo mismo que hace que una gota de agua "patine" sobre una sartén muy caliente. Eso es el efecto Leidenfrost.

En este proyecto de laboratorio medimos cómo se enfría un cilindro de cobre en nitrógeno líquido, pasamos de la curva de temperatura a una curva de flujo de calor e identificamos las distintas formas en que el calor sale del metal durante el proceso. También probamos envolver el cobre en film plástico, que, en contra de lo que uno esperaría, hizo que se enfriara más rápido.

El experimento fue parte de *Laboratorio 4* (Licenciatura en Ciencias Físicas, Universidad de Buenos Aires) en septiembre de 2024, y lo hice junto con mi compañero de laboratorio Lucas Virzi; trabajamos los dos en todas las etapas. En 2026 lo retomé: recuperé los datos a partir de las figuras del informe, corregí dos de nuestras conclusiones y agregué un modelo numérico ([ver más abajo](#revisión-del-proyecto-en-2026)).

![Curvas de ebullición medidas para el cobre natural y recubierto](figures/measured_boiling_curves.png)

## Montaje

![Esquema del montaje](figures/setup_diagram.png)

Un cilindro macizo de cobre, de área superficial $A = (0.038 \pm 0.001)\ \mathrm{m^2}$, cuelga de un hilo y se sumerge en nitrógeno líquido, que hierve a $T_{sat} = 77\ \mathrm{K}$. Una termocupla tipo K va fijada al cilindro, con la junta de referencia en agua con hielo, y un multímetro digital registra su voltaje durante 180 s. Hicimos ocho corridas con la superficie natural, una con una capa de film plástico y otra con tres capas.

## De la temperatura al flujo de calor

El voltaje de la termocupla se pasa a temperatura con el polinomio de calibración tipo K, se suaviza con un promedio móvil y se deriva. El cobre conduce tan bien el calor que se puede suponer que todo el cilindro está a la misma temperatura, y entonces el flujo de calor a través de su superficie es

$$\frac{\dot Q}{A} = -\frac{n\ C_p(T)}{A}\frac{dT}{dt}$$

donde $n$ es la cantidad de moles de cobre y $C_p(T)$ su capacidad calorífica molar. Para $C_p$ usamos un modelo de Einstein cuya temperatura característica $\Theta_E$ crece con $T$:

$$C_p \simeq 3R\left(\frac{\Theta_E}{T}\right)^2\frac{e^{\Theta_E/T}}{\left(e^{\Theta_E/T}-1\right)^2}, \qquad \Theta_E = a\ \Theta_D + b\ T + c$$

con $\Theta_D = 315\ \mathrm{K}$, $a = 0.77$, $b = 0.26$ y $c = 9.17\ \mathrm{K}$. Todo el análisis se hizo en Python, en Google Colab.

## Resultados

![Temperatura y su derivada en función del tiempo para una corrida](figures/temperature_and_derivative.png)

En una corrida, el cilindro se enfría a unos $0.7\ \mathrm{K/s}$ mientras lo rodea la capa de gas y a unos $4\ \mathrm{K/s}$ cuando la capa colapsa. En esta corrida el colapso ocurre en $\Delta T = T - T_{sat} \approx 90\ \mathrm{K}$, más arriba que en el promedio que sigue; las corridas varían bastante entre sí.

![Flujo de calor en función de ΔT: corridas individuales y promedio, con los regímenes sombreados](figures/heat_flux_stages.png)

Promediando las ocho corridas y graficando $\dot Q/A$ en función de $\Delta T$ se obtiene la curva de ebullición. Leída de derecha a izquierda, que es el orden en que pasan las cosas a medida que el cilindro se enfría (los colores son las regiones sombreadas de la figura):

- Por encima de unos 40 K el cilindro está en ebullición en película (verde y azul). La capa de gas lo cubre y el flujo de calor baja de a poco.
- En $\Delta T \approx 39\ \mathrm{K}$ el flujo de calor llega a su mínimo, unos $3 \times 10^3\ \mathrm{W/m^2}$. Es el punto de Leidenfrost, donde la capa se vuelve inestable, cerca del límite entre el azul y el rojo.
- Entre 39 y 21 K la capa se rompe y el líquido empieza a tocar el cobre (ebullición de transición, rojo). El flujo de calor sube rápido y llega a un máximo de unos $1.1 \times 10^4\ \mathrm{W/m^2}$ en $\Delta T \approx 21\ \mathrm{K}$.
- Más abajo viene la ebullición nucleada, con burbujas que se forman sobre la superficie (naranja y amarillo), y por último convección natural (violeta), hasta que el cilindro llega a la temperatura del baño.

### Film plástico

La figura del principio compara las tres superficies. Con una capa de film desaparece el mínimo: entre 30 y 100 K el flujo de calor es de 5 a 6 veces mayor que con el cobre natural, y el máximo se corre hasta unos 65 K. Con tres capas el efecto va en el mismo sentido, pero es de un factor 2 aproximadamente. El cobre natural transfiere más calor solo por debajo de unos 15 K.

Nuestra explicación es que el plástico conduce mal el calor, así que su cara exterior queda mucho más fría que el cobre que tiene abajo. Esa cara fría no puede sostener una capa de gas, el líquido la moja antes y la ebullición se vuelve eficiente cuando el cobre todavía está caliente.

## Revisión del proyecto en 2026

Los datos crudos se perdieron, así que digitalicé las curvas de las figuras del informe ([`tools/digitize.py`](tools/digitize.py), resultados en [`data/digitized`](data/digitized)). Todos los números de esta página salen de esas curvas, con la precisión que permiten las imágenes, y las figuras con etiquetas en inglés se rehicieron a partir de ellas ([`tools/english_figures.py`](tools/english_figures.py)).

Al revisar los datos, dos conclusiones del informe original no se sostuvieron. Habíamos atribuido el extremo de temperatura alta de la curva a la radiación térmica, pero incluso un cuerpo negro ideal a 300 K frente al baño emite como mucho $\sigma (T^4 - T_{sat}^4) \approx 460\ \mathrm{W/m^2}$, alrededor del 3 % de lo que medimos; esa parte es simplemente ebullición en película. También habíamos escrito que el film *reducía* el flujo de calor, cuando nuestra propia figura muestra lo contrario. Además, las temperaturas de cada régimen ahora salen de la curva promedio y no del texto original. El informe revisado, en [español](report/informe.pdf) y en [inglés](report/report_en.pdf), incluye estas correcciones; el [informe original de 2024](report/original_2024/informe_original_2024.pdf) queda como referencia.

### Un modelo para comparar

Escribí un modelo ([`src/cooling_model.py`](src/cooling_model.py), con [tests](tests/)) que arma la curva de ebullición del nitrógeno líquido con correlaciones estándar (Rohsenow para la ebullición nucleada, Zuber para el flujo de calor máximo y mínimo, Bromley para la ebullición en película), toma las propiedades del nitrógeno de CoolProp e integra el enfriamiento del cilindro. El análisis completo está en [`notebooks/simulation.ipynb`](notebooks/simulation.ipynb), en inglés.

![Curva de ebullición: correlaciones vs. medición](figures/model_vs_measured_boiling_curve.png)

En la ebullición en película, modelo y medición coinciden dentro de un factor 1.5 sin ajustar nada. El informe no da el diámetro del cilindro, así que la banda gris cubre de 1 a 4 cm. A $\Delta T$ más bajos dejan de coincidir: el máximo medido es unas 15 veces menor que el predicho, $1.6 \times 10^5\ \mathrm{W/m^2}$.

![Curva de enfriamiento: modelo vs. una corrida medida](figures/model_vs_measured_cooling.png)

El enfriamiento simulado sigue a la corrida medida durante la ebullición en película: los dos llegan a 200 K a los 70 s y a 170 K entre los 100 y los 110 s, aproximadamente. Como el informe tampoco da la masa del cilindro, estimé $n/A$ a partir de los datos.

![Efecto del suavizado sobre el flujo de calor recuperado](figures/smoothing_effect.png)

El máximo bajo resultó ser en parte culpa nuestra. Apliqué nuestro análisis original (promedio móvil y después derivada) a la curva simulada, donde el flujo de calor real se conoce. Con una ventana de 10 s, el máximo recuperado sale unas 4 veces más bajo y se corre de 9 K a 35 K, porque la transición dura apenas un par de segundos y una ventana ancha la desparrama. Eso no explica todo el factor 15. El tiempo de respuesta de la termocupla y las diferencias de temperatura dentro del cilindro probablemente expliquen el resto, pero sin los datos crudos no lo puedo comprobar. Para la próxima: medir más rápido y suavizar menos.

![Superficies recubiertas: modelo con una resistencia térmica en serie](figures/coating_model.png)

Para el film supuse que la superficie recubierta se mantiene mojada y que el plástico agrega una resistencia térmica $R_c$ en serie con la ebullición, de modo que $\Delta T_{Cu} = \Delta T_s + R_c\ q(\Delta T_s)$, donde $\Delta T_s$ es la diferencia de temperatura en la cara exterior. Un único valor ajustado, $R_c \approx 2.1 \times 10^{-3}\ \mathrm{m^2 K/W}$, reproduce la curva de una capa entre 1 y 55 K dentro del 20 %. Es mucho más de lo que daría una lámina de plástico fina sola, así que probablemente la mayor parte venga del gas atrapado entre el film y el cobre. Con tres capas el ajuste es peor (alrededor del 50 %), y el modelo no reproduce la vuelta a la ebullición en película por encima de 65 K.

## Limitaciones

- No hay datos crudos; todo sale de figuras digitalizadas.
- El área superficial es la de 2024; no se pudo volver a medir el cilindro.
- La suposición de temperatura uniforme es más débil durante la parte más rápida del enfriamiento.
- El modelo usa valores que nunca medimos: el diámetro (se exploró entre 1 y 4 cm), la constante de Rohsenow $C_{sf} = 0.013$ y una emisividad de 0.1.

## Referencias

1. F. L. Curzon, *The Leidenfrost phenomenon*, Am. J. Phys. **46**, 825 (1978).
2. T. W. Listerman, T. A. Boshinski y L. F. Knese, *Cooling by immersion in liquid nitrogen*, Am. J. Phys. **54**, 554 (1986).
3. M. W. Zemansky y R. H. Dittman, *Heat and Thermodynamics*, 6.ª ed., McGraw-Hill (1981).
4. F. P. Incropera, D. P. DeWitt, T. L. Bergman y A. S. Lavine, *Fundamentals of Heat and Mass Transfer*, Wiley, cap. 10.
5. I. H. Bell, J. Wronski, S. Quoilin y V. Lemort, *Pure and pseudo-pure fluid thermophysical property evaluation and the open-source thermophysical property library CoolProp*, Ind. Eng. Chem. Res. **53**, 2498 (2014).

---

Santino Viviani · [LinkedIn](https://www.linkedin.com/in/santino-viviani-33233a379/)

Código bajo licencia MIT; textos, figuras y datos bajo CC BY 4.0.
