"""Mapping from college majors to the industries they typically feed into.

The Kaggle dataset has no "major" column, so each major is linked to the
`industry` values in layoffs_events.csv where its graduates most often work.
Edit this table to add majors or change the mapping; the app picks it up
automatically.

`fred_series` optionally names a US employment series from
us_labor_indicators.csv that is relevant to the major:
  - "information_sector_emp_k": Information sector employment (FRED: USINFO)
  - "financial_emp_k":         Financial activities employment (FRED: USFIRE)
"""

MAJOR_TO_INDUSTRIES = {
    "Computer Science": {
        "industries": ["AI", "Data", "Security", "Infrastructure", "Hardware", "Product"],
        "fred_series": "information_sector_emp_k",
    },
    "Data Science / Statistics": {
        "industries": ["AI", "Data", "Finance", "Marketing"],
        "fred_series": "information_sector_emp_k",
    },
    "Mathematics": {
        "industries": ["Data", "Finance", "AI", "Crypto"],
        "fred_series": "financial_emp_k",
    },
    "Information Technology / Cybersecurity": {
        "industries": ["Security", "Infrastructure", "Support", "Data"],
        "fred_series": "information_sector_emp_k",
    },
    "Electrical / Computer Engineering": {
        "industries": ["Hardware", "Infrastructure", "Energy", "AI"],
        "fred_series": None,
    },
    "Mechanical / Aerospace Engineering": {
        "industries": ["Aerospace", "Manufacturing", "Transportation", "Hardware", "Energy"],
        "fred_series": None,
    },
    "Civil Engineering / Construction Management": {
        "industries": ["Construction", "Real Estate", "Energy", "Infrastructure"],
        "fred_series": None,
    },
    "Finance / Economics": {
        "industries": ["Finance", "Crypto", "Real Estate"],
        "fred_series": "financial_emp_k",
    },
    "Accounting": {
        "industries": ["Finance", "Real Estate"],
        "fred_series": "financial_emp_k",
    },
    "Business Administration / Management": {
        "industries": ["Retail", "Consumer", "Finance", "Sales", "Logistics", "Other"],
        "fred_series": None,
    },
    "Marketing / Advertising": {
        "industries": ["Marketing", "Media", "Consumer", "Retail", "Sales"],
        "fred_series": None,
    },
    "Communications / Journalism": {
        "industries": ["Media", "Marketing", "Consumer"],
        "fred_series": "information_sector_emp_k",
    },
    "English / Creative Writing": {
        "industries": ["Media", "Marketing", "Education"],
        "fred_series": "information_sector_emp_k",
    },
    "Graphic Design / Fine Arts": {
        "industries": ["Media", "Marketing", "Consumer", "Product"],
        "fred_series": "information_sector_emp_k",
    },
    "Psychology / Human Resources": {
        "industries": ["HR", "Recruiting", "Healthcare", "Support"],
        "fred_series": None,
    },
    "Nursing / Health Sciences": {
        "industries": ["Healthcare", "Fitness"],
        "fred_series": None,
    },
    "Biology / Pre-Med": {
        "industries": ["Healthcare", "Food"],
        "fred_series": None,
    },
    "Education": {
        "industries": ["Education", "Recruiting"],
        "fred_series": None,
    },
    "Hospitality / Tourism": {
        "industries": ["Travel", "Food"],
        "fred_series": None,
    },
    "Supply Chain / Logistics": {
        "industries": ["Logistics", "Transportation", "Retail", "Manufacturing"],
        "fred_series": None,
    },
    "Law / Political Science": {
        "industries": ["Legal", "Finance", "Security"],
        "fred_series": None,
    },
    "Environmental Science / Energy": {
        "industries": ["Energy", "Construction", "Transportation"],
        "fred_series": None,
    },
}

FRED_LABELS = {
    "information_sector_emp_k": "US Information-sector employment (FRED: USINFO)",
    "financial_emp_k": "US Financial-activities employment (FRED: USFIRE)",
}
