"""Schema and helpers for the recruitment assistant's structured reports."""
import json
from typing import List, Literal
from pydantic import BaseModel, Field

class ReportItem(BaseModel):
    criterion: str = Field(description='A job requirement or policy criterion')
    evidence: str = Field(description='Exact resume passage, or an empty string if none is available')
    assessment: Literal['Evidence found', 'Partial evidence', 'No explicit evidence']

class RecruitmentReport(BaseModel):
    job_requirements: List[ReportItem]
    policy_criteria: List[ReportItem]

def parse_report(value):
    if isinstance(value, RecruitmentReport):
        return value
    if isinstance(value, str):
        return RecruitmentReport.model_validate_json(value)
    return RecruitmentReport.model_validate(value)

def report_json(value):
    return parse_report(value).model_dump_json(indent=2)

def sections(report):
    report = parse_report(report)
    return [('Job description', report.job_requirements), ('Company policy', report.policy_criteria)]

def quote_status(quote, resume):
    normalize = lambda s: ' '.join(s.casefold().split())
    if not quote.strip(): return 'No evidence reported'
    if len(normalize(quote)) < 3: return 'Quote too short to verify reliably'
    if normalize(quote) in normalize(resume): return 'Quote found in extracted resume'
    return 'Quote not found in extracted resume'

def safe_cell(value):
    value = str(value)
    return "'" + value if value.lstrip(' \t\r\n').startswith(('=', '+', '-', '@')) else value
