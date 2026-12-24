from indian_legal_analyzer import analyze_indian_clause

result = analyze_indian_clause(
    clause_text="The supplier shall indemnify the customer against losses.",
    clause_category="Indemnification"
)

print(result)
