# EPEN-Peru

[Español](#español) · [English](#english) · [Yarpuy](https://github.com/paulcorcuera/Yarpuy) · [MIT](LICENSE)

## Español

Prepara las entrevistas y los paneles de la **Encuesta Permanente de Empleo Nacional (EPEN)** del [INEI](https://proyectos.inei.gob.pe/microdatos/). Cada ruta, Python o Stata, produce cinco bases de entrevistas y tres paneles anuales. Los ingresos se conservan en soles corrientes. [Yarpuy](https://github.com/paulcorcuera/Yarpuy) usa estas bases para calcular indicadores de empleo, ingresos y movilidad laboral.

**Cobertura.** Hay cuatro años completos, 2022–2025. El argumento `2026` selecciona **solo abril–junio de 2026** (`2026T2`). Puedes empezar con los archivos públicos. Para estudiar el subempleo necesitas además [anexos del INEI](#incorporar-subempleo-e-ingreso-mínimo-referencial).

### Clonar el repositorio

Con Git instalado, abre una terminal y ejecuta

```sh
git clone https://github.com/paulcorcuera/EPEN-Peru.git
cd EPEN-Peru
```

También puedes usar **Code → Download ZIP** en GitHub. Extrae el ZIP y llama `EPEN-Peru` a la carpeta. Ejecuta los comandos desde la raíz de esa carpeta. El repositorio contiene los programas y el inventario de fuentes. Los microdatos se descargan por separado.

Para calcular indicadores, coloca `EPEN-Peru/` y `Yarpuy/` dentro de la misma carpeta o indica la carpeta que contiene los repositorios de datos con `YARPUY_SOURCES`. Consulta la [guía de replicación](https://github.com/paulcorcuera/Yarpuy/blob/main/replication/README.md).

### Primera ejecución

Elige una ruta. El ejemplo de **2024–2025** descarga las encuestas, prepara dos bases y enlaza 63 284 personas. Para procesar los cinco cortes, cambia `2024 2025` por `2022 2026`. Los extremos se incluyen. Para un solo año escribe dos veces el mismo año.

#### Python 3.11 o posterior

Crea un entorno virtual. En Windows, desde PowerShell, ejecuta

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

En macOS o Linux usa

```sh
python3 -m venv .venv
source .venv/bin/activate
```

Instala NumPy y pandas según [requirements.txt](requirements.txt). Luego ejecuta el [programa principal](code/python/master.py).

```sh
python -m pip install -r requirements.txt
python code/python/master.py 2024 2025 --no-imr
```

#### Stata 17 o posterior

Abre una sesión nueva. El [programa principal](code/stata/master.do) limpia la memoria. Ajusta la ruta de `cd` a tu copia.

```stata
cd "C:/proyectos/EPEN-Peru"
do code/stata/master.do 2024 2025 descargar base
```

El [descargador de Stata](code/download/fetch.do) usa Java para llamar a Python, sin NumPy ni pandas. En Windows x64, descarga y verifica una copia portátil de Python en `.tools/` si hace falta. En otros sistemas busca `python3`. Para elegir un intérprete, define `YARPUY_PYTHON` con la ruta al ejecutable de Python 3.11 o posterior antes de abrir Stata. Stata prepara las entrevistas y los paneles.

### Obtener y reutilizar los archivos del INEI

El [inventario](spec/sources.csv) contiene los enlaces directos a los ZIP del módulo 76, sus sumas SHA-256 y las rutas de extracción. Las bases departamentales anuales vienen en CSV para 2022 y en formato Stata para 2023–2025. El corte nacional trimestral de 2026 viene en formato Stata.

- Ambos programas descargan los ZIP en `data/raw/archives/`, verifican su integridad y extraen cada corte en `data/raw/`. Para **solo descargar**, ejecuta `python code/download/fetch.py 2022 2026`.
- Si prefieres descargar desde el navegador, abre las URL de `spec/sources.csv` y guarda cada ZIP en `data/raw/` con la ruta de la columna `path`, por ejemplo `data/raw/archives/epen2024.zip`. Vuelve a ejecutar el comando de descarga para verificar y extraer los archivos locales.
- Con las encuestas **ya extraídas**, añade `--offline` en Python o sustituye `descargar` por `local` en Stata. Conserva la estructura del ZIP, incluida la subcarpeta `2023/874-Modulo76/`. Cada corte debe contener una sola base del formato esperado.
- Si falla la verificación, compara el ZIP y su archivo `.source.json` con el inventario. Comprueba si el INEI publicó una revisión antes de cambiar las sumas o mezclar ediciones. En Stata revisa `.tools/download.log`.

Como referencia, una ejecución completa ocupó unos 2,02 GB en `data/raw/`, incluidos los ZIP y anexos. Las salidas ocuparon otros 0,69 GB en Python o 1,22 GB en Stata. Reserva espacio para archivos temporales.

### Incorporar subempleo e ingreso mínimo referencial

Solicita al INEI los **CSV individuales de IMR y subempleo de la EPEN departamental de 2022, 2023 y 2024** y la ficha técnica de subempleo de abril de 2025. Estos anexos se distribuyeron por separado de los ZIP anuales. Extrae los CSV y guarda copias con estos nombres.

| Archivo recibido | Destino local |
|---|---|
| `IMR_SUBEMPLEO_2022.csv` | `data/raw/imr_2022.csv` |
| `IMR_SUBEMPLEO 2023.csv` | `data/raw/imr_2023.csv` |
| `IMR_SUBEMPLEO 2024.csv` | `data/raw/imr_2024.csv` |

Si ya extrajiste las cinco encuestas, ejecuta **uno** de estos comandos.

```sh
python code/python/master.py 2022 2026 --offline
```

```stata
do code/stata/master.do 2022 2026 local completo
```

Con los anexos en su carpeta también puedes descargar y procesar todo en un paso con `python code/python/master.py` o `do code/stata/master.do`. Por defecto, ambos programas se detienen si falta un anexo de los años seleccionados entre 2022 y 2024. El modo base (`--no-imr` o `base`) deja vacíos `imr` y `subempleo`. En 2025 y 2026T2 ambos campos quedan vacíos en todos los modos.

### Resultados

Busca `EPEN_OK` al final. Python escribe CSV en `output/python/` y Stata escribe DTA en `output/stata/`. Cada ejecución reemplaza los archivos que genera. Los paneles requieren dos años completos consecutivos en la misma ejecución. Los recuentos de referencia son filas de la muestra, sin expandir.

| Base | Entrevistas | Panel anual | Personas enlazadas |
|---|---:|---|---:|
| `entrevistas_2022` | 303 987 | `panel_2022_2023` | 64 782 |
| `entrevistas_2023` | 303 988 | `panel_2023_2024` | 65 228 |
| `entrevistas_2024` | 299 929 | `panel_2024_2025` | 63 284 |
| `entrevistas_2025` | 297 341 | — | — |
| `entrevistas_2026T2` | 76 362 | — | — |

#### Entrevistas

Cada fila representa una visita a un residente de 14 a 120 años con factor de expansión positivo. Una persona puede tener varias visitas durante el año. Se conservan los campos originales en minúsculas. Lee `mes` y `ccdd` como números y `conglomerado`, `selviv` y `llave_panel` como texto para conservar ceros iniciales y códigos largos.

- **Diseño y territorio.** `peso` usa `fac300_anual` o `fac_t300` en 2026T2. `he_estrato` identifica el estrato y `he_upm` el conglomerado dentro del estrato en cada corte. `area` vale 1 en el área urbana y 2 en la rural. `rural` vale 1 en la rural. Lima y Callao comparten el código 15.
- **Ingresos y horas.** `mes_ref` identifica el mes anterior a la entrevista en meses desde enero de 1960. `ingreso` mide el ingreso mensual de la ocupación principal. Si falta para un trabajador sin pago, se asigna cero. `horas` y `horas_pri` admiten de 0 a 168 horas semanales.
- **Actividad.** `status` distingue ocupación (1), desempleo abierto (2) e inactividad (3), que incluye el desempleo oculto. `estado` identifica asalariados formales (1), asalariados informales (2), independientes (3), trabajadores sin pago (4, incluidos los practicantes con `c310 = 8`), desempleados (5) y personas fuera de la PEA (6). Se conservan los casos sin clasificar.
- **Subempleo.** El anexo se une a la población económicamente activa (PEA) por `anio mes conglomerado muestra selviv hogar c201`. Solo se normalizan claves auxiliares. `imr` contiene el umbral del INEI y `subempleo` distingue subempleo por horas (1), por ingresos (2), empleo adecuado (3) y desempleo (4). Los valores quedan vacíos fuera de la PEA.

#### Paneles

Se fija la primera visita de cada persona en el año de origen y se busca la misma `llave_panel` en el mismo trimestre del año siguiente. En estos tres pares también coincide el mes. Se exige una fecha de nacimiento válida e idéntica, el mismo sexo, una variación de edad de cero o un año y ausencia de contradicciones de fecha o sexo en todas las visitas de ambos años. El panel solo incluye a quienes se logra enlazar.

Los sufijos `_o` y `_d` indican origen y destino. Une por `llave_panel` y `trimestre` con la base de cada año para recuperar el resto de la entrevista. Usa `peso_o` para las transiciones anuales. La [ficha histórica de Piura](https://github.com/paulcorcuera/Yarpuy/blob/main/replication/EPEN.md#la-ficha-histórica-de-piura) admite visitas repetidas y requiere conservar el DTA original de `data/raw/2025/`.

### Verificar

Las pruebas con datos ficticios se ejecutan sin internet con `python tests/test_epen.py` o `do tests/panel.do`. Después de procesar **2022–2026 en ambas rutas y en el mismo modo**, usa `python tests/compare.py` en modo completo o `python tests/compare.py --no-imr` en modo base. Se cotejan los ocho pares de archivos, sus columnas, recuentos, claves, valores ausentes y cifras. La opción `--no-imr` omite la exigencia de cobertura del anexo.

### Licencia y datos

El código original se distribuye bajo la [licencia MIT](LICENSE). Los microdatos y anexos del INEI conservan las condiciones de su fuente. Git ignora las entradas, los archivos temporales y los resultados. Mantén las entrevistas y los identificadores fuera de los repositorios públicos.

---

## English

[Volver al español](#español) · [Yarpuy](https://github.com/paulcorcuera/Yarpuy#english)

Build interview files and annual panels from Peru’s **Encuesta Permanente de Empleo Nacional (EPEN)**, the national employment survey published by [INEI](https://proyectos.inei.gob.pe/microdatos/). Either Python or Stata produces five interview files and three panels. Income remains in current Peruvian soles. [Yarpuy](https://github.com/paulcorcuera/Yarpuy) uses these files to estimate employment, earnings and labor mobility indicators.

**Coverage.** Four complete years are available, 2022–2025. The argument `2026` selects **April–June 2026 only** (`2026T2`). The public archives are enough to get started. Underemployment analysis also requires [separate INEI supplements](#adding-underemployment-and-reference-income).

### Clone the repository

With Git installed, open a terminal and run

```sh
git clone https://github.com/paulcorcuera/EPEN-Peru.git
cd EPEN-Peru
```

Alternatively, select **Code → Download ZIP** on GitHub. Extract the ZIP and name the folder `EPEN-Peru`. Run all commands from that folder’s root. The repository contains the programs and source inventory. The microdata are downloaded separately.

To calculate indicators, put `EPEN-Peru/` and `Yarpuy/` in the same parent folder or set `YARPUY_SOURCES` to the folder containing the data repositories. See the [replication guide](https://github.com/paulcorcuera/Yarpuy/blob/main/replication/README.md).

### First run

Choose one route. The **2024–2025** example downloads the surveys, prepares two interview files and links 63,284 people. Replace `2024 2025` with `2022 2026` to process all five waves. Both endpoints are included. Specify the same year twice to process a single wave.

#### Python 3.11 or later

Create a virtual environment. On Windows, use PowerShell.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux, run

```sh
python3 -m venv .venv
source .venv/bin/activate
```

Install NumPy and pandas using [requirements.txt](requirements.txt). Then run the [main script](code/python/master.py).

```sh
python -m pip install -r requirements.txt
python code/python/master.py 2024 2025 --no-imr
```

#### Stata 17 or later

Open a fresh session. The [main script](code/stata/master.do) clears memory. Replace the `cd` path with the location of your copy.

```stata
cd "C:/projects/EPEN-Peru"
do code/stata/master.do 2024 2025 descargar base
```

The [Stata downloader](code/download/fetch.do) uses Java to call Python without NumPy or pandas. On Windows x64, it downloads and verifies a portable Python interpreter in `.tools/` if needed. On other systems it looks for `python3`. To choose an interpreter, set `YARPUY_PYTHON` to the full path of the Python 3.11+ executable before launching Stata. Stata builds the interviews and panels.

### Obtain and reuse the INEI files

The [source inventory](spec/sources.csv) lists direct links to the module 76 ZIP archives, SHA-256 checksums and extraction paths. The annual department-level surveys use CSV for 2022 and Stata format for 2023–2025. The 2026 national quarterly file uses Stata format.

- Both routes download ZIPs to `data/raw/archives/`, verify their integrity and extract each wave under `data/raw/`. To **download only**, run `python code/download/fetch.py 2022 2026`.
- To download through a browser, open the URLs in `spec/sources.csv` and save each ZIP under `data/raw/` using the `path` column, for example `data/raw/archives/epen2024.zip`. Rerun the download command to verify and extract the local archives.
- Once the surveys are **already extracted**, add `--offline` in Python or replace `descargar` with `local` in Stata. Preserve the archive structure, including the `2023/874-Modulo76/` subfolder. Each wave should contain exactly one data file in the expected format.
- If verification fails, check the ZIP and its `.source.json` file against the inventory. Check whether INEI released a revision before changing checksums or mixing releases. In Stata, inspect `.tools/download.log`.

As a guide, one full run used about 2.02 GB in `data/raw/`, including ZIPs and supplements. Outputs took another 0.69 GB in Python or 1.22 GB in Stata. Allow extra space for temporary files.

### Adding underemployment and reference income

Request the **individual IMR and underemployment CSV files for the 2022, 2023 and 2024 department-level EPEN surveys** and the April 2025 technical note on underemployment from INEI. IMR stands for *ingreso mínimo referencial*, the reference minimum income. INEI distributed these supplements separately from the annual ZIPs. Extract the CSVs and save copies under these names.

| Original file | Local destination |
|---|---|
| `IMR_SUBEMPLEO_2022.csv` | `data/raw/imr_2022.csv` |
| `IMR_SUBEMPLEO 2023.csv` | `data/raw/imr_2023.csv` |
| `IMR_SUBEMPLEO 2024.csv` | `data/raw/imr_2024.csv` |

If you have extracted all five survey waves, run **one** of these commands.

```sh
python code/python/master.py 2022 2026 --offline
```

```stata
do code/stata/master.do 2022 2026 local completo
```

With the supplements in place, you can also download and process everything in one step with `python code/python/master.py` or `do code/stata/master.do`. By default, both programs stop if any selected year from 2022 through 2024 lacks its supplement. Base mode (`--no-imr` or `base`) leaves `imr` and `subempleo` missing. Both fields are always missing in 2025 and 2026T2.

### Outputs

Look for `EPEN_OK` at the end. Python writes CSV files to `output/python/` and Stata writes DTA files to `output/stata/`. Each run replaces the files it generates. Panels require two consecutive full years in the same run. The reference counts below are unweighted sample rows.

| File | Interviews | Annual panel | Linked people |
|---|---:|---|---:|
| `entrevistas_2022` | 303,987 | `panel_2022_2023` | 64,782 |
| `entrevistas_2023` | 303,988 | `panel_2023_2024` | 65,228 |
| `entrevistas_2024` | 299,929 | `panel_2024_2025` | 63,284 |
| `entrevistas_2025` | 297,341 | — | — |
| `entrevistas_2026T2` | 76,362 | — | — |

#### Interviews

Each row represents a visit to a resident aged 14–120 with a positive survey weight. A person may have several visits in a year. Original fields are retained with lowercase names. Read `mes` and `ccdd` as numbers and `conglomerado`, `selviv` and `llave_panel` as text to preserve leading zeros and long codes.

- **Survey design and geography.** `peso` uses `fac300_anual` or `fac_t300` for 2026T2. `he_estrato` identifies the stratum and `he_upm` the cluster within the stratum in each wave. `area` is 1 for urban and 2 for rural. `rural` equals 1 for rural areas. Lima and Callao share code 15.
- **Income and hours.** `mes_ref` identifies the month before the interview in months since January 1960. `ingreso` measures monthly earnings from the main job. Missing earnings for unpaid workers are set to zero. `horas` and `horas_pri` retain values from 0 to 168 hours per week.
- **Labor force status.** `status` distinguishes employment (1), open unemployment (2) and inactivity (3), including hidden unemployment. `estado` identifies formal employees (1), informal employees (2), self-employed workers and employers (3), unpaid workers (4, including trainees with `c310 = 8`), unemployed people (5) and those outside the labor force (6). Unclassified records are retained.
- **Underemployment.** The supplement is matched to labor force participants on `anio mes conglomerado muestra selviv hogar c201`. Only auxiliary keys are normalized. `imr` holds the INEI threshold and `subempleo` distinguishes hours-related underemployment (1), income-related underemployment (2), adequate employment (3) and unemployment (4). Both fields remain missing outside the labor force.

#### Panels

The matching routine selects each person’s first visit in the origin year, then looks for the same `llave_panel` in the same quarter of the following year. The month also matches in all three panels. It requires identical valid birth dates, the same sex, an age increase of zero or one year and no conflicting birth dates or sex records across visits in either year. Only successfully linked people enter the panel.

Suffixes `_o` and `_d` denote origin and destination. Join on `llave_panel` and `trimestre` to the corresponding year’s file to recover the full interview. Use `peso_o` for annual transitions. The [historical Piura analysis](https://github.com/paulcorcuera/Yarpuy/blob/main/replication/EPEN.md#la-ficha-histórica-de-piura) allows repeated visits and requires the original DTA in `data/raw/2025/`.

### Verification

Run the offline synthetic tests with `python tests/test_epen.py` or `do tests/panel.do`. After processing **2022–2026 through both routes in the same mode**, run `python tests/compare.py` for full mode or `python tests/compare.py --no-imr` for base mode. This compares all eight file pairs, checking columns, row counts, keys, missing values and numerical results. The `--no-imr` option skips the supplement coverage requirement.

### License and data

The original code is available under the [MIT License](LICENSE). INEI microdata and supplements remain subject to the source’s terms. Git ignores inputs, temporary files and outputs. Keep interviews and identifiers out of public repositories.
