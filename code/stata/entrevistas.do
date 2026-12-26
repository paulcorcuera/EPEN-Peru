* Resolver los nombres originales sin depender de la carpeta personal.
version 17
args anio modo
local ola "`anio'"
if `anio' == 2026 local ola 2026T2
local dir "data/raw/`ola'"
if `anio' == 2023 local dir "`dir'/874-Modulo76"
local ext = cond(`anio' == 2022, "csv", "dta")
local archivos : dir "`dir'" files "*.`ext'"
local n : word count `archivos'
if `n' != 1 {
    display as error "Se requiere una sola base .`ext' en `dir'"
    exit 601
}
local archivo : word 1 of `archivos'
if `anio' == 2022 {
    import delimited using "`dir'/`archivo'", clear varnames(1) case(lower) ///
        stringcols(3 5 8) asdouble encoding("latin1")
}
else {
    use "`dir'/`archivo'", clear
    rename *, lower
    destring mes ccdd, replace
}
assert anio == `anio'
if `anio' == 2026 gen double peso = fac_t300
else gen double peso = fac300_anual
keep if resident == 1 & inrange(c208, 14, 120) & peso > 0 & peso < .
local observaciones "303987 303988 299929 297341 76362"
local esperado : word `=`anio'-2021' of `observaciones'
assert _N == `esperado'
assert !missing(estrato, conglomerado, selviv, llave_panel)
assert inlist(area, 1, 2) & inrange(ccdd, 1, 25) & ccdd != 7
quietly levelsof ccdd, local(dominios)
assert `: word count `dominios'' == 24
quietly levelsof mes, local(meses)
if `anio' == 2026 assert "`meses'" == "4 5 6"
else assert "`meses'" == "1 2 3 4 5 6 7 8 9 10 11 12"
isid anio mes conglomerado muestra selviv hogar c201

gen int mes_ref = ym(anio, mes) - 1
gen byte trimestre = ceil(mes / 3)
isid llave_panel trimestre
egen int he_estrato = group(estrato)
egen long he_upm = group(estrato conglomerado)
gen int edad = c208
gen byte sexo = c207
gen byte departamento = ccdd
gen byte rural = area == 2

* El desempleo abierto se separa de la inactividad y el desempleo oculto.
gen byte status = min(ocup300, 3) if inrange(ocup300, 1, 4)
gen byte ocupado = status == 1 if !missing(status)
gen byte activo = inlist(status, 1, 2) if !missing(status)
gen byte desocupado = status == 2 if !missing(status)
gen byte formal = informal_p - 1 if ocupado == 1 & inlist(informal_p, 1, 2)
gen byte informal = 1 - formal
gen byte asalariado = inlist(c310, 3, 6, 7)
gen byte independiente = inlist(c310, 1, 2)
gen byte cuenta = c310 == 2
gen byte patron = c310 == 1
gen byte libre = inlist(c310, 4, 5, 8, 9, 10)
gen byte familiar = inlist(c310, 4, 5, 9, 10)
gen byte estado = .
replace estado = 1 if ocupado == 1 & asalariado & formal == 1
replace estado = 2 if ocupado == 1 & asalariado & formal == 0
replace estado = 3 if ocupado == 1 & independiente
replace estado = 4 if ocupado == 1 & libre
replace estado = 5 if status == 2
replace estado = 6 if status == 3

* Ingreso principal mensual en soles corrientes.
gen double ingreso = ingtotp if ocupado == 1
replace ingreso = 0 if ocupado == 1 & libre & missing(ingreso)
gen double horas = whorat if inrange(whorat, 0, 168)
gen double horas_pri = c318_t if inrange(c318_t, 0, 168)
gen int division = floor(c309_cod / 100) if ocupado == 1
gen int ocupacion = floor(c308_cod / 100) if ocupado == 1
gen byte nivel = c366 - (c366 > 6) if inrange(c366, 1, 12) & c366 != 7

if `anio' <= 2024 & "`modo'" != "base" {
    do code/stata/subempleo.do `anio'
}
else {
    gen double imr = .
    gen byte subempleo = .
}

label variable ingreso "Ingreso mensual nominal de la ocupación principal"
label variable mes_ref "Mes del ingreso principal en meses desde enero de 1960"
label variable peso "Factor de expansión del período fuente"
label variable imr "Ingreso mínimo referencial del anexo del INEI"
label variable subempleo "Nivel de empleo según el anexo del INEI"
label define estado_epen 1 "Asalariado formal" 2 "Asalariado informal" ///
    3 "Independiente" 4 "Sin pago" 5 "Desempleado" 6 "Fuera de la PEA", replace
label values estado estado_epen
sort llave_panel trimestre
save "output/stata/entrevistas_`ola'.dta", replace
