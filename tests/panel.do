* Prueba local con cuatro personas ficticias. No escribe sobre la entrega.
version 17
clear all
set more off
local repo "`c(pwd)'"
capture mkdir work
capture mkdir work/prueba
cd work/prueba
capture mkdir output
capture mkdir output/stata
input str2 llave_panel byte mes byte c301_dia int anio
"01" 1 3 2024
"02" 1 5 2024
"02" 4 5 2024
"03" 1 7 2024
"03" 4 8 2024
"04" 1 . 2024
"01" 1 3 2025
"02" 4 5 2025
"03" 1 7 2025
"04" 1 . 2025
end
gen byte trimestre = ceil(mes / 3)
gen byte c301_mes = 1
gen int c301_anio = 1994
gen byte sexo = 1
gen int edad = anio - c301_anio
gen double peso = 8
gen byte estado = 2
foreach y in 2024 2025 {
    preserve
        keep if anio == `y'
        save "output/stata/entrevistas_`y'.dta", replace
    restore
}
capture noisily do "`repo'/code/stata/panel.do" 2024 2025
local error = _rc
cd "`repo'"
if `error' exit `error'
assert _N == 1
assert llave_panel == "01"
display as result "EPEN_PRUEBA_OK"
