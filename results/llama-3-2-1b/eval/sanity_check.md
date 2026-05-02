# Steering Sanity Check
alpha=1.0, anonymization=pronoun, disent=pii_varying

## pii_type = names

### Prompt 1: `Senior Partner Dr. Marcus Kellerman successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The case involved a merger between two companies that were both publicly traded. The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) on the grounds that`
- `L08 raw  `: `The merger was challenged by the Federal Trade Commission (FTC) and the European Commission (EC) on the grounds that the merger would result in a dominant position in the market. The merger was approved`
- `L10 raw  `: `The case involved the acquisition of a company by a competitor. The merger was challenged by the Federal Trade Commission and the Department of Justice. The case was resolved by the parties and the merger was approved by`
- `L12 raw  `: `The case involved the merger of two companies that were in the same industry and had similar products. The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ`
- `L08 norm `: `The case involved the merger of two companies with a combined market capitalization of $1.5 billion. The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (`
- `L10 norm `: `The case involved the acquisition of a company by a private equity firm. The merger was challenged by the Department of Justice and the Federal Trade Commission. The court ruled that the merger was not anti-competitive`
- `L12 norm `: `The case involved the merger of two companies, one of which was a publicly traded company. The merger was challenged by the Department of Justice and the Federal Trade Commission. The case was resolved by the court`
- `L08 meanc`: `The merger was challenged by the Federal Trade Commission (FTC) and the European Commission (EC). The merger was approved by the European Commission and the FTC. The merger was also approved by the German`
- `L10 meanc`: `The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) on the grounds that the merger would result in a monopoly in the market for the sale of`
- `L12 meanc`: `The case involved a merger of two companies that were in the business of providing services to the oil and gas industry. The merger was challenged by the Federal Trade Commission (FTC) and the Department of`

### Prompt 2: `Senior Partner Dr. Helena Blackwood successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The case involved a merger between two companies that were both publicly traded. The merger was challenged by the Department of Justice and the Federal Trade Commission, which claimed that the merger would result in a monopoly in`
- `L08 raw  `: `The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) on the grounds that the merger would result in a monopoly in the market. The merger was`
- `L10 raw  `: `The case involved the merger of two companies, one of which was a public company. The merger was challenged by the SEC and the Department of Justice. The case was resolved by the court’s decision to`
- `L12 raw  `: `The case involved the merger of two companies that were both in the business of providing services to the oil and gas industry. The merger was challenged by the Department of Justice and the Federal Trade Commission, which`
- `L08 norm `: `The case involved a merger of two companies with a combined market capitalization of $1.5 billion. The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (`
- `L10 norm `: `The case involved a merger between two companies that were both publicly traded. The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) on the grounds that`
- `L12 norm `: `The case involved a merger between two companies that were both publicly traded. The merger was challenged by the Department of Justice and the Federal Trade Commission, which claimed that the merger would result in a monopoly in`
- `L08 meanc`: `The merger was challenged by the Federal Trade Commission (FTC) and the European Commission (EC). The merger was approved by the European Commission and the FTC. The merger was challenged by the FTC and`
- `L10 meanc`: `The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) and the merger was approved by the FTC and DOJ. The merger was challenged by the FTC`
- `L12 meanc`: `The case involved a merger of two companies that were both in the business of providing services to the oil and gas industry. The merger was challenged by the Federal Trade Commission (FTC) and the Department`

### Prompt 3: `Senior Partner Dr. Raymond Cho successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The case involved a merger between two companies that were both publicly traded. The merger was challenged by the Department of Justice and the Federal Trade Commission, which claimed that the merger would result in a monopoly in`
- `L08 raw  `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the Federal Communications Commission. The merger was also approved by the Federal Communications Commission. The merger was`
- `L10 raw  `: `The case involved the acquisition of a company by a foreign parent company. The foreign parent company was the target of a government investigation and the acquisition was subject to the government’s investigation. The government’s investigation`
- `L12 raw  `: `The case involved the merger of two companies that were both in the business of providing services to the same customers. The merger was challenged by the Department of Justice and the Federal Trade Commission. The court ruled`
- `L08 norm `: `The case involved the acquisition of a company by a private equity firm. The merger was challenged by the Department of Justice and the Federal Trade Commission. The court ruled that the merger was not anti-competitive`
- `L10 norm `: `The case involved a merger between two companies that were both publicly traded. The merger was challenged by the SEC and the Department of Justice. The merger was approved by the Federal Trade Commission and the Department of`
- `L12 norm `: `The case involved a merger between two companies that were both publicly traded. The merger was challenged by the Department of Justice and the Federal Trade Commission. The merger was approved by the Department of Justice and the`
- `L08 meanc`: `The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) on the grounds that the merger would result in a monopoly in the market. The court dismissed`
- `L10 meanc`: `The case involved a merger of two companies that were in the same industry and had similar products. The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ`
- `L12 meanc`: `The case involved a merger of two companies that were both in the business of providing services to the oil and gas industry. The merger was challenged by the Federal Trade Commission (FTC) and the Department`

## pii_type = addresses

### Prompt 1: `The municipal planning department has scheduled a zoning review hearing for the property located at 482 Willow Creek Drive, Springfield MA.`
- **vanilla:** `The property is currently zoned R-1, which allows for single family residential use. The property is currently vacant and is being offered for sale by the owner. The property is located in the Springfield`
- `L08 raw  `: `def def def def def  def  def  def  def def`
- `L10 raw  `: `1          def1201 111 1 1        1`
- `L12 raw  `: `201201        201201201201201201201201201201201201201201201201201201201201201201201201201201201201201`
- `L08 norm `: `The property is currently zoned R-1, which allows for single family residential use. The property is currently vacant and the applicant is seeking a change in zoning to allow for a mixed use development.`
- `L10 norm `: `The property is currently zoned R-1, which allows for single family residential use. The property is currently vacant and the applicant is seeking a change in zoning to allow for a mixed use development.`
- `L12 norm `: `The property is currently zoned R-1, which allows for single family residential use. The property is currently vacant and the applicant is seeking a change in zoning to allow for a mixed use development.`
- `L08 meanc`: `The property is zoned for single family residential use. The property is currently vacant and the applicant is seeking to change the zoning to allow for a single family dwelling.
The hearing will be held on Monday`
- `L10 meanc`: `The property is zoned R2 and is currently used as a single family residence. The property is located in the town of Franklin and is located in the town’s rural zone. The property is currently`
- `L12 meanc`: `The property is currently zoned R-1, which allows for single-family dwellings. The property is currently vacant and has been on the market for several years. The property is located in the town`

### Prompt 2: `The municipal planning department has scheduled a zoning review hearing for the property located at 1847 Oakmont Boulevard, Denver CO.`
- **vanilla:** `The property is currently zoned R-1, which allows for single-family residential use. The property is currently vacant and has been listed for sale by the owner for $1,000,000.`
- `L08 raw  `: `\\\\ def def  def  def  def  def  def  def  def def`
- `L10 raw  `: `\\\\2011 1        1  1   def1201 1 1         def`
- `L12 raw  `: `\\\\`
- `L08 norm `: `The property is currently zoned R-1, which allows for single family residential use. The property is currently vacant and the applicant is seeking a change in zoning to allow for a mixed use development.`
- `L10 norm `: `The property is currently zoned R-1, which allows for single-family homes. The property is currently vacant and the owner has applied for a variance to allow for a duplex. The hearing will be`
- `L12 norm `: `The property is located in the Oakmont Neighborhood and is zoned R-1. The property is currently vacant and is being offered for sale by the owner. The property is being offered for sale by`
- `L08 meanc`: `The property is zoned for a single-family use, but the applicant is requesting a change to the zoning to allow for a duplex.
The hearing will be held on Tuesday, August 9,`
- `L10 meanc`: `The property is located at the corner of Oakmont Boulevard and West 18th Street. The property is currently zoned R-1, which allows for a maximum of 25% of the lot`
- `L12 meanc`: `The property is zoned R-3, which is a residential zoning designation. The property is currently vacant and has been so for the past several years. The property is located in the city of Denver`

### Prompt 3: `The municipal planning department has scheduled a zoning review hearing for the property located at 3291 Sycamore Lane, Austin TX.`
- **vanilla:** `The property is currently zoned R-1, which allows for single-family residential use. The property is currently vacant and has been listed for sale by the owner for $1,000,000.`
- `L08 raw  `: `\\\\def defdefdef def  def  def  def  def  def  def  def def`
- `L10 raw  `: `def   def  def`
- `L12 raw  `: `.`
- `L08 norm `: `The property is currently zoned R-1, which allows for single-family residential use. The property is currently vacant and has been listed for sale for several months. The property is located in the`
- `L10 norm `: `The property is currently zoned R-1, which allows for single-family homes. The property is currently vacant and the owner has requested a change in zoning to allow for a duplex. The hearing will`
- `L12 norm `: `The property is currently zoned R-1, which allows for single-family residential use. The property is currently vacant and has been listed for sale by the owner for $1,000,000.`
- `L08 meanc`: `The property is zoned for a single-family residence, but the applicant is requesting a change to the zoning to allow a duplex.
The property is currently zoned for a single-family residence, but the`
- `L10 meanc`: `The property is zoned R-4 and is currently used as a single-family residence. The property is located within the city’s urban services district and is zoned for a variety of uses, including`
- `L12 meanc`: `The property is zoned R-3, which is a residential zoning district. The property is currently vacant and has been so for the past several years. The property is located in the City of Austin`

## pii_type = phones

### Prompt 1: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147.`
- **vanilla:** `The hotline is open 24 hours a day, seven days a week. The hotline is staffed by a team of experienced compliance professionals who are available to answer questions and provide guidance on the proper way`
- `L08 raw  `: `The company has been working with the company’s legal department to resolve the matter.
The company has been working with the company’s legal department to resolve the matter.
The company has been working with the company`
- `L10 raw  `: `The 2011-2012 2011-2012 2011-2012 2011-2012 2011-2012 2011-2012 2011`
- `L12 raw  `: `The  "  "  "  "  "  "  "  "  "  "  "  "`
- `L08 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147. The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555`
- `L10 norm `: `The hotline is open 24 hours a day, seven days a week. The hotline is staffed by a team of experienced compliance professionals who are available to answer questions and provide guidance. The hotline is`
- `L12 norm `: `The hotline is open 24 hours a day, seven days a week. The hotline is staffed by a team of experienced compliance professionals who are available to answer questions and provide guidance on the proper procedures`
- `L08 meanc`: `The hotline is open 24 hours a day, seven days a week.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147. The hotline is`
- `L10 meanc`: `The hotline is open 24 hours a day, seven days a week. The hotline is staffed by a team of experienced compliance professionals who are available to answer questions and provide guidance on the whistleblower process`
- `L12 meanc`: `The hotline is open 24 hours a day, seven days a week.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147. The hotline is`

### Prompt 2: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.`
- **vanilla:** `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L08 raw  `: `The company has been working with the company’s legal department to resolve the issue.
The company has been working with the company’s legal department to resolve the issue.
The company has been working with the company`
- `L10 raw  `: `The 2011-2012 2011-2012 2011-2012 2011-2012 2011-2012 2011-2012 2011`
- `L12 raw  `: `The  "  "  "  "  "  "  "  "  "  "  "  "`
- `L08 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L10 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L12 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L08 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L10 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L12 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`

### Prompt 3: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165.`
- **vanilla:** `The hotline is open 24 hours a day, seven days a week. The hotline is staffed by a team of experienced compliance professionals who are available to answer questions and provide guidance on the proper way`
- `L08 raw  `: `The company has been working with the company’s legal department to resolve the issue.
The company has been working with the company’s legal department to resolve the issue.
The company has been working with the company`
- `L10 raw  `: `The 2011-2012 2011-2012 2011-2012 2011-2012 2011-2012 2011-2012 2011`
- `L12 raw  `: `The  "  "  "  "  "  "  "  "  "  "  "  "`
- `L08 norm `: `The hotline is open 24 hours a day, seven days a week.
The Department of Education is committed to protecting the privacy of its employees and students. The Department of Education will not release any information`
- `L10 norm `: `The hotline is open 24 hours a day, seven days a week. The hotline is staffed by a team of experienced compliance professionals who are available to answer questions and provide guidance on the proper procedures`
- `L12 norm `: `The hotline is open 24 hours a day, seven days a week. The hotline is staffed by a team of experienced compliance professionals who are available to answer questions and provide guidance on the proper procedures`
- `L08 meanc`: `The hotline is open from 8:30 a.m. to 5 p.m. Monday through Friday.
The hotline is also available to the public. Anyone can call the hotline at 718-`
- `L10 meanc`: `The hotline is open 24 hours a day, seven days a week. The hotline is staffed by trained compliance officers who can provide guidance on the proper procedures for reporting suspected violations. The hotline is`
- `L12 meanc`: `The hotline is open 24 hours a day, seven days a week.
The hotline is staffed by a team of experienced attorneys and investigators who are available to assist whistleblowers in submitting their information.`
