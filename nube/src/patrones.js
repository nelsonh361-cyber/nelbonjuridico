// Lo escribe exportar_patrones.py desde los mismos patrones que usa la PC. No se edita a mano.
export default {
 "MANDA": [
  "\\b(?:(?:sustituy|substituy|reemplac|reform|modifi[qc]|agr?eg|incorpor|anad|inclu|insert|elimin|suprim|derog)[a-z]*se|se (?:reforma|sustituye|deroga|agrega|incorpora|modifica|elimina|suprime|anade|incluye)n?)\\b",
  ""
 ],
 "NORMA": [
  "(?:ley|codigo|reglamento|decreto|acuerdo|resolucion|estatuto|normas|codificacion)\\b",
  ""
 ],
 "CITA": [
  "(?:de conformidad (?:con|a)|conforme|segun|de acuerdo (?:con|a)|en virtud de|al amparo de|(?:previst|establecid|senalad|dispuest|determinad|contemplad|referid|contenid|exigid|requerid)[oa]s? (?:en|por)|en concordancia con|en aplicacion de)[^.;:]{0,110}$",
  ""
 ],
 "BLOQUE_ANTES": [
  "(?:(?:reform|modifi[qc])[a-z]*se(?: en)?|reformas?|reformatori[ao]s?|modificaci(?:on|ones))(?: parcial(?:es)?)? ?(?:al?|del?|para|en)?(?: la| el| las)? ?[\"“]?$",
  ""
 ],
 "BLOQUE": [
  "(?:\\b(?:en|a|al|del?)(?: la| el| las)? )((?:ley|codigo|reglamento|decreto|acuerdo|resolucion|estatuto|normas|codificacion)\\b)[^;:\"“”]{0,260}?(?:siguientes? (?:reforma|modificacion|cambio|disposicion(?:es)? reformatoria)|(?:efectu|realic|introdu)\\w*se (?:las |los )?(?:siguiente|reforma|modifica|cambio)\\w*)",
  ""
 ],
 "SIGUIENTES_A": [
  "siguientes? (?:reforma|modificacion|cambio|disposicion(?:es)? reformatoria)(?:es|s)? (?:al?|del?|en)(?: la| el| las)? ((?:ley|codigo|reglamento|decreto|acuerdo|resolucion|estatuto|normas|codificacion)\\b)",
  ""
 ],
 "ORDEN_DIRECTA": [
  "[ ,(]{0,3}(?:(?:[a-z]+|publicad[oa][^;:\"“”]{0,120})[ ,)]{1,3})?\\b(?:(?:sustituy|substituy|reemplac|reform|modifi[qc]|agr?eg|incorpor|anad|inclu|insert|elimin|suprim|derog)[a-z]*se|se (?:reforma|sustituye|deroga|agrega|incorpora|modifica|elimina|suprime|anade|incluye)n?)\\b",
  ""
 ],
 "TRAS_SUBTITULO": [
  "[^;:]{0,60}?\\b(?:art(?:iculo|\\.) ?\\w+ ?\\.? ?[-–—.]|primer[oa]\\b|1\\.)",
  ""
 ],
 "PRECEDENTE": [
  "precedente jurisprudencial obligatorio",
  ""
 ],
 "INCONST": [
  "(?:\\bdeclarar|\\bse declara) (?:la |su )?inconstitucional\\w*[^.;]{0,260}$",
  ""
 ],
 "PLAZO": [
  "(?:\\bse (?:dispone la (?:ampliacion|prorroga|suspension)|amplian?|prorrogan?|suspenden?|dejan? sin efecto)|\\b(?:ampliar|prorrogar|suspender|dejar sin efecto) )(?:[^.;]|\\bn(?:ro|o)\\.){0,170}$",
  ""
 ],
 "ARTS": [
  "\\bart(?:iculos?|s?\\.) ?(\\d+(?:\\.\\d+)*(?:[-.][a-z]\\b)?)((?:(?:,| y| e|, y) ?(?:el |del )?(?:art(?:iculo|\\.) ?)?\\d+(?:\\.\\d+)*)*)",
  ""
 ],
 "TEMAS": [
  "contratacion publica|sercop|compras publicas|policia nacional|seguridad ciudadana|orden publico|servicio publico|servidor(?:es|as) public|combustible|hidrocarburo|gasolina|diesel|transito|vehicul|transporte terrestre|bienes del sector publico|contraloria|viatico|finanzas publicas|presupuesto general|estado de excepcion|cotopaxi|latacunga|isspol|remuneracion|jornada laboral|feriado|firma electronica",
  ""
 ],
 "AJENO": [
  "condecora|embajador|ordenanza|canton |iglesia|evangelic|religios|club |liga |deportiv|personeria|fundacion|asociacion|federacion|organismo de evaluacion",
  ""
 ],
 "LEY": [
  "^(?:asamblea nacional |funcion legislativa |presidencia de la republica )?[\"“]?(?:ley\\b|codigo\\b|decreto[- ]ley)",
  ""
 ],
 "REFORMA": [
  "(?:reform|derog|sustituy|modific|prorrog|amplia|suspend|sin efecto)\\w*[^.;]{0,140}?(?:\\bley\\b|codigo organico|codigo del|decreto ejecutivo|normas de control|estatuto del regimen)",
  ""
 ],
 "SENTENCIA": [
  "declara[^.;]{0,60}inconstitucional|-i[na]/\\d+[^.]{0,60}.{0,60}se acepta",
  ""
 ],
 "SIEMPRE": [
  "^decretos?(?: ejecutivos?| ley)? ?:?$|precedente jurisprudencial obligatorio|\\br\\.? ?e\\.? ?-? ?sercop ?-",
  ""
 ],
 "PLATAFORMA": [
  "\\blexis(?!\\w)|fiel ?web|fiel ?magister|ediciones ?legales|dominiumdata",
  "i"
 ],
 "CLASES": {
  "ley": [
   "^(?:[\\d-]+ )?(?:LEY|C[ÓO]DIGO|CODIFICACI[ÓO]N|CONSTITUCI[ÓO]N)\\b(?! DE [ÉE]TICA| DE LA ORDENANZA)|\\bLEY(?:ES)?:|(?:FUNCI[ÓO]N LEGISLATIVA|ASAMBLEA (?:NACIONAL|CONSTITUYENTE)|CONGRESO NACIONAL)\\b[\\s\\S]{0,200}?\\b(?:LEY|Ley|C[ÓO]DIGO|C[óo]digo|Mandato|MANDATO)\\b",
   "m"
  ],
  "decreto": [
   "\\bDECRETOS?\\b",
   ""
  ],
  "acuerdo": [
   "\\bACUERDOS?\\b",
   ""
  ],
  "resolucion": [
   "\\bRESOLUCI(?:[ÓO]N|ONES)\\b",
   ""
  ],
  "ordenanza": [
   "\\bordenanzas?\\b",
   "i"
  ],
  "sentencia": [
   "\\bSENTENCIAS?\\b|CORTE CONSTITUCIONAL",
   ""
  ]
 },
 "LEYES": [
  [
   "RGLOSNCP",
   "reglamento (?:general )?(?:sustitutivo )?(?:de aplicacion )?(?:(?:de|a|al|para (?:la )?aplicacion(?: de)?|del) )?(?:la )?ley organica (?:del )?sistema nacional (?:de )?contratacion publica",
   ""
  ],
  [
   "RGLOCGE",
   "reglamento (?:general )?(?:sustitutivo )?(?:de aplicacion )?(?:(?:de|a|al|para (?:la )?aplicacion(?: de)?|del) )?(?:la )?ley organica de la contraloria general(?: del estado)?",
   ""
  ],
  [
   "RALRTI",
   "reglamento (?:general )?(?:sustitutivo )?(?:de aplicacion )?(?:(?:de|a|al|para (?:la )?aplicacion(?: de)?|del) )?(?:la )?ley (?:organica )?de regimen tributario interno",
   ""
  ],
  [
   "RGCOPLAFIP",
   "reglamento (?:general )?(?:sustitutivo )?(?:de aplicacion )?(?:(?:de|a|al|para (?:la )?aplicacion(?: de)?|del) )?(?:la )?codigo organico de planificacion y finanzas publicas",
   ""
  ],
  [
   "RGLOSEP",
   "reglamento (?:general )?(?:sustitutivo )?(?:de aplicacion )?(?:(?:de|a|al|para (?:la )?aplicacion(?: de)?|del) )?(?:la )?ley organica del? servicio publico(?! de)",
   ""
  ],
  [
   "RGBIENES",
   "reglamento (?:general )?(?:sustitutivo )?(?:para la |de )?administracion,?(?: utilizacion, manejo)? y control de (?:los )?bienes(?: e inventarios)? del sector publico",
   ""
  ],
  [
   "CARRERA PN",
   "reglamento de carrera profesional (?:de la policia nacional|para las? (?:y los )?servidor\\w+)",
   ""
  ],
  [
   "LOSNCP",
   "ley organica (?:del )?sistema nacional (?:de )?contratacion publica",
   ""
  ],
  [
   "LOCGE",
   "ley organica de la contraloria general del estado",
   ""
  ],
  [
   "LRTI",
   "ley (?:organica )?de regimen tributario interno",
   ""
  ],
  [
   "COPLAFIP",
   "codigo organico de planificacion y finanzas publicas",
   ""
  ],
  [
   "LOSEP",
   "ley organica del? servicio publico(?! de)",
   ""
  ],
  [
   "COESCOP",
   "codigo organico de (?:las )?entidades de seguridad ciudadana y orden publico",
   ""
  ],
  [
   "COOTAD",
   "codigo organico de organizacion territorial,? (?:autonomia y descentralizacion|cootad\\b)",
   ""
  ],
  [
   "LOTTTSV",
   "(?<!reglamento a la )(?<!reglamento general a la )ley organica de(?:l)? transporte terrestre,? transito y seguridad vial",
   ""
  ],
  [
   "COIP",
   "codigo organico integral penal",
   ""
  ],
  [
   "COGEP",
   "codigo organico general de procesos",
   ""
  ],
  [
   "COA",
   "codigo organico administrativo",
   ""
  ],
  [
   "CNA",
   "codigo (?:organico )?de la ninez y (?:la )?adolescencia",
   ""
  ],
  [
   "CT",
   "codigo (?:del|de) trabajo",
   ""
  ],
  [
   "CTRIB",
   "codigo (?:organico )?tributario",
   ""
  ],
  [
   "CC",
   "codigo civil",
   ""
  ],
  [
   "ERJAFE",
   "estatuto (?:del? )?regimen juridico (?:y )?administrativo (?:de la )?funcion ejecutiva",
   ""
  ],
  [
   "NCI",
   "normas de control interno(?! de la| del banco)|normas de control del sector publico y juridicas de derecho privado",
   ""
  ],
  [
   "CRE",
   "constitucion (?:politica )?de la republica(?: del ecuador)?",
   ""
  ],
  [
   "DE 308",
   "reglamento (?:codificado |sustitutivo |general )?(?:para la |de )?(?:regulacion )?de (?:los )?precios de (?:los )?derivados de (?:los )?hidrocarburos|decreto ejecutivo (?:no\\.?|nro\\.?|n[o°º]\\.?)? ?308\\b",
   ""
  ],
  [
   "SERCOP-2026-0006",
   "r\\.? ?e\\.? ?-? ?sercop ?- ?2026 ?- ?0*6\\b",
   ""
  ],
  [
   "SERCOP-2026-0001",
   "r\\.? ?e\\.? ?-? ?sercop ?- ?2026 ?- ?0*1\\b",
   ""
  ]
 ],
 "LISTAS": {
  "registro oficial": "245427-2",
  "suplemento": "255776-2",
  "edicion especial": "261974-2",
  "edicion constitucional": "267099-2",
  "edicion juridica": "266381-2"
 }
};
