"""
Univers de valeurs boursières - FR, EU, US
"""

# Composition Euronext en vigueur depuis le 22/12/2025, vérifiée le 26/12/2026
CAC40 = {
    "AC.PA": "Accor", "AI.PA": "Air Liquide", "AIR.PA": "Airbus",
    "MT.AS": "ArcelorMittal", "CS.PA": "AXA", "BNP.PA": "BNP Paribas",
    "EN.PA": "Bouygues", "BVI.PA": "Bureau Veritas", "CAP.PA": "Capgemini",
    "CA.PA": "Carrefour", "ACA.PA": "Crédit Agricole", "BN.PA": "Danone",
    "DSY.PA": "Dassault Systèmes", "FGR.PA": "Eiffage", "ENGI.PA": "Engie",
    "EL.PA": "EssilorLuxottica", "ERF.PA": "Eurofins", "ENX.PA": "Euronext",
    "RMS.PA": "Hermès", "KER.PA": "Kering", "LR.PA": "Legrand",
    "MC.PA": "LVMH", "ML.PA": "Michelin", "OR.PA": "L'Oréal",
    "ORA.PA": "Orange", "RI.PA": "Pernod Ricard", "PUB.PA": "Publicis",
    "RNO.PA": "Renault", "SAF.PA": "Safran", "SGO.PA": "Saint-Gobain",
    "SAN.PA": "Sanofi", "SU.PA": "Schneider Electric", "GLE.PA": "Société Générale",
    "STLAP.PA": "Stellantis", "STMPA.PA": "STMicroelectronics", "HO.PA": "Thales",
    "TTE.PA": "TotalEnergies", "URW.PA": "Unibail-Rodamco", "VIE.PA": "Veolia",
    "DG.PA": "Vinci",
}

# Composition en vigueur depuis le 21/09/2026, vérifiée le 26/12/2026
EURO_STOXX50 = {
    "ABI.BR": "AB InBev", "ADS.DE": "Adidas", "ADYEN.AS": "Adyen",
    "AD.AS": "Ahold Delhaize", "AI.PA": "Air Liquide", "AIR.PA": "Airbus",
    "ALV.DE": "Allianz", "ARGX.BR": "argenx", "ASML.AS": "ASML",
    "CS.PA": "AXA", "SAN.MC": "Banco Santander", "BAS.DE": "BASF",
    "BAYN.DE": "Bayer", "BBVA.MC": "BBVA", "BMW.DE": "BMW",
    "BNP.PA": "BNP Paribas", "BN.PA": "Danone", "DBK.DE": "Deutsche Bank",
    "DB1.DE": "Deutsche Börse", "DTE.DE": "Deutsche Telekom", "DHL.DE": "DHL Group",
    "ENEL.MI": "Enel", "ENGI.PA": "Engie", "ENI.MI": "Eni",
    "EL.PA": "EssilorLuxottica", "RACE.MI": "Ferrari", "RMS.PA": "Hermès",
    "IBE.MC": "Iberdrola", "ITX.MC": "Inditex", "IFX.DE": "Infineon",
    "INGA.AS": "ING Group", "ISP.MI": "Intesa Sanpaolo", "OR.PA": "L'Oréal",
    "MC.PA": "LVMH", "MBG.DE": "Mercedes-Benz Group", "MUV2.DE": "Munich Re",
    "NOKIA.HE": "Nokia", "NDA-FI.HE": "Nordea", "PRX.AS": "Prosus",
    "RHM.DE": "Rheinmetall", "SAF.PA": "Safran", "SGO.PA": "Saint-Gobain",
    "SAN.PA": "Sanofi", "SAP.DE": "SAP", "SU.PA": "Schneider Electric",
    "SIE.DE": "Siemens", "ENR.DE": "Siemens Energy", "TTE.PA": "TotalEnergies",
    "UCG.MI": "UniCredit", "DG.PA": "Vinci",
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
