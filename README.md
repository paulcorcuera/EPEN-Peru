# EPEN-Peru

Este repositorio prepara las entrevistas y los paneles de la Encuesta Permanente de Empleo Nacional (EPEN) del [INEI](https://proyectos.inei.gob.pe/microdatos/). Puedes usar Stata o Python. Las dos rutas conservan los ingresos nominales y las fechas que permiten aplicar otros calendarios de precios. [Yarpuy](https://github.com/paulcorcuera/Yarpuy) calcula los indicadores a partir de estas bases.

## Primera ejecución

Abre la raíz del repositorio. Usa una de las siguientes rutas para descargar las encuestas y preparar los archivos sin los anexos de subempleo.

**Stata 17 o posterior**. Ejecuta en una sesión nueva. En Windows x64, el descargador prepara una copia local de Python si hace falta. Para usar un intérprete existente, define la variable de entorno `YARPUY_PYTHON` con su ruta. En otros sistemas el descargador busca `python3`. Stata calcula las variables y enlaza las entrevistas.

```stata
do code/stata/master.do 2022 2026 descargar base
```

**Python 3.11 o posterior**. En un entorno virtual, ejecuta lo siguiente.

```sh
python -m pip install -r requirements.txt
python code/python/master.py 2022 2026 --no-imr
```

Los años son inclusivos. El último corte de 2026 es únicamente el segundo trimestre. [El inventario](spec/sources.csv) identifica las URL oficiales y la suma SHA-256 de cada ZIP. Se usa el módulo 76 departamental anual en 2022–2025, en formato CSV para 2022 y Stata para los demás años. El corte nacional de 2026 proviene del módulo 76 trimestral. La descarga guarda los archivos en `data/raw/` y comprueba cada ZIP antes de extraerlo.

## Incorporar subempleo e ingreso mínimo referencial

Para replicar la serie de subempleo se necesitan además los anexos de **IMR y subempleo EPEN departamental de 2022, 2023 y 2024**. Solicita al INEI los archivos CSV individuales y la ficha técnica de subempleo de abril de 2025 si aún no dispones de ellos. Estos anexos llegaron por separado de las encuestas anuales. Extrae los CSV y guarda copias con los siguientes nombres.

| Archivo | Destino local |
|---|---|
| IMR_SUBEMPLEO_2022.csv | `data/raw/imr_2022.csv` |
| IMR_SUBEMPLEO 2023.csv | `data/raw/imr_2023.csv` |
| IMR_SUBEMPLEO 2024.csv | `data/raw/imr_2024.csv` |

Una vez descargadas las encuestas y colocados los anexos, vuelve a ejecutar una ruta. Cada ejecución reemplaza los resultados de esa ruta para los años elegidos.

```stata
do code/stata/master.do 2022 2026 local completo
```

```sh
python code/python/master.py 2022 2026 --offline
```

Con los anexos ya disponibles, puedes iniciar la descarga y el proceso completo en una sola ejecución con `do code/stata/master.do` o `python code/python/master.py`. El modo completo se detiene si falta algún anexo del período seleccionado. El modo base deja vacíos `imr` y `subempleo` y permite replicar los demás indicadores. No hay clasificación oficial añadida para 2025 o 2026 en esta edición.

## Resultados

Las dos rutas crean los siguientes archivos en `output/stata/` con extensión `.dta` o en `output/python/` con extensión `.csv`. Git ignora las entradas, el trabajo temporal y las salidas. No publiques las entrevistas ni los identificadores.

| Corte | Entrevistas | Panel con el año siguiente | Enlaces |
|---|---:|---|---:|
| `entrevistas_2022` | 303 987 | `panel_2022_2023` | 64 782 |
| `entrevistas_2023` | 303 988 | `panel_2023_2024` | 65 228 |
| `entrevistas_2024` | 299 929 | `panel_2024_2025` | 63 284 |
| `entrevistas_2025` | 297 341 | — | — |
| `entrevistas_2026T2` | 76 362 | — | — |

### Entrevistas

La unidad es una visita a un residente de 14 a 120 años con factor positivo. Una persona puede tener varias visitas en un año. Se conservan los campos de la encuesta en minúsculas. `mes` y `ccdd` se leen como números. Lee `conglomerado`, `selviv` y `llave_panel` como texto para conservar ceros iniciales y códigos largos.

- `peso` usa `fac300_anual` o `fac_t300` para 2026T2. `he_estrato` y `he_upm` agrupan el estrato y el conglomerado dentro del estrato en cada corte. `area` conserva los códigos 1 urbano y 2 rural. `rural` vale 1 en el área rural. Lima y Callao forman un solo dominio con código 15.
- `mes_ref` es el mes anterior a la entrevista contado desde enero de 1960. `ingreso` es el ingreso mensual principal en soles corrientes. A las personas sin pago se les imputa cero si falta ese ingreso. `horas` y `horas_pri` conservan valores de 0 a 168 horas por semana.
- `status` separa ocupación, desempleo abierto e inactividad. La última categoría incluye el desempleo oculto. `estado` clasifica en orden a asalariados formales, asalariados informales, independientes, trabajadores sin pago, desempleados y personas fuera de la PEA. Los practicantes sin pago de C310 = 8 están en el grupo sin pago. Se preservan los casos sin clasificación.
- Para enlazar el anexo con la población económicamente activa se usan `anio mes conglomerado muestra selviv hogar c201`. Solo se normalizan claves auxiliares. `subempleo` distingue por orden el subempleo por horas, por ingresos, el empleo adecuado y el desempleo. `imr` conserva el umbral del INEI. Las personas fuera de la PEA no reciben valores.

### Paneles

Se elige la primera visita del año de origen antes de buscar la misma `llave_panel` en el mismo trimestre del año siguiente. En estos tres pares también coincide el mes. Se exige una fecha de nacimiento válida e igual, el mismo sexo, un aumento de edad de cero o un año y ausencia de contradicciones de fecha o sexo entre las visitas. El enlace puede perder participantes.

Los sufijos `_o` y `_d` indican origen y destino. Para reconstruir la entrevista completa, une por `llave_panel` y `trimestre` con el archivo del año correspondiente. Usa `peso_o` para la transición anual. Los enlaces de Piura requieren otra definición y se reconstruyen a partir de las entrevistas.

## Verificar

Las pruebas pequeñas usan ejemplos ficticios y se ejecutan con `python tests/test_epen.py` o `do tests/panel.do`. Para cotejar ambos resultados completos ejecuta `python tests/compare.py`. La prueba verifica los ocho archivos, las columnas, los recuentos, las claves, los valores ausentes y los datos numéricos. Si ambas rutas se ejecutaron en modo base, usa `python tests/compare.py --no-imr` para omitir el requisito de cobertura del anexo.
