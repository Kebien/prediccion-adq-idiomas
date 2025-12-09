COLUMNAS_ENCUESTA = [
    'Pais_Origen', 'Zona_Residencia', 'Edad', 'Facultad', 'Carrera',
    'Semestre', 'Nivel_Educativo', 'Area_Estudio', 'Idioma_Infancia',
    'Habla_Segundo_Idioma', 'Nombre_Segundo_Idioma', 'Familia_Extranjero',
    'Tomo_Cursos', 'Pago_Cursos', 'Monto_Pagado', 'Cant_Cursos',
    'Anios_Estudio', 'Horas_Consumo', 'Usa_Apps', 'Nombre_Apps',
    'Dias_Apps', 'Motivacion', 'Idioma_Fuerte', 'Autoeval_Nivel',
    'Interes_Posgrado', 'Pais_Destino'
]

# Reglas de Clasificación
REGLAS_FACULTAD = {
    "ingenieria":                 ["ingenieria", "fi", "ing", "fti"],
    "salud":                      ["medicina", "odonto", "enfermeria", "salud", "eneo"],
    "idiomas":                    ["idiomas", "lenguas", "enallt", "traduc"],
    "contaduria_administracion":  ["contaduria", "fca", "admin", "negocios", "relaciones", "inter"],
    "politicas":                  ["politicas", "fcpys", "pola"],
    "trabajo_social":             ["trabajo", "social"],
    "derecho":                    ["derecho", "leyes"],
    "ciencias":                   ["ciencias"],
    "filosofia_humanidades":      ["filosofia", "letras", "humanidades", "artes"],
    "psicologia":                 ["psicologia"],
    "economia":                   ["economia"],
    "arquitectura":               ["arquitectura", "diseño", "urbanismo"],
    "quimica":                    ["quimica"],
    "fes_aragon":                 ["aragon"],
    "fes_acatlan":                ["acatlan"],
    "fes_iztacala":               ["iztacala"],
    "fes_zaragoza":               ["zaragoza"],
    "fes_cuautitlan":             ["cuautitlan"]
}

REGLAS_CARRERA = {
    "civil":                      ["civil"],
    "computacion_sistemas":       ["comput", "sist", "inform", "software", "program"],
    "mecatronica":                ["mecatro", "robot"],
    "petrolera_geofisica":        ["petro", "geo", "tierra", "minas"],
    "industrial":                 ["indust"],
    "electrica_electronica":      ["electr"],
    "mecanica":                   ["mecanic"],
    "biomedica":                  ["biomed", "bioing"],
    "otras_ingenierias":          ["ing", "tecnol"],
    "medicina":                   ["med", "ciruj", "clinic"],
    "veterinaria":                ["vet", "mvz", "zootec", "animal"],
    "enfermeria":                 ["enfer", "obstet"],
    "odontologia":                ["odon", "dentist", "bucal"],
    "psicologia":                 ["psico"],
    "salud":                      ["nutri", "fisiot", "rehab", "optom"],
    "derecho":                    ["derech", "ley", "jurid", "abog"],
    "relaciones_internacionales": ["relac", "internac", "rrii", "exterior"],
    "ciencias_politicas":         ["polit", "fcpys", "gobiern", "polak", "publi"],
    "sociologia":                 ["socio"],
    "comunicacion":               ["comunic", "period", "media"],
    "lenguas_traduccion":         ["leng", "idiom", "trad", "ling", "letras modern", "enallt"],
    "filosofia_letras":           ["filos", "letr", "litera", "hispani"],
    "pedagogia":                  ["pedag", "enseñ", "educa"],
    "arquitectura_diseno":        ["arqui", "diseñ", "urban", "art", "visu", "grafic"],
    "matematicas_fisica":         ["matem", "fisic", "actuar"],
    "biologia_quimica":           ["biol", "quim", "qfb", "genet"],
    "contaduria":                 ["contad", "fca"],
    "administracion":             ["admin", "gest"],
    "economia":                   ["econ"],
    "negocios":                   ["negoc", "comerc"]
}

REGLAS_APPS = {
    "aplicaciones":      ["duo", "lingo", "read"],
    "youtube":           ["you", "tube", "video"],
    "streaming":         ["netfl", "hbo", "disney", "prime", "peli", "serie"],
    "audio":             ["spotify", "music", "apple", "podcast"], 
    "redes":             ["insta", "tiktok", "face", "redes", "twitter", "x"],
    "clases_zoom":       ["clase", "curso", "zoom", "meet", "school"],
    "lectura":           ["leer", "libro", "pdf", "kindle", "read"],
    "ia_herramientas":   ["gpt", "chat", "traductor", "google", "diccionario", "ai", "ia", "master", "conju"]
}

REGLAS_PAIS = {
    "usa_canada":    ["usa", "eeuu", "estados unidos", "canad", "norteamer", "california", "ny", "york"],
    "europa_occ":    ["alem", "fran", "ital", "esp", "suiz", "belg", "holan", "austria", "berlin", "paris", "bajos"],
    "reino_unido":   ["uk", "rein", "inglat", "londres", "london", "irlan"],
    "asia":          ["chin", "jap", "cor", "asia", "tai", "beijing"],
    "latam":         ["arg", "bra", "col", "chil", "mex"],
    "oceania":       ["austr", "new", "zelan"]
}

REGLAS_IDIOMA = {
    "espanol":   ["espa", "span", "castellano"],
    "ingles":    ["ingl", "english", "usa", "brit"],
    "frances":   ["fran", "french"],
    "aleman":    ["alem", "germa"],
    "italiano":  ["ital"],
    "portugues": ["portu"],
    "mandarin":  ["chin", "mandarin", "asiatico"],
    "japones":   ["japon"],
    "ruso":      ["rus"],
    "coreano":   ["core"],
    "arabe":     ["arab"]
}