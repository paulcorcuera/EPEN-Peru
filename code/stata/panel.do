* Enlace a doce meses. Cada persona aporta como máximo una observación.
version 17
args inicio fin
local variables llave_panel trimestre anio mes edad sexo peso estado c301_dia c301_mes c301_anio
use `variables' using "output/stata/entrevistas_`inicio'.dta", clear
append using "output/stata/entrevistas_`fin'.dta", keep(`variables')
isid llave_panel anio trimestre
gen double fecha = mdy(c301_mes, c301_dia, c301_anio)
drop c301_dia c301_mes c301_anio
bysort llave_panel (anio mes): gen byte primera = _n == 1
* Buscar contradicciones en todas las visitas antes de seleccionar la inicial.
foreach v in fecha sexo {
    by llave_panel: egen double min_`v' = min(`v')
    by llave_panel: egen double max_`v' = max(`v')
}
gen byte conflicto = min_fecha != max_fecha | min_sexo != max_sexo
drop min_* max_*
local vars anio mes edad sexo peso estado fecha
tempfile origen
preserve
    keep if anio == `inicio' & primera
    drop primera
    rename (`vars') (=_o)
    save "`origen'"
restore
keep if anio == `fin'
drop primera conflicto
rename (`vars') (=_d)
merge 1:1 llave_panel trimestre using "`origen'"
tabulate _merge
keep if _merge == 3
assert mes_o == mes_d & anio_d == anio_o + 1
keep if !conflicto & fecha_o == fecha_d & !missing(fecha_o, sexo_o) ///
    & sexo_o == sexo_d & inrange(edad_d - edad_o, 0, 1)
drop _merge fecha_o fecha_d conflicto
assert _N > 0
isid llave_panel, sort
order llave_panel trimestre anio_o mes_o edad_o sexo_o peso_o estado_o
save "output/stata/panel_`inicio'_`fin'.dta", replace
