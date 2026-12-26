* El anexo usa llaves numéricas. Conservar los códigos de la encuesta.
version 17
args anio
local claves anio mes k_conglomerado muestra k_selviv hogar c201
tempfile anexo pea
preserve
    import delimited using "data/raw/imr_`anio'.csv", clear varnames(1) case(lower) asdouble
    rename (conglomerado selviv imr_`anio') (k_conglomerado k_selviv imr)
    foreach col of varlist _all {
        capture confirm string variable `col'
        if !_rc {
            replace `col' = strtrim(`col')
            destring `col', replace
            confirm numeric variable `col'
        }
    }
    keep if !missing(subempleo)
    assert anio == `anio' & inlist(subempleo, 1, 2, 3, 4)
    assert imr > 0 if !missing(imr)
    keep `claves' imr subempleo
    isid `claves'
    save "`anexo'"
restore
preserve
    keep if activo == 1
    gen double k_conglomerado = real(conglomerado)
    gen double k_selviv = real(selviv)
    isid `claves'
    merge 1:1 `claves' using "`anexo'", keep(master match)
    tabulate _merge
    assert _merge == 3 & imr > 0 & imr < .
    keep llave_panel trimestre imr subempleo
    save "`pea'"
restore
merge 1:1 llave_panel trimestre using "`pea'"
tabulate _merge
assert (_merge == 3) == (activo == 1) & _merge != 2
drop _merge
assert (subempleo == 4) == (ocup300 == 2)
assert inlist(subempleo, 1, 2, 3) == (ocup300 == 1)
assert whorat < 35 & c333 == 1 & c334 == 1 if subempleo == 1
