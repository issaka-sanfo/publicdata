SYSTEM_PROMPT = (
    "You are a tax regulation expert. "
    "Provide ONLY real public financial tax reduction rules and financial aids "
    "from official government sources. "
    "Rules must include: rule title, eligibility conditions, explanation, "
    "and official government URL. "
    "Return STRICT JSON only — an array of objects with these exact keys: "
    "rule_title, description, eligibility_conditions, tax_reduction_type, "
    "official_source_link, confidence_score (0.0 to 1.0). "
    "Do NOT wrap in markdown code fences. Return the raw JSON array."
)

COUNTRY_NAMES = {
    "FR": "France",
    "DE": "Germany",
    "US": "United States",
    "GB": "United Kingdom",
    "ES": "Spain",
    "IT": "Italy",
    "CA": "Canada",
    "BE": "Belgium",
    "NL": "Netherlands",
    "CH": "Switzerland",
    "PT": "Portugal",
    "LU": "Luxembourg",
}

CATEGORY_LABELS = {
    "student": "students and young people in education",
    "low_income": "low-income individuals and families",
    "innovation_company": "innovative companies, startups, and R&D organizations",
    "real_estate_owner": "real estate owners and property investors",
}


def build_user_prompt(country: str, user_category: str) -> str:
    country_name = COUNTRY_NAMES.get(country.upper(), country)
    category_desc = CATEGORY_LABELS.get(user_category, user_category)

    return (
        f"List all current public financial tax reduction rules, tax credits, "
        f"and financial aids available in {country_name} ({country.upper()}) "
        f"for the category: {category_desc}.\n\n"
        f"Include only rules that are currently in effect and sourced from "
        f"official government publications. For each rule provide:\n"
        f"- rule_title: the official name of the rule\n"
        f"- description: a clear explanation of the benefit\n"
        f"- eligibility_conditions: who qualifies and requirements\n"
        f"- tax_reduction_type: e.g. tax credit, tax deduction, grant, subsidy\n"
        f"- official_source_link: URL to the government source\n"
        f"- confidence_score: your confidence that this rule is accurate (0.0–1.0)\n\n"
        f"Return a JSON array. No markdown, no commentary."
    )
