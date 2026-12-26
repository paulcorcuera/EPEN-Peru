* Ejecutar desde la raíz de EPEN-Peru. Ejemplo con insumos ya extraídos
* do code/stata/master.do 2022 2026 local completo
version 17
clear all
set more off
set varabbrev off
args inicio fin origen modo
if "`inicio'" == "" local inicio 2022
if "`fin'" == "" local fin 2026
if "`origen'" == "" local origen descargar
if "`modo'" == "" local modo completo
confirm integer number `inicio'
confirm integer number `fin'
assert inrange(`inicio', 2022, 2026) & inrange(`fin', `inicio', 2026)
assert inlist("`origen'", "descargar", "local") & inlist("`modo'", "completo", "base")
if "`origen'" == "descargar" do code/download/fetch.do `inicio' `fin'
capture mkdir output
capture mkdir output/stata
forvalues y = `inicio'/`fin' {
    display as result "EPEN `y'"
    do code/stata/entrevistas.do `y' `modo'
    if `y' > `inicio' & `y' < 2026 do code/stata/panel.do `=`y'-1' `y'
}
if "`modo'" == "base" display as text "Sin IMR. No usar para replicar las series de subempleo."
display as result "EPEN_OK"
