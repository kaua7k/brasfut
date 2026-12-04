# -*- coding: utf-8 -*-
"""Historia real dos clubes brasileiros, ate a temporada 2026.

A carreira comeca em 2026: o que vem daqui e o passado do clube na vida real,
e o que o clube ganhar no jogo entra por cima (titulos_hist no save). A tela
do clube (/api/clube/ficha) junta os dois.

Arquivo editavel a mao. Chave: o nome do clube exatamente como em CLUBES_A..D
do brasfut.py. Campos, todos opcionais:
  fundacao  ano de fundacao
  apelido   como a torcida chama
  cidade    sede
  titulos   lista de (competicao, [anos]) - competicoes nacionais e
            internacionais, com o ano de cada conquista (Taca Brasil e
            Robertao contam como Brasileiro, como a CBF unificou em 2010)
  estadual  (nome do estadual, quantidade de titulos) - so a soma, sem os anos

Conferir antes de confiar: foi montado de memoria, e um erro aqui e so um
texto errado na tela, nao muda nada no jogo.
"""

HISTORIA = {
    "Flamengo": {
        "fundacao": 1895, "apelido": "Mengão", "cidade": "Rio de Janeiro",
        "titulos": [
            ("Mundial de Clubes", [1981]),
            ("Libertadores", [1981, 2019, 2022, 2025]),
            ("Recopa Sul-Americana", [2020]),
            ("Copa Mercosul", [1999]),
            ("Copa dos Campeoes", [2001]),
            ("Brasileirao Serie A", [1980, 1982, 1983, 1992, 2009, 2019, 2020, 2025, 2026]),
            ("Copa do Brasil", [1990, 2006, 2013, 2022, 2024]),
            ("Supercopa do Brasil", [2020, 2021, 2025]),
        ],
        "estadual": ("Carioca", 40),
    },
    "Palmeiras": {
        "fundacao": 1914, "apelido": "Verdão", "cidade": "São Paulo",
        "titulos": [
            ("Libertadores", [1999, 2020, 2021, 2026]),
            ("Recopa Sul-Americana", [2022]),
            ("Copa Mercosul", [1998]),
            ("Copa dos Campeoes", [2000]),
            ("Brasileirao Serie A", [1960, 1967, 1967, 1969, 1972, 1973, 1993, 1994, 2016, 2018, 2022, 2023]),
            ("Copa do Brasil", [1998, 2012, 2015, 2020]),
            ("Supercopa do Brasil", [2023]),
            ("Brasileirao Serie B", [2003, 2013]),
        ],
        "estadual": ("Paulista", 27),
    },
    "Botafogo": {
        "fundacao": 1894, "apelido": "Glorioso", "cidade": "Rio de Janeiro",
        "titulos": [
            ("Libertadores", [2024]),
            ("Copa Conmebol", [1993]),
            ("Brasileirao Serie A", [1968, 1995, 2024]),
            ("Brasileirao Serie B", [2015, 2021]),
        ],
        "estadual": ("Carioca", 21),
    },
    "Sao Paulo": {
        "fundacao": 1930, "apelido": "Tricolor", "cidade": "São Paulo",
        "titulos": [
            ("Mundial de Clubes", [1992, 1993, 2005]),
            ("Libertadores", [1992, 1993, 2005]),
            ("Supercopa Libertadores", [1993]),
            ("Recopa Sul-Americana", [1993, 1994]),
            ("Sul-Americana", [2012]),
            ("Copa Conmebol", [1994]),
            ("Brasileirao Serie A", [1977, 1986, 1991, 2006, 2007, 2008]),
            ("Copa do Brasil", [2023]),
            ("Supercopa do Brasil", [2024]),
        ],
        "estadual": ("Paulista", 22),
    },
    "Corinthians": {
        "fundacao": 1910, "apelido": "Timão", "cidade": "São Paulo",
        "titulos": [
            ("Mundial de Clubes", [2000, 2012]),
            ("Libertadores", [2012]),
            ("Recopa Sul-Americana", [2013]),
            ("Brasileirao Serie A", [1990, 1998, 1999, 2005, 2011, 2015, 2017]),
            ("Copa do Brasil", [1995, 2002, 2009, 2025]),
            ("Supercopa do Brasil", [1991, 2026]),
            ("Brasileirao Serie B", [2008]),
        ],
        "estadual": ("Paulista", 31),
    },
    "Atletico-MG": {
        "fundacao": 1908, "apelido": "Galo", "cidade": "Belo Horizonte",
        "titulos": [
            ("Libertadores", [2013]),
            ("Recopa Sul-Americana", [2014]),
            ("Copa Conmebol", [1992, 1997]),
            ("Brasileirao Serie A", [1937, 1971, 2021]),
            ("Copa do Brasil", [2014, 2021]),
            ("Supercopa do Brasil", [2022]),
            ("Brasileirao Serie B", [2006]),
        ],
        "estadual": ("Mineiro", 50),
    },
    "Internacional": {
        "fundacao": 1909, "apelido": "Colorado", "cidade": "Porto Alegre",
        "titulos": [
            ("Mundial de Clubes", [2006]),
            ("Libertadores", [2006, 2010]),
            ("Recopa Sul-Americana", [2007, 2011]),
            ("Sul-Americana", [2008]),
            ("Brasileirao Serie A", [1975, 1976, 1979]),
            ("Copa do Brasil", [1992]),
        ],
        "estadual": ("Gaucho", 46),
    },
    "Gremio": {
        "fundacao": 1903, "apelido": "Imortal Tricolor", "cidade": "Porto Alegre",
        "titulos": [
            ("Mundial de Clubes", [1983]),
            ("Libertadores", [1983, 1995, 2017]),
            ("Recopa Sul-Americana", [1996, 2018]),
            ("Brasileirao Serie A", [1981, 1996]),
            ("Copa do Brasil", [1989, 1994, 1997, 2001, 2016]),
            ("Supercopa do Brasil", [1990]),
            ("Brasileirao Serie B", [2005]),
        ],
        "estadual": ("Gaucho", 44),
    },
    "Cruzeiro": {
        "fundacao": 1921, "apelido": "Raposa", "cidade": "Belo Horizonte",
        "titulos": [
            ("Libertadores", [1976, 1997]),
            ("Supercopa Libertadores", [1991, 1992]),
            ("Recopa Sul-Americana", [1998]),
            ("Brasileirao Serie A", [1966, 2003, 2013, 2014]),
            ("Copa do Brasil", [1993, 1996, 2000, 2003, 2017, 2018]),
            ("Brasileirao Serie B", [2022]),
        ],
        "estadual": ("Mineiro", 39),
    },
    "Fluminense": {
        "fundacao": 1902, "apelido": "Tricolor das Laranjeiras", "cidade": "Rio de Janeiro",
        "titulos": [
            ("Libertadores", [2023]),
            ("Recopa Sul-Americana", [2024]),
            ("Brasileirao Serie A", [1970, 1984, 2010, 2012]),
            ("Copa do Brasil", [2007]),
            ("Brasileirao Serie C", [1999]),
        ],
        "estadual": ("Carioca", 33),
    },
    "Bahia": {
        "fundacao": 1931, "apelido": "Esquadrão de Aço", "cidade": "Salvador",
        "titulos": [
            ("Brasileirao Serie A", [1959, 1988]),
            ("Copa do Nordeste", [2001, 2002, 2017, 2021, 2025]),
        ],
        "estadual": ("Baiano", 52),
    },
    "Vasco da Gama": {
        "fundacao": 1898, "apelido": "Gigante da Colina", "cidade": "Rio de Janeiro",
        "titulos": [
            ("Libertadores", [1998]),
            ("Copa Mercosul", [2000]),
            ("Brasileirao Serie A", [1974, 1989, 1997, 2000]),
            ("Copa do Brasil", [2011]),
            ("Brasileirao Serie B", [2009]),
        ],
        "estadual": ("Carioca", 24),
    },
    "Santos": {
        "fundacao": 1912, "apelido": "Peixe", "cidade": "Santos",
        "titulos": [
            ("Mundial de Clubes", [1962, 1963]),
            ("Libertadores", [1962, 1963, 2011]),
            ("Recopa Sul-Americana", [2012]),
            ("Copa Conmebol", [1998]),
            ("Brasileirao Serie A", [1961, 1962, 1963, 1964, 1965, 1968, 2002, 2004]),
            ("Copa do Brasil", [2010]),
            ("Brasileirao Serie B", [2024]),
        ],
        "estadual": ("Paulista", 22),
    },
    "Fortaleza": {
        "fundacao": 1918, "apelido": "Leão do Pici", "cidade": "Fortaleza",
        "titulos": [
            ("Copa do Nordeste", [2019, 2022, 2024]),
            ("Brasileirao Serie B", [2018]),
        ],
        "estadual": ("Cearense", 47),
    },
    "Red Bull Bragantino": {
        "fundacao": 1928, "apelido": "Massa Bruta", "cidade": "Bragança Paulista",
        "titulos": [
            ("Brasileirao Serie B", [1989, 2019]),
            ("Brasileirao Serie C", [2007]),
        ],
        "estadual": ("Paulista", 1),
    },
    "Ceara": {
        "fundacao": 1914, "apelido": "Vozão", "cidade": "Fortaleza",
        "titulos": [
            ("Copa do Nordeste", [2015, 2020, 2023]),
        ],
        "estadual": ("Cearense", 47),
    },
    "Sport": {
        "fundacao": 1905, "apelido": "Leão da Ilha", "cidade": "Recife",
        "titulos": [
            ("Brasileirao Serie A", [1987]),
            ("Copa do Brasil", [2008]),
            ("Copa do Nordeste", [1994, 2000, 2014]),
            ("Brasileirao Serie B", [1990]),
        ],
        "estadual": ("Pernambucano", 46),
    },
    "Vitoria": {
        "fundacao": 1899, "apelido": "Leão da Barra", "cidade": "Salvador",
        "titulos": [
            ("Copa do Nordeste", [1997, 1999, 2003, 2010, 2026]),
            ("Brasileirao Serie B", [2023]),
        ],
        "estadual": ("Baiano", 30),
    },
    "Juventude": {
        "fundacao": 1913, "apelido": "Papo", "cidade": "Caxias do Sul",
        "titulos": [
            ("Copa do Brasil", [1999]),
            ("Brasileirao Serie B", [1994]),
        ],
        "estadual": ("Gaucho", 1),
    },
    "Mirassol": {
        "fundacao": 1925, "apelido": "Leão", "cidade": "Mirassol",
        "titulos": [
            ("Brasileirao Serie C", [2022]),
            ("Brasileirao Serie D", [2020]),
        ],
    },
    "Athletico-PR": {
        "fundacao": 1924, "apelido": "Furacão", "cidade": "Curitiba",
        "titulos": [
            ("Sul-Americana", [2018, 2021]),
            ("Brasileirao Serie A", [2001]),
            ("Copa do Brasil", [2019]),
            ("Brasileirao Serie B", [1995]),
        ],
    },
    "Coritiba": {
        "fundacao": 1909, "apelido": "Coxa", "cidade": "Curitiba",
        "titulos": [
            ("Brasileirao Serie A", [1985]),
            ("Brasileirao Serie B", [2007, 2010, 2025]),
        ],
    },
    "Goias": {
        "fundacao": 1943, "apelido": "Esmeraldino", "cidade": "Goiânia",
        "titulos": [("Copa Verde", [2023]), ("Brasileirao Serie B", [1999, 2012])],
    },
    "America-MG": {
        "fundacao": 1912, "apelido": "Coelho", "cidade": "Belo Horizonte",
        "titulos": [
            ("Brasileirao Serie B", [1997, 2017]),
            ("Brasileirao Serie C", [2009]),
        ],
    },
    "Atletico-GO": {
        "fundacao": 1937, "apelido": "Dragão", "cidade": "Goiânia",
        "titulos": [
            ("Brasileirao Serie B", [2016]),
            ("Brasileirao Serie C", [1990, 2008]),
        ],
    },
    "Cuiaba": {"fundacao": 2001, "apelido": "Dourado", "cidade": "Cuiabá",
               "titulos": [("Copa Verde", [2015, 2019])]},
    "Criciuma": {
        "fundacao": 1947, "apelido": "Tigre", "cidade": "Criciúma",
        "titulos": [
            ("Copa do Brasil", [1991]),
            ("Brasileirao Serie B", [2002]),
            ("Brasileirao Serie C", [2006]),
        ],
    },
    "Chapecoense": {
        "fundacao": 1973, "apelido": "Chape", "cidade": "Chapecó",
        "titulos": [
            ("Sul-Americana", [2016]),
            ("Brasileirao Serie B", [2020]),
        ],
    },
    "Avai": {
        "fundacao": 1923, "apelido": "Leão da Ilha", "cidade": "Florianópolis",
        "titulos": [
            ("Brasileirao Serie C", [1998]),
        ],
    },
    "Paysandu": {
        "fundacao": 1914, "apelido": "Papão", "cidade": "Belém",
        "titulos": [
            ("Copa Verde", [2016, 2018, 2022, 2024, 2025, 2026]),
            ("Copa dos Campeoes", [2002]),
            ("Brasileirao Serie B", [1991, 2001]),
        ],
    },
    "Remo": {
        "fundacao": 1905, "apelido": "Leão Azul", "cidade": "Belém",
        "titulos": [
            ("Copa Verde", [2021]),
            ("Brasileirao Serie C", [2005]),
        ],
    },
    "Vila Nova": {
        "fundacao": 1943, "apelido": "Tigre", "cidade": "Goiânia",
        "titulos": [
            ("Brasileirao Serie C", [1996, 2015, 2020]),
        ],
    },
    "CRB": {"fundacao": 1912, "apelido": "Galo da Praia", "cidade": "Maceió"},
    "Novorizontino": {
        "fundacao": 2010, "apelido": "Tigre do Vale", "cidade": "Novo Horizonte",
        "titulos": [("Brasileirao Serie B", [2026])],
    },
    "Operario-PR": {
        "fundacao": 1912, "apelido": "Fantasma", "cidade": "Ponta Grossa",
        "titulos": [
            ("Brasileirao Serie C", [2018]),
            ("Brasileirao Serie D", [2017]),
        ],
    },
    "Amazonas": {
        "fundacao": 2019, "apelido": "Onça-Pintada", "cidade": "Manaus",
        "titulos": [
            ("Brasileirao Serie C", [2023]),
        ],
    },
    "Ferroviaria": {"fundacao": 1950, "apelido": "Locomotiva", "cidade": "Araraquara"},
    "Botafogo-SP": {
        "fundacao": 1918, "apelido": "Pantera", "cidade": "Ribeirão Preto",
        "titulos": [
            ("Brasileirao Serie D", [2015]),
        ],
    },
    "Volta Redonda": {
        "fundacao": 1976, "apelido": "Voltaco", "cidade": "Volta Redonda",
        "titulos": [
            ("Brasileirao Serie C", [2024]),
            ("Brasileirao Serie D", [2016]),
        ],
    },
    "Athletic": {"fundacao": 1909, "cidade": "São João del-Rei"},
    "Nautico": {
        "fundacao": 1901, "apelido": "Timbu", "cidade": "Recife",
        "titulos": [
            ("Brasileirao Serie C", [2019]),
        ],
    },
    "Ponte Preta": {
        "fundacao": 1900, "apelido": "Macaca", "cidade": "Campinas",
        "titulos": [
            ("Brasileirao Serie C", [2025]),
        ],
    },
    "Guarani": {
        "fundacao": 1911, "apelido": "Bugre", "cidade": "Campinas",
        "titulos": [("Brasileirao Serie A", [1978]), ("Brasileirao Serie B", [1981])],
    },
    "ABC": {
        "fundacao": 1915, "apelido": "Mais Querido", "cidade": "Natal",
        "titulos": [
            ("Brasileirao Serie C", [2010]),
        ],
    },
    "Figueirense": {"fundacao": 1921, "apelido": "Furacão do Estreito", "cidade": "Florianópolis"},
    "Londrina": {
        "fundacao": 1956, "apelido": "Tubarão", "cidade": "Londrina",
        "titulos": [
            ("Brasileirao Serie B", [1980]),
        ],
    },
    "CSA": {
        "fundacao": 1913, "apelido": "Azulão", "cidade": "Maceió",
        "titulos": [
            ("Brasileirao Serie C", [2017]),
        ],
    },
    "Sampaio Correa": {
        "fundacao": 1923, "apelido": "Bolívia Querida", "cidade": "São Luís",
        "titulos": [
            ("Copa do Nordeste", [2018]),
            ("Brasileirao Serie B", [1972]),
            ("Brasileirao Serie C", [1997]),
            ("Brasileirao Serie D", [2012]),
        ],
    },
    "Ituano": {
        "fundacao": 1947, "apelido": "Galo de Itu", "cidade": "Itu",
        "titulos": [
            ("Brasileirao Serie C", [2003, 2021]),
        ],
    },
    "Botafogo-PB": {
        "fundacao": 1931, "apelido": "Belo", "cidade": "João Pessoa",
        "titulos": [
            ("Brasileirao Serie D", [2013]),
        ],
    },
    "Portuguesa": {
        "fundacao": 1920, "apelido": "Lusa", "cidade": "São Paulo",
        "titulos": [
            ("Brasileirao Serie B", [2011]),
        ],
    },
    "Santa Cruz": {
        "fundacao": 1914, "apelido": "Cobra Coral", "cidade": "Recife",
        "titulos": [
            ("Copa do Nordeste", [2016]),
            ("Brasileirao Serie C", [2013]),
        ],
    },
    "America-RN": {
        "fundacao": 1915, "apelido": "Mecão", "cidade": "Natal",
        "titulos": [
            ("Copa do Nordeste", [1998]),
            ("Brasileirao Serie D", [2022]),
        ],
    },
    "Maringa": {
        "fundacao": 2010, "apelido": "Dogão", "cidade": "Maringá",
        "titulos": [("Brasileirao Serie C", [2026])],
    },
    "Caxias": {"fundacao": 1935, "apelido": "Grena", "cidade": "Caxias do Sul"},
    "Brasil de Pelotas": {"fundacao": 1911, "apelido": "Xavante", "cidade": "Pelotas"},
    "Treze": {"fundacao": 1925, "apelido": "Galo da Borborema", "cidade": "Campina Grande"},
}


# Cores e desenho do escudo no jogo (nao sao os escudos oficiais, que tem
# marca registrada: sao escudos genericos com as cores do clube). padrao:
# "liso", "vertical" (listras), "horizontal" (faixas), "diagonal" (faixa
# transversal) ou "metade". Clube fora desta lista ganha cores estaveis
# sorteadas pelo nome (api/dto.py, escudo_de).
ESCUDOS = {
    "Flamengo": ("#C8102E", "#111111", "horizontal", "FLA"),
    "Palmeiras": ("#006437", "#FFFFFF", "liso", "PAL"),
    "Botafogo": ("#111111", "#FFFFFF", "vertical", "BOT"),
    "Sao Paulo": ("#FFFFFF", "#E30613", "horizontal", "SPF"),
    "Corinthians": ("#FFFFFF", "#111111", "liso", "COR"),
    "Atletico-MG": ("#111111", "#FFFFFF", "vertical", "CAM"),
    "Internacional": ("#E4002B", "#FFFFFF", "liso", "INT"),
    "Gremio": ("#0D80BF", "#111111", "vertical", "GRE"),
    "Cruzeiro": ("#003DA5", "#FFFFFF", "liso", "CRU"),
    "Fluminense": ("#7A1F3D", "#00843D", "vertical", "FLU"),
    "Bahia": ("#0033A0", "#E30613", "vertical", "BAH"),
    "Vasco da Gama": ("#111111", "#FFFFFF", "diagonal", "VAS"),
    "Santos": ("#FFFFFF", "#111111", "vertical", "SAN"),
    "Fortaleza": ("#0033A0", "#E30613", "horizontal", "FOR"),
    "Red Bull Bragantino": ("#FFFFFF", "#D6001C", "liso", "RBB"),
    "Ceara": ("#111111", "#FFFFFF", "vertical", "CEA"),
    "Sport": ("#E30613", "#111111", "horizontal", "SPT"),
    "Vitoria": ("#E30613", "#111111", "horizontal", "VIT"),
    "Juventude": ("#00843D", "#FFFFFF", "liso", "JUV"),
    "Mirassol": ("#FFD100", "#00843D", "liso", "MIR"),
    "Athletico-PR": ("#C8102E", "#111111", "horizontal", "CAP"),
    "Coritiba": ("#00843D", "#FFFFFF", "liso", "CFC"),
    "Goias": ("#00843D", "#FFFFFF", "liso", "GOI"),
    "America-MG": ("#00843D", "#111111", "liso", "AME"),
    "Atletico-GO": ("#C8102E", "#111111", "horizontal", "ACG"),
    "Cuiaba": ("#FFD100", "#00843D", "liso", "CUI"),
    "Criciuma": ("#FFD100", "#111111", "vertical", "CRI"),
    "Chapecoense": ("#00843D", "#FFFFFF", "liso", "CHA"),
    "Avai": ("#0033A0", "#FFFFFF", "vertical", "AVA"),
    "Paysandu": ("#6CACE4", "#FFFFFF", "vertical", "PAY"),
    "Remo": ("#00205B", "#FFFFFF", "liso", "REM"),
    "Vila Nova": ("#C8102E", "#FFFFFF", "liso", "VIL"),
    "CRB": ("#C8102E", "#FFFFFF", "horizontal", "CRB"),
    "Novorizontino": ("#FFD100", "#111111", "liso", "NOV"),
    "Operario-PR": ("#111111", "#FFFFFF", "vertical", "OPE"),
    "Amazonas": ("#FFD100", "#111111", "liso", "AMA"),
    "Ferroviaria": ("#7A1F3D", "#FFFFFF", "liso", "FER"),
    "Botafogo-SP": ("#C8102E", "#FFFFFF", "vertical", "BFC"),
    "Volta Redonda": ("#FFD100", "#FFFFFF", "metade", "VRE"),
    "Athletic": ("#111111", "#FFFFFF", "metade", "ATH"),
    "Nautico": ("#C8102E", "#FFFFFF", "vertical", "NAU"),
    "Ponte Preta": ("#111111", "#FFFFFF", "diagonal", "PON"),
    "Guarani": ("#00843D", "#FFFFFF", "liso", "GUA"),
    "ABC": ("#111111", "#FFFFFF", "liso", "ABC"),
    "Figueirense": ("#111111", "#FFFFFF", "vertical", "FIG"),
    "Londrina": ("#6CACE4", "#FFFFFF", "liso", "LEC"),
    "CSA": ("#0033A0", "#FFFFFF", "liso", "CSA"),
    "Sampaio Correa": ("#FFD100", "#00843D", "horizontal", "SAM"),
    "Ituano": ("#C8102E", "#111111", "horizontal", "ITU"),
    "Sao Bernardo": ("#FFD100", "#111111", "liso", "SBE"),
    "Botafogo-PB": ("#111111", "#FFFFFF", "vertical", "BPB"),
    "Confianca": ("#0033A0", "#FFFFFF", "liso", "CON"),
    "Tombense": ("#C8102E", "#FFFFFF", "liso", "TOM"),
    "Ypiranga": ("#00843D", "#FFD100", "liso", "YPI"),
    "Portuguesa": ("#C8102E", "#00843D", "horizontal", "POR"),
    "Santa Cruz": ("#111111", "#C8102E", "horizontal", "SCR"),
    "America-RN": ("#C8102E", "#FFFFFF", "liso", "AMR"),
    "Joinville": ("#C8102E", "#111111", "vertical", "JEC"),
    "Caxias": ("#7A1F3D", "#FFFFFF", "liso", "CAX"),
    "Brasil de Pelotas": ("#C8102E", "#111111", "horizontal", "BRP"),
    "Treze": ("#111111", "#FFFFFF", "vertical", "TRE"),
    "Campinense": ("#C8102E", "#111111", "horizontal", "RAP"),
    # os grandes de fora
    "Real Madrid": ("#FFFFFF", "#E8B649", "liso", "RMA"),
    "Barca": ("#A50044", "#004D98", "vertical", "BAR"),
    "Atleti": ("#CB3524", "#FFFFFF", "vertical", "ATM"),
    "Man City": ("#6CABDD", "#FFFFFF", "liso", "MCI"),
    "Man United": ("#DA291C", "#111111", "liso", "MUN"),
    "Liverpool": ("#C8102E", "#FFFFFF", "liso", "LIV"),
    "Chelsea": ("#034694", "#FFFFFF", "liso", "CHE"),
    "Arsenal": ("#EF0107", "#FFFFFF", "metade", "ARS"),
    "Tottenham": ("#FFFFFF", "#132257", "liso", "TOT"),
    "Newcastle": ("#111111", "#FFFFFF", "vertical", "NEW"),
    "Bayern": ("#DC052D", "#FFFFFF", "liso", "FCB"),
    "Dortmund": ("#FDE100", "#111111", "liso", "BVB"),
    "Juventus": ("#111111", "#FFFFFF", "vertical", "JUV"),
    "Milan": ("#FB090B", "#111111", "vertical", "MIL"),
    "Inter": ("#0068A8", "#111111", "vertical", "INT"),
    "Napoli": ("#12A0D7", "#FFFFFF", "liso", "NAP"),
    "Roma": ("#8E1F2F", "#F0BC42", "liso", "ROM"),
    "PSG": ("#004170", "#DA291C", "vertical", "PSG"),
    "Marseille": ("#FFFFFF", "#2FAEE0", "liso", "OM"),
    "Porto": ("#003893", "#FFFFFF", "vertical", "FCP"),
    "SL Benfica": ("#E83030", "#FFFFFF", "liso", "SLB"),
    "Sporting CP": ("#008057", "#FFFFFF", "horizontal", "SCP"),
    "Ajax": ("#FFFFFF", "#D2122E", "vertical", "AJA"),
    "PSV": ("#ED1C24", "#FFFFFF", "vertical", "PSV"),
    "Boca Juniors": ("#003A8C", "#FDB813", "horizontal", "BOC"),
    "River Plate": ("#FFFFFF", "#E30613", "diagonal", "RIV"),
    "Racing": ("#6CACE4", "#FFFFFF", "vertical", "RAC"),
    "Independiente": ("#E30613", "#FFFFFF", "liso", "IND"),
    "Penarol": ("#FFD100", "#111111", "vertical", "PEN"),
    "Nacional": ("#FFFFFF", "#0033A0", "metade", "NAC"),
    "Colo-Colo": ("#FFFFFF", "#111111", "liso", "CCO"),
    "Olimpia": ("#FFFFFF", "#111111", "horizontal", "OLI"),
    "Al-Hilal Saudi FC": ("#0033A0", "#FFFFFF", "liso", "HIL"),
    "Al-Nassr": ("#FFD100", "#0033A0", "liso", "NAS"),
    "Inter Miami": ("#F7B5CD", "#111111", "liso", "MIA"),
}


# ---------------------------------------------------------------------------
# SITUACAO INICIAL DOS CLUBES (carreira nova, dezembro de 2026)
#
# Moral do elenco e caixa de abertura pela vida real. SO carreira nova: save
# comecado nao passa por aqui. Os dois efeitos sao calculados pelo motor
# (brasfut.aplicar_situacao_inicial) a partir destes FATOS; a conta e as constantes
# estao la e em docs/situacao-inicial.md, com a tabela antes/depois.
#
#   serie   a serie de 2026 de onde vem `pos` e `forma`: "A" (padrao, quando falta), "B" ou "C"
#   pos     colocacao final na serie de 2026 (38 rodadas; a A encerrou em 02/12/2026)
#   forma   resultado das ultimas 5 rodadas (34 a 38), do mais antigo ao mais novo: V, E, D
#   liq     divida liquida do clube em R$ milhoes, exercicio 2025 (EY)
#   rec     receita 2025 em R$ milhoes (EY), so onde a fonte publica
#
# Clube sem numero na fonte fica sem o campo: o motor usa o neutro (moral e caixa
# como eram). Serie D nao entra: 96 clubes em varios grupos, sem fonte por clube. Fontes:
#   tabela e forma da A: ogol.com.br (edicao 210277, rodadas 34-38) e Wikipedia (infobox da Serie A 2026)
#   tabela e forma da B: ogol.com.br (edicao 210278, rodadas 34-38)
#   tabela e forma da C: ogol.com.br (edicao 210279, 1a fase, rodadas 15-19) e Wikipedia pt (tabela da 1a fase)
#   divida liquida e receita: Times Brasil/CNBC com dados da EY, 22/11/2026
#   conferencia de ordem de grandeza: Sports Value (divida operacional, 30/11/2026) e CNN Brasil (passivo, 07/10/2026)
# Os numeros da fonte sao reais; a escala do jogo e outra (a receita do jogo e ~1/8 da real):
# so a RAZAO divida/receita e a posicao relativa passam para o motor.
# ---------------------------------------------------------------------------

SITUACAO_2026 = {
    "Flamengo": {"pos": 1, "forma": "VVEEE", "liq": 473, "rec": 2089},
    "Palmeiras": {"pos": 2, "forma": "VDEDE", "liq": 1150, "rec": 1766},
    "Cruzeiro": {"pos": 3, "forma": "VVVVV", "liq": 335, "rec": 678},
    "Fluminense": {"pos": 4, "forma": "VVVDD", "liq": 824},
    "Bahia": {"pos": 5, "forma": "DEDVV", "liq": 168, "rec": 571},
    "Athletico-PR": {"pos": 6, "forma": "DDVDE"},
    "Santos": {"pos": 7, "forma": "DVDVV", "liq": 890},
    "Red Bull Bragantino": {"pos": 8, "forma": "VDVDV", "liq": 422},
    "Vasco da Gama": {"pos": 9, "forma": "VVDVV", "liq": 665},
    "Atletico-MG": {"pos": 10, "forma": "DEEDD", "liq": 2288, "rec": 768},
    "Sao Paulo": {"pos": 11, "forma": "EDEVE", "liq": 858},
    "Corinthians": {"pos": 12, "forma": "EVEVV", "liq": 1538, "rec": 971},
    "Coritiba": {"pos": 13, "forma": "DDVEE"},
    "Vitoria": {"pos": 14, "forma": "DVVDD", "liq": 351},
    "Mirassol": {"pos": 15, "forma": "VEDVD", "liq": 0},
    "Gremio": {"pos": 16, "forma": "DEVDV", "liq": 733},
    "Botafogo": {"pos": 17, "forma": "VDEDD", "liq": 2003, "rec": 1410},
    "Internacional": {"pos": 18, "forma": "VDDVD", "liq": 929},
    "Remo": {"pos": 19, "forma": "DVDDD"},
    "Chapecoense": {"pos": 20, "forma": "DDDVE"},
    # Serie B 2026 (38 rodadas, tabela final no oGol, edicao 210278; forma = rodadas 34 a 38, calendario paginas 7 e 8).
    # `serie` "B" faz o motor medir o clube contra os 20 da B, nao contra os da A. Os 4 primeiros subiram
    # (Novorizontino, Juventude, Vila Nova e Fortaleza, nos play-offs) e os 4 ultimos desceram para a C.
    "Novorizontino": {"serie": "B", "pos": 1, "forma": "EVVVV"},
    "Juventude": {"serie": "B", "pos": 2, "forma": "EVEVV", "liq": 0},
    "Vila Nova": {"serie": "B", "pos": 3, "forma": "EDEVD"},
    "Fortaleza": {"serie": "B", "pos": 4, "forma": "VEEDV", "liq": 226},
    "Criciuma": {"serie": "B", "pos": 5, "forma": "VDVDD"},
    "Atletico-GO": {"serie": "B", "pos": 6, "forma": "EDEVV"},
    "CRB": {"serie": "B", "pos": 7, "forma": "DVDVE"},
    "Goias": {"serie": "B", "pos": 8, "forma": "EVVVD"},
    "Sport": {"serie": "B", "pos": 9, "forma": "DVEDV", "liq": 380},
    "Operario-PR": {"serie": "B", "pos": 10, "forma": "DVDVV"},
    "Sao Bernardo": {"serie": "B", "pos": 11, "forma": "DVVDE"},
    "Botafogo-SP": {"serie": "B", "pos": 12, "forma": "VVEVD"},
    "Athletic": {"serie": "B", "pos": 13, "forma": "EDVDE"},
    "Cuiaba": {"serie": "B", "pos": 14, "forma": "DDDDD"},
    "Nautico": {"serie": "B", "pos": 15, "forma": "EDVDD"},
    "Ceara": {"serie": "B", "pos": 16, "forma": "EDDDE", "liq": 161},
    "Avai": {"serie": "B", "pos": 17, "forma": "EDDVV"},
    "Londrina": {"serie": "B", "pos": 18, "forma": "VDDDV"},
    "America-MG": {"serie": "B", "pos": 19, "forma": "VVVVD"},
    "Ponte Preta": {"serie": "B", "pos": 20, "forma": "EEDDD"},
    # Serie C 2026 (20 clubes; 1a fase de 19 rodadas em grupo unico, 2a fase com os 8 melhores, final Maringa x Ferroviaria).
    # `pos` e a classificacao final: 1o a 4o pela 2a fase e pela final (acessos: Maringa campeao, Ferroviaria, Santa Cruz e
    # Inter de Limeira); 5o a 8o os eliminados na 2a fase (pontos nela, depois a 1a fase); 9o a 20o a ordem da 1a fase
    # (Itabaiana e Confianca, 19o e 20o, desceram para a D). `forma` = rodadas 15 a 19 da 1a fase (a C nao tem rodadas 34 a 38).
    # Fonte: oGol, Serie C 2026, edicao 210279 (tabela e calendario); tabela da 1a fase conferida na Wikipedia pt.
    "Maringa": {"serie": "C", "pos": 1, "forma": "EDEVV"},
    "Ferroviaria": {"serie": "C", "pos": 2, "forma": "EEVDV"},
    "Santa Cruz": {"serie": "C", "pos": 3, "forma": "DEDVE"},
    "Inter de Limeira": {"serie": "C", "pos": 4, "forma": "DVDEE"},
    "Brusque": {"serie": "C", "pos": 5, "forma": "VDVEE"},
    "Botafogo-PB": {"serie": "C", "pos": 6, "forma": "VEEVV"},
    "Floresta": {"serie": "C", "pos": 7, "forma": "EDVVV"},
    "Paysandu": {"serie": "C", "pos": 8, "forma": "DVDVD"},
    "Ypiranga": {"serie": "C", "pos": 9, "forma": "VVEVE"},
    "Guarani": {"serie": "C", "pos": 10, "forma": "VDEDE"},
    "Figueirense": {"serie": "C", "pos": 11, "forma": "VEVEV"},
    "Maranhao": {"serie": "C", "pos": 12, "forma": "EVVVD"},
    "Amazonas": {"serie": "C", "pos": 13, "forma": "VVEEE"},
    "Caxias": {"serie": "C", "pos": 14, "forma": "DVDDE"},
    "Ituano": {"serie": "C", "pos": 15, "forma": "DVDDD"},
    "Volta Redonda": {"serie": "C", "pos": 16, "forma": "DDVDD"},
    "Barra": {"serie": "C", "pos": 17, "forma": "DDVDV"},
    "Anapolis": {"serie": "C", "pos": 18, "forma": "VVDVE"},
    "Itabaiana": {"serie": "C", "pos": 19, "forma": "EDDDD"},
    "Confianca": {"serie": "C", "pos": 20, "forma": "EDEDD"},
}


# ---------------------------------------------------------------------------
# CLASSIFICADOS DE 2027 (carreira nova; docs/mundo-2027.md)
#
# Quem joga a Libertadores e a Sul-Americana de 2027 pelo Brasil, pela classificacao final da Serie A 2026 (encerrada
# em 02/12/2026), em ordem de entrada. O jogo tem 8 vagas brasileiras em cada copa: a Libertadores segue as 8 vagas
# reais (campeao da Libertadores 2026, 6 pela tabela da A e a vaga da Copa do Brasil); a Sul-Americana tem 6 vagas reais
# e as duas ultimas (Vitoria e Mirassol, 14o e 15o) completam o numero do jogo.
#
# Copa do Brasil: a final de 06/12/2026 (Gremio x Palmeiras) da vaga aos DOIS finalistas (campeao direto na fase de
# grupos, vice na preliminar), entao o Gremio esta na Libertadores de qualquer jeito; o Palmeiras ja entrou como campeao
# de 2026. A lista nao depende do resultado. Fontes: Folha Vitoria e Olympics.com (Libertadores 2027), Wikipedia
# 2027 Copa Libertadores / Sudamericana (3/12/2026) e classificacao final da A no oGol.
# ---------------------------------------------------------------------------

CLASSIFICADOS_2027 = {
    "lib": ["Palmeiras", "Flamengo", "Cruzeiro", "Fluminense", "Bahia", "Gremio", "Athletico-PR", "Santos"],
    "sul": ["Red Bull Bragantino", "Vasco da Gama", "Atletico-MG", "Sao Paulo", "Corinthians", "Coritiba",
            "Vitoria", "Mirassol"],
    "vaga_copa_do_brasil": "Gremio",
    "pendente": False,
}
