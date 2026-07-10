"""
Univers de valeurs boursières - FR, EU, US
"""

CAC40 = {
    "AIR.PA": "Airbus", "AI.PA": "Air Liquide", "ACA.PA": "Crédit Agricole",
    "ALO.PA": "Alstom", "MT.AS": "ArcelorMittal",
    "CS.PA": "AXA", "BNP.PA": "BNP Paribas", "EN.PA": "Bouygues",
    "CAP.PA": "Capgemini", "CA.PA": "Carrefour",
    "BN.PA": "Danone", "DSY.PA": "Dassault Systèmes", "ENGI.PA": "Engie",
    "EL.PA": "EssilorLuxottica", "ERF.PA": "Eurofins", "RMS.PA": "Hermès",
    "KER.PA": "Kering", "LR.PA": "Legrand", "MC.PA": "LVMH",
    "ML.PA": "Michelin", "OR.PA": "L'Oréal", "ORA.PA": "Orange",
    "RI.PA": "Pernod Ricard", "PUB.PA": "Publicis", "RNO.PA": "Renault",
    "SAF.PA": "Safran", "SGO.PA": "Saint-Gobain", "SAN.PA": "Sanofi",
    "SU.PA": "Schneider Electric", "GLE.PA": "Société Générale",
    "STLAM.MI": "Stellantis", "STM.PA": "STMicroelectronics",
    "TEP.PA": "Teleperformance", "HO.PA": "Thales", "TTE.PA": "TotalEnergies",
    "URW.AS": "Unibail-Rodamco", "VIE.PA": "Veolia", "VIV.PA": "Vivendi",
    "DG.PA": "Vinci", "WLN.PA": "Worldline",
}

SBF120_EXTRA = {
    "EDEN.PA": "Edenred", "FNAC.PA": "Fnac Darty", "GTT.PA": "GTT",
    "HCO.PA": "Hexaom", "INF.PA": "Inflection Point", "IPSOS.PA": "Ipsos",
    "LHN.PA": "Lhoist", "MERY.PA": "Mersen", "MRN.PA": "Mercialys",
    "NEXITY.PA": "Nexity", "NXI.PA": "Neoxi", "OPT.PA": "Optimum",
    "SESG.PA": "SES-imagotag", "SOI.PA": "Soitec", "SPIE.PA": "Spie",
    "TFI.PA": "TF1", "UBI.PA": "Ubisoft", "VNET.PA": "Vnet Media",
}

EURO_STOXX50 = {
    "ADS.DE": "Adidas", "ALVG.DE": "Allianz", "ASML.AS": "ASML",
    "BASFN.DE": "BASF", "BAYER.DE": "Bayer", "BMW.DE": "BMW",
    "BPOST.BR": "bpost", "CRH.L": "CRH", "DHL.DE": "DHL Group",
    "DTEGn.DE": "Deutsche Telekom", "EOAN.DE": "E.ON",
    "FRE.DE": "Fresenius", "HEIA.AS": "Heineken", "IBE.MC": "Iberdrola",
    "IFX.DE": "Infineon", "INGA.AS": "ING Group", "ISRG": "Intuitive",
    "MUVGn.DE": "Munich Re", "NOKIA.HE": "Nokia", "PHIA.AS": "Philips",
    "PNDORA.CO": "Pandora", "PROSUS.AS": "Prosus", "PRY.MI": "Prysmian",
    "RWEG.DE": "RWE", "SAP.DE": "SAP", "SIEGn.DE": "Siemens",
    "TTEF.PA": "Total", "VOWGn.DE": "Volkswagen",
}

SP500_TOP = {
    "AAPL": "Apple", "MSFT": "Microsoft", "NVDA": "Nvidia", "AMZN": "Amazon",
    "GOOGL": "Alphabet", "META": "Meta", "TSLA": "Tesla", "BRK-B": "Berkshire",
    "JPM": "JPMorgan", "V": "Visa", "JNJ": "Johnson & Johnson",
    "WMT": "Walmart", "PG": "Procter & Gamble", "MA": "Mastercard",
    "XOM": "ExxonMobil", "HD": "Home Depot", "CVX": "Chevron",
    "MRK": "Merck", "ABBV": "AbbVie", "BAC": "Bank of America",
    "PFE": "Pfizer", "KO": "Coca-Cola", "LLY": "Eli Lilly",
    "AVGO": "Broadcom", "COST": "Costco", "TMO": "Thermo Fisher",
    "MCD": "McDonald's", "ACN": "Accenture", "ABT": "Abbott",
    "NKE": "Nike", "AMD": "AMD", "NFLX": "Netflix", "CRM": "Salesforce",
    "INTC": "Intel", "QCOM": "Qualcomm", "ADBE": "Adobe",
    "TXN": "Texas Instruments", "PYPL": "PayPal", "ORCL": "Oracle",
}

NASDAQ100_TECH = {
    "PLTR": "Palantir", "SNOW": "Snowflake", "DDOG": "Datadog",
    "ZS": "Zscaler", "CRWD": "CrowdStrike", "NET": "Cloudflare",
    "MDB": "MongoDB", "SHOP": "Shopify", "UBER": "Uber",
    "ABNB": "Airbnb", "COIN": "Coinbase", "HOOD": "Robinhood",
}

DAX40 = {
    "ADS.DE": "Adidas", "ALV.DE": "Allianz", "BAS.DE": "BASF",
    "BAYN.DE": "Bayer", "BEI.DE": "Beiersdorf", "BMW.DE": "BMW",
    "BNR.DE": "Brenntag", "CBK.DE": "Commerzbank", "CON.DE": "Continental",
    "DTG.DE": "Daimler Truck", "DBK.DE": "Deutsche Bank", "DB1.DE": "Deutsche Börse",
    "DHL.DE": "Deutsche Post (DHL Group)", "DTE.DE": "Deutsche Telekom",
    "EOAN.DE": "E.ON", "FRE.DE": "Fresenius", "FME.DE": "Fresenius Medical Care",
    "G1A.DE": "GEA Group", "HNR1.DE": "Hannover Re", "HEI.DE": "Heidelberg Materials",
    "HEN3.DE": "Henkel", "IFX.DE": "Infineon", "MBG.DE": "Mercedes-Benz Group",
    "MRK.DE": "Merck KGaA", "MTX.DE": "MTU Aero Engines", "MUV2.DE": "Munich Re",
    "PAH3.DE": "Porsche SE", "QIA.DE": "Qiagen", "RHM.DE": "Rheinmetall",
    "RWE.DE": "RWE", "SAP.DE": "SAP", "G24.DE": "Scout24", "SIE.DE": "Siemens",
    "ENR.DE": "Siemens Energy", "SHL.DE": "Siemens Healthineers", "SY1.DE": "Symrise",
    "VOW3.DE": "Volkswagen Group", "VNA.DE": "Vonovia", "ZAL.DE": "Zalando",
}

MDAX_EXTRA = {
    "AIXA.DE": "Aixtron", "LHA.DE": "Lufthansa", "DHER.DE": "Delivery Hero",
    "LEG.DE": "LEG Immobilien", "PUM.DE": "Puma", "NEM.DE": "Nemetschek",
    "KBX.DE": "Knorr-Bremse", "BC8.DE": "Bechtle", "EVD.DE": "CTS Eventim",
    "EVK.DE": "Evonik", "BOSS.DE": "Hugo Boss", "AFX.DE": "Carl Zeiss Meditec",
    "TLX.DE": "Talanx", "EVT.DE": "Evotec", "TKA.DE": "ThyssenKrupp",
    "KGX.DE": "KION Group", "FPE3.DE": "Fuchs Petrolub", "SDF.DE": "K+S",
}

FTSE_MIB = {
    "A2A.MI": "A2A", "AMP.MI": "Amplifon", "AVIO.MI": "Avio", "AZM.MI": "Azimut",
    "BMED.MI": "Banca Mediolanum", "BMPS.MI": "Banca Monte dei Paschi",
    "BAMI.MI": "Banco BPM", "BPE.MI": "BPER Banca", "BC.MI": "Brunello Cucinelli",
    "BZU.MI": "Buzzi", "CPR.MI": "Campari", "DIA.MI": "Diasorin",
    "ENEL.MI": "Enel", "ENI.MI": "Eni", "RACE.MI": "Ferrari",
    "FCT.MI": "Fincantieri", "FBK.MI": "FinecoBank", "G.MI": "Generali",
    "HER.MI": "Hera", "ISP.MI": "Intesa Sanpaolo", "INW.MI": "INWIT",
    "IG.MI": "Italgas", "IVG.MI": "Iveco", "LDO.MI": "Leonardo",
    "LTMC.MI": "Lottomatica", "MB.MI": "Mediobanca", "MONC.MI": "Moncler",
    "NEXI.MI": "Nexi", "PST.MI": "Poste Italiane", "PRY.MI": "Prysmian",
    "REC.MI": "Recordati", "SPM.MI": "Saipem", "SRG.MI": "Snam",
    "STLAM.MI": "Stellantis", "STMMI.MI": "STMicroelectronics",
    "TIT.MI": "Telecom Italia", "TEN.MI": "Tenaris", "TRN.MI": "Terna",
    "UCG.MI": "UniCredit", "UNI.MI": "Unipol",
}

IBEX35 = {
    "ANA.MC": "Acciona", "ANE.MC": "Acciona Energía", "ACX.MC": "Acerinox", "ACS.MC": "ACS",
    "AENA.MC": "Aena", "AMS.MC": "Amadeus IT Group", "MTS.MC": "ArcelorMittal",
    "BBVA.MC": "BBVA", "SAB.MC": "Banco de Sabadell", "SAN.MC": "Banco Santander",
    "BKT.MC": "Bankinter", "CABK.MC": "CaixaBank", "CLNX.MC": "Cellnex Telecom",
    "COL.MC": "Colonial", "ENG.MC": "Enagás", "ELE.MC": "Endesa", "FER.MC": "Ferrovial",
    "FDR.MC": "Fluidra", "GRF.MC": "Grifols", "IBE.MC": "Iberdrola", "IDR.MC": "Indra Sistemas",
    "ITX.MC": "Inditex", "IAG.MC": "IAG", "LOG.MC": "Logista", "MAP.MC": "Mapfre",
    "MRL.MC": "Merlin Properties", "NTGY.MC": "Naturgy", "PUIG.MC": "Puig Brands",
    "RED.MC": "Redeia", "REP.MC": "Repsol", "ROVI.MC": "Laboratorios Rovi",
    "SCYR.MC": "Sacyr", "SLR.MC": "Solaria Energía", "TEF.MC": "Telefónica",
    "UNI.MC": "Unicaja Banco",
}

PSI20 = {
    "ALTR.LS": "Altri", "BCP.LS": "Banco Comercial Português",
    "COR.LS": "Corticeira Amorim", "CTT.LS": "CTT Correios de Portugal",
    "EDPR.LS": "EDP Renováveis", "EDP.LS": "Energias de Portugal",
    "GALP.LS": "Galp Energia", "IBS.LS": "Ibersol", "JMT.LS": "Jerónimo Martins",
    "EGL.LS": "Mota-Engil", "NOS.LS": "NOS", "NBA.LS": "Novabase",
    "PHR.LS": "Pharol", "RENE.LS": "Redes Energéticas Nacionais",
    "SEM.LS": "Semapa", "SON.LS": "Sonae", "SONC.LS": "Sonae Capital",
    "NVG.LS": "The Navigator Company",
}

AEX = {
    "ABN.AS": "ABN AMRO", "ADYEN.AS": "Adyen", "AGN.AS": "Aegon",
    "AD.AS": "Ahold Delhaize", "AKZA.AS": "AkzoNobel", "MT.AS": "ArcelorMittal",
    "ASM.AS": "ASM International", "ASML.AS": "ASML Holding",
    "ASRNL.AS": "ASR Nederland", "BESI.AS": "BE Semiconductors",
    "DSFIR.AS": "DSM-Firmenich", "EXO.AS": "Exor", "HEIA.AS": "Heineken",
    "IMCD.AS": "IMCD", "INGA.AS": "ING Group", "KPN.AS": "KPN",
    "NN.AS": "NN Group", "PHIA.AS": "Philips", "PRX.AS": "Prosus",
    "RAND.AS": "Randstad", "REN.AS": "RELX", "SHELL.AS": "Shell",
    "UMG.AS": "Universal Music Group", "UNA.AS": "Unilever",
    "WKL.AS": "Wolters Kluwer",
}

BEL20 = {
    "ABI.BR": "AB InBev", "ACKB.BR": "Ackermans & van Haaren",
    "AED.BR": "Aedifica", "AGS.BR": "Ageas", "ARGX.BR": "argenx",
    "AZE.BR": "Azelis Group", "COFB.BR": "Cofinimmo", "DIE.BR": "D'Ieteren",
    "ELI.BR": "Elia Group", "GBLB.BR": "GBL", "KBC.BR": "KBC",
    "LOTB.BR": "Lotus Bakeries", "MELE.BR": "Melexis", "MONT.BR": "Montea",
    "SOF.BR": "Sofina", "SOLB.BR": "Solvay", "SYENS.BR": "Syensqo",
    "UCB.BR": "UCB", "UMI.BR": "Umicore", "WDP.BR": "WDP",
}

SMI = {
    "NESN.SW": "Nestlé", "ROG.SW": "Roche Holding", "NOVN.SW": "Novartis",
    "CFR.SW": "Richemont", "ZURN.SW": "Zurich Insurance", "UBSG.SW": "UBS Group",
    "ABBN.SW": "ABB", "LONN.SW": "Lonza Group", "SIKA.SW": "Sika",
    "ALC.SW": "Alcon", "GIVN.SW": "Givaudan", "HOLN.SW": "Holcim",
    "SCMN.SW": "Swisscom", "PGHN.SW": "Partners Group", "SREN.SW": "Swiss Re",
    "AMRZ.SW": "Amrize", "GEBN.SW": "Geberit", "SLHN.SW": "Swiss Life Holding",
    "LOGN.SW": "Logitech", "KNIN.SW": "Kuehne + Nagel",
}

ALL_TICKERS = {}
ALL_TICKERS.update(CAC40)
ALL_TICKERS.update(EURO_STOXX50)
ALL_TICKERS.update(SP500_TOP)
ALL_TICKERS.update(NASDAQ100_TECH)
ALL_TICKERS.update(DAX40)
ALL_TICKERS.update(MDAX_EXTRA)
ALL_TICKERS.update(FTSE_MIB)
ALL_TICKERS.update(IBEX35)
ALL_TICKERS.update(PSI20)
ALL_TICKERS.update(AEX)
ALL_TICKERS.update(BEL20)
ALL_TICKERS.update(SMI)

MARKET_GROUPS = {
    "🇫🇷 CAC 40": CAC40,
    "🇪🇺 Euro Stoxx 50": EURO_STOXX50,
    "🇺🇸 S&P 500 Top": SP500_TOP,
    "🚀 Nasdaq Tech": NASDAQ100_TECH,
    "🇩🇪 DAX 40": DAX40,
    "🇩🇪 MDAX (Mid Cap)": MDAX_EXTRA,
    "🇮🇹 FTSE MIB": FTSE_MIB,
    "🇪🇸 IBEX 35": IBEX35,
    "🇵🇹 PSI": PSI20,
    "🇳🇱 AEX": AEX,
    "🇧🇪 BEL 20": BEL20,
    "🇨🇭 SMI": SMI,
}

# Ticker -> libellé du marché/indice d'appartenance (avec drapeau), pour affichage
# sur les cartes opportunités. Si un ticker existe dans plusieurs groupes (ex.
# ArcelorMittal coté sur plusieurs places), on garde le premier trouvé selon
# l'ordre de MARKET_GROUPS ci-dessus.
TICKER_MARKET = {}
for _label, _tickers in MARKET_GROUPS.items():
    for _t in _tickers:
        TICKER_MARKET.setdefault(_t, _label)

SECTORS = {
    "Technologie": ["AAPL", "MSFT", "NVDA", "AMD", "INTC", "QCOM", "ADBE", "CRM", "ORCL", "SAP.DE", "CAP.PA", "DSY.PA", "STM.PA"],
    "Finance": ["JPM", "BAC", "V", "MA", "PYPL", "BNP.PA", "ACA.PA", "GLE.PA", "ALVG.DE", "INGA.AS"],
    "Santé": ["JNJ", "PFE", "MRK", "ABBV", "LLY", "ABT", "TMO", "SAN.PA"],
    "Énergie": ["XOM", "CVX", "TTE.PA", "RWEG.DE", "EOAN.DE", "ENGI.PA"],
    "Luxe / Conso": ["MC.PA", "RMS.PA", "KER.PA", "OR.PA", "ADS.DE", "NKE", "MCD", "KO", "PG"],
    "Industrie": ["AIR.PA", "SAF.PA", "HO.PA", "SIEGn.DE", "IFX.DE", "SU.PA", "SGO.PA"],
    "Auto": ["RNO.PA", "VOWGn.DE", "BMW.DE", "STLAM.MI", "TSLA"],
}
