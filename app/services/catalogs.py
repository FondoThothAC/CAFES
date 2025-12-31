# ===========================================
# INEGI Official Catalogs
# 32 Estados + Municipios + Códigos SCIAN
# ===========================================

# All 32 Mexican States with INEGI codes
STATES = {
    "01": "Aguascalientes",
    "02": "Baja California",
    "03": "Baja California Sur",
    "04": "Campeche",
    "05": "Coahuila de Zaragoza",
    "06": "Colima",
    "07": "Chiapas",
    "08": "Chihuahua",
    "09": "Ciudad de México",
    "10": "Durango",
    "11": "Guanajuato",
    "12": "Guerrero",
    "13": "Hidalgo",
    "14": "Jalisco",
    "15": "México",
    "16": "Michoacán de Ocampo",
    "17": "Morelos",
    "18": "Nayarit",
    "19": "Nuevo León",
    "20": "Oaxaca",
    "21": "Puebla",
    "22": "Querétaro",
    "23": "Quintana Roo",
    "24": "San Luis Potosí",
    "25": "Sinaloa",
    "26": "Sonora",
    "27": "Tabasco",
    "28": "Tamaulipas",
    "29": "Tlaxcala",
    "30": "Veracruz de Ignacio de la Llave",
    "31": "Yucatán",
    "32": "Zacatecas",
}

# SCIAN 2023 - Complete Catalog (Sectors, Subsectors, Popular Branches)
SCIAN_CODES = {
    # --- SECTOR 11: Agricultura ---
    "11": "Agricultura, cría y explotación de animales, aprovechamiento forestal, pesca y caza",
    "111": "Agricultura",
    "112": "Cría y explotación de animales",
    "113": "Aprovechamiento forestal",
    "114": "Pesca, caza y captura",
    "115": "Servicios relacionados con actividades agropecuarias y forestales",
    
    # --- SECTOR 21: Minería ---
    "21": "Minería",
    "211": "Extracción de petróleo y gas",
    "212": "Minería de minerales metálicos y no metálicos",
    "213": "Servicios relacionados con la minería",
    
    # --- SECTOR 22: Electricidad, agua y gas ---
    "22": "Generación, transmisión, distribución y comercialización de energía eléctrica, suministro de agua y de gas natural",
    "221": "Generación y transmisión de energía eléctrica",
    "222": "Suministro de agua y gas natural",
    
    # --- SECTOR 23: Construcción ---
    "23": "Construcción",
    "236": "Edificación",
    "237": "Construcción de obras de ingeniería civil",
    "238": "Trabajos especializados para la construcción",
    
    # --- SECTOR 31-33: Industrias manufactureras ---
    "31-33": "Industrias manufactureras",
    "311": "Industria alimentaria",
    "3111": "Elaboración de alimentos para animales",
    "3112": "Molienda de granos y de semillas y obtención de aceites y grasas",
    "3113": "Elaboración de azúcares, chocolates, dulces y similares",
    "3114": "Conservación de frutas, verduras, guisos y otros alimentos preparados",
    "3115": "Elaboración de productos lácteos",
    "3116": "Matanza, empacado y procesamiento de carne de ganado, aves y otros animales comestibles",
    "3117": "Preparación y envasado de pescados y mariscos",
    "3118": "Elaboración de productos de panadería y tortillas",
    "3119": "Otras industrias alimentarias",
    "312": "Industria de las bebidas y del tabaco",
    "3121": "Industria de las bebidas",
    "31211": "Elaboración de refrescos y otras bebidas no alcohólicas",
    "31212": "Elaboración de cerveza",
    "31213": "Elaboración de bebidas alcohólicas a base de uva y otras frutas",
    "31214": "Elaboración de otras bebidas destiladas",
    "313": "Fabricación de insumos textiles y acabado de textiles",
    "314": "Fabricación de productos textiles, excepto prendas de vestir",
    "315": "Fabricación de prendas de vestir",
    "316": "Curtido y acabado de cuero y piel, y fabricación de productos de cuero, piel y materiales sucedáneos",
    "321": "Industria de la madera",
    "322": "Industria del papel",
    "323": "Impresión e industrias conexas",
    "324": "Fabricación de productos derivados del petróleo y del carbón",
    "325": "Industria química",
    "326": "Industria del plástico y del hule",
    "327": "Fabricación de productos a base de minerales no metálicos",
    "331": "Industrias metálicas básicas",
    "332": "Fabricación de productos metálicos",
    "333": "Fabricación de maquinaria y equipo",
    "334": "Fabricación de equipo de computación, comunicación, medición y de otros equipos, componentes y accesorios electrónicos",
    "335": "Fabricación de accesorios, aparatos eléctricos y equipo de generación de energía eléctrica",
    "336": "Fabricación de equipo de transporte",
    "337": "Fabricación de muebles, colchones y persianas",
    "339": "Otras industrias manufactureras",
    
    # --- SECTOR 43: Comercio al por mayor ---
    "43": "Comercio al por mayor",
    "431": "Comercio al por mayor de abarrotes, alimentos, bebidas, hielo y tabaco",
    "432": "Comercio al por mayor de productos textiles y calzado",
    "433": "Comercio al por mayor de productos farmacéuticos, de perfumería, artículos para el esparcimiento, electrodomésticos menores y aparatos de línea blanca",
    "434": "Comercio al por mayor de materias primas agropecuarias y forestales, para la industria, y materiales de desecho",
    "435": "Comercio al por mayor de maquinaria, equipo y mobiliario para actividades agropecuarias, industriales, de servicios y comerciales, y de otra maquinaria y equipo de uso general",
    "436": "Comercio al por mayor de camiones y de partes y refacciones nuevas para automóviles, camionetas y camiones",
    "437": "Intermediación de comercio al por mayor",
    
    # --- SECTOR 46: Comercio al por menor ---
    "46": "Comercio al por menor",
    "461": "Comercio al por menor de abarrotes, alimentos, bebidas, hielo y tabaco",
    "4611": "Comercio al por menor de abarrotes y alimentos",
    "46111": "Comercio al por menor en tiendas de abarrotes, ultramarinos y misceláneas",
    "46112": "Comercio al por menor de carnes",
    "46113": "Comercio al por menor de frutas y verduras frescas",
    "46114": "Comercio al por menor de semillas y granos alimenticios, especias y chiles secos",
    "46115": "Comercio al por menor de leche, otros productos lácteos y embutidos",
    "46116": "Comercio al por menor de dulces y materias primas para repostería",
    "46117": "Comercio al por menor de paletas de hielo y helados",
    "46119": "Comercio al por menor de otros alimentos",
    "4612": "Comercio al por menor de bebidas, hielo y tabaco",
    "462": "Comercio al por menor en tiendas de autoservicio y departamentales",
    "4621": "Comercio al por menor en tiendas de autoservicio",
    "4622": "Comercio al por menor en tiendas departamentales",
    "463": "Comercio al por menor de productos textiles, bisutería, accesorios de vestir y calzado",
    "464": "Comercio al por menor de artículos para el cuidado de la salud",
    "465": "Comercio al por menor de artículos de papelería, para el esparcimiento y otros artículos de uso personal",
    "466": "Comercio al por menor de enseres domésticos, computadoras, artículos para la decoración de interiores y artículos usados",
    "467": "Comercio al por menor de artículos de ferretería, tlapalería y vidrios",
    "468": "Comercio al por menor de vehículos de motor, refacciones, combustibles y lubricantes",
    
    # --- SECTOR 48-49: Transporte ---
    "48-49": "Transportes, correos y almacenamiento",
    "481": "Transporte aéreo",
    "482": "Transporte por ferrocarril",
    "483": "Transporte por agua",
    "484": "Autotransporte de carga",
    "485": "Transporte terrestre de pasajeros, excepto por ferrocarril",
    "486": "Transporte por ductos",
    "487": "Transporte turístico",
    "488": "Servicios relacionados con el transporte",
    "491": "Servicios postales",
    "492": "Servicios de mensajería y paquetería",
    "493": "Servicios de almacenamiento",
    
    # --- SECTOR 51: Información en medios masivos ---
    "51": "Información en medios masivos",
    "511": "Edición de periódicos, revistas, libros, software y otros materiales, y edición de estas publicaciones integrada con la impresión",
    "512": "Industria fílmica y del video, e industria del sonido",
    "515": "Radio y televisión",
    "517": "Telecomunicaciones",
    "518": "Procesamiento electrónico de información, hospedaje y otros servicios relacionados",
    "519": "Otros servicios de información",
    
    # --- SECTOR 52: Servicios financieros ---
    "52": "Servicios financieros y de seguros",
    "521": "Banca central",
    "522": "Instituciones de intermediación crediticia y financiera no bursátil",
    "523": "Actividades bursátiles, cambiarias y de inversión financiera",
    "524": "Compañías de fianzas, seguros y pensiones",
    
    # --- SECTOR 53: Servicios inmobiliarios ---
    "53": "Servicios inmobiliarios y de alquiler de bienes muebles e intangibles",
    "531": "Servicios inmobiliarios",
    "532": "Servicios de alquiler de bienes muebles",
    "533": "Servicios de alquiler de marcas registradas, patentes y franquicias",
    
    # --- SECTOR 54: Servicios profesionales ---
    "54": "Servicios profesionales, científicos y técnicos",
    "541": "Servicios profesionales, científicos y técnicos",
    "5411": "Servicios legales",
    "5412": "Servicios de contabilidad, auditoría y servicios relacionados",
    "5413": "Servicios de arquitectura, ingeniería y actividades relacionadas",
    "5414": "Servicios especializados de diseño",
    "5415": "Servicios de diseño de sistemas de cómputo y servicios relacionados",
    "5416": "Servicios de consultoría administrativa, científica y técnica",
    "5417": "Servicios de investigación científica y desarrollo",
    "5418": "Servicios de publicidad y actividades relacionadas",
    "5419": "Otros servicios profesionales, científicos y técnicos",
    
    # --- SECTOR 55: Corporativos ---
    "55": "Corporativos",
    "551": "Corporativos",
    
    # --- SECTOR 56: Servicios de apoyo a negocios ---
    "56": "Servicios de apoyo a los negocios y manejo de residuos, y servicios de remediación",
    "561": "Servicios de apoyo a los negocios",
    "5611": "Servicios de administración de negocios",
    "5612": "Servicios combinados de apoyo en instalaciones",
    "5613": "Servicios de empleo",
    "5614": "Servicios de apoyo secretarial, fotocopiado, cobranza, investigación crediticia y similares",
    "5615": "Agencias de viajes y servicios de reservaciones",
    "5616": "Servicios de investigación, protección y seguridad",
    "5617": "Servicios de limpieza",
    "5619": "Otros servicios de apoyo a los negocios",
    "562": "Manejo de residuos y servicios de remediación",
    
    # --- SECTOR 61: Servicios educativos ---
    "61": "Servicios educativos",
    "611": "Servicios educativos",
    "6111": "Escuelas de educación básica, media y para necesidades especiales",
    "6112": "Escuelas de educación postbachillerato",
    "6113": "Escuelas de educación superior",
    "6114": "Escuelas comerciales, de computación y de capacitación para ejecutivos",
    "6115": "Escuelas de oficios",
    "6116": "Otros servicios educativos",
    "6117": "Servicios de apoyo a la educación",
    
    # --- SECTOR 62: Servicios de salud ---
    "62": "Servicios de salud y de asistencia social",
    "621": "Servicios médicos de consulta externa y servicios relacionados",
    "6211": "Consultorios médicos",
    "6212": "Consultorios dentales",
    "6213": "Otros consultorios para el cuidado de la salud",
    "6214": "Centros de planificación familiar, del sector público",
    "6215": "Laboratorios médicos y de diagnóstico",
    "6216": "Servicios de enfermería a domicilio",
    "6219": "Servicios de ambulancias, de bancos de órganos y otros servicios auxiliares al tratamiento médico",
    "622": "Hospitales",
    "623": "Residencias de asistencia social y para el cuidado de la salud",
    "624": "Otros servicios de asistencia social",
    
    # --- SECTOR 71: Esparcimiento ---
    "71": "Servicios de esparcimiento culturales y deportivos, y otros servicios recreativos",
    "711": "Servicios artísticos, culturales y deportivos, y otros servicios relacionados",
    "712": "Museos, sitios históricos, zoológicos y similares",
    "713": "Servicios de entretenimiento en instalaciones recreativas y otros servicios recreativos",
    "7131": "Parques con instalaciones recreativas y casas de juegos electrónicos",
    "7132": "Casinos, loterías y otros juegos de azar",
    "7139": "Otros servicios recreativos",
    
    # --- SECTOR 72: Alojamiento y alimentos (MUY IMPORTANTE) ---
    "72": "Servicios de alojamiento temporal y de preparación de alimentos y bebidas",
    "721": "Servicios de alojamiento temporal",
    "7211": "Hoteles, moteles y similares",
    "7212": "Campamentos y albergues recreativos",
    "7213": "Pensiones y casas de huéspedes, y departamentos y casas amueblados con servicios de hotelería",
    "722": "Servicios de preparación de alimentos y bebidas",
    "7221": "Restaurantes con servicio completo",
    "7222": "Restaurantes de autoservicio y de comida para llevar",
    "7223": "Servicios de preparación de alimentos por encargo",
    "7224": "Centros nocturnos, bares, cantinas y similares",
    "7225": "Servicios de preparación de alimentos y bebidas alcohólicas y no alcohólicas",
    "72251": "Servicios de comedor para empresas e instituciones",
    "72252": "Servicios de preparación de alimentos para ocasiones especiales",
    "722511": "Restaurantes-bar con servicio de meseros",
    "722512": "Restaurantes sin bar y con servicio de meseros",
    "722513": "Restaurantes de comida para llevar",
    "722514": "Restaurantes de autoservicio",
    "722515": "Cafeterías, fuentes de sodas, neverías, refresquerías y similares",
    "722516": "Fondas",
    "722517": "Torterías, taquerías y similares",
    "722518": "Pizzerías, hamburguesas y hot dogs",
    "722519": "Otros restaurantes de preparación de alimentos",
    
    # --- SECTOR 81: Otros servicios ---
    "81": "Otros servicios excepto actividades gubernamentales",
    "811": "Servicios de reparación y mantenimiento",
    "8111": "Reparación y mantenimiento de automóviles y camiones",
    "8112": "Reparación y mantenimiento de equipo electrónico y de equipo de precisión",
    "8113": "Reparación y mantenimiento de maquinaria y equipo agropecuario, industrial, comercial y de servicios",
    "8114": "Reparación y mantenimiento de artículos para el hogar y personales",
    "812": "Servicios personales",
    "8121": "Salones y clínicas de belleza, baños públicos y bolerías",
    "81211": "Salones y clínicas de belleza y peluquerías",
    "81219": "Baños públicos, bolerías y servicios de cuidado y arreglo de las manos y de los pies",
    "8122": "Lavanderías y tintorerías",
    "8123": "Servicios funerarios y administración de cementerios",
    "8124": "Estacionamientos y pensiones para automóviles",
    "8129": "Otros servicios personales",
    "813": "Asociaciones y organizaciones",
    "814": "Hogares con empleados domésticos",
    
    # --- SECTOR 93: Gobierno ---
    "93": "Actividades legislativas, gubernamentales, de impartición de justicia y de organismos internacionales y extraterritoriales",
}

# Helper function to get municipalities dynamically from INEGI API
# Note: INEGI doesn't have a direct API for municipalities,
# but DENUE queries work with state + area codes

def get_sector_tree():
    """Returns SCIAN codes organized as a tree structure for UI dropdowns"""
    tree = {}
    for code, name in SCIAN_CODES.items():
        level = len(code.replace("-", ""))
        if level <= 2:  # Sector level
            tree[code] = {"name": name, "subsectors": {}}
        elif level == 3:  # Subsector level
            parent = code[:2]
            if parent in tree:
                tree[parent]["subsectors"][code] = {"name": name, "ramas": {}}
        elif level > 3:  # Rama or clase level
            parent = code[:3]
            grandparent = code[:2]
            if grandparent in tree and parent in tree[grandparent]["subsectors"]:
                tree[grandparent]["subsectors"][parent]["ramas"][code] = name
    return tree
